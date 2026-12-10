#!/usr/bin/env python3
"""2-Hour Systematic 60% Heat Parameter Sweep & M(3) Oscillation Study on Card 2.

Protocol:
  - Fixed Refclk staircase on M(3) R6 & R7 (firmware train masks locked to 0x00).
  - Brief cooldown + Cold DC Offset Calibration across [5.00 .. 6.00 ms] (mid=5500 us).
  - Continuous 60% heater duty across 11 parameter-sweep blocks (~10.5 min each = ~116 min):
      * 30 s  Center Reference (OFF, W3[0..5]=0, W3[6..7]=fixed staircase, W8=0)
      * 300 s (5.0 min) Active Training (TRN) starting fresh from Center
      * 150 s (2.5 min) Frozen Hold (FRZ M3+M8, 10-pt avg, LR=0)
      * 150 s (2.5 min) M3-Centered Hold (M3C M8 Only, W3 reset to Center, LR=0)
  - Starts with LR=0.02 for both M(3) and M(8), then systematically sweeps:
      Momentum (0.90 vs 0.50), L2 (1920 vs 960), K-batch (1, 2, 4),
      LR (0.020, 0.035, 0.055), and decoupled M(3) LR/L2 scaling via UDP 0x1E subcmd 9.
  - Updates FPGA_code/temporal_5strata/temporal_live_status.json for the Live GUI
    and checkpoints full JSON atomically after every completed block.
"""

from __future__ import annotations
import sys
import os
import time
import json
import math
import struct
import signal
import socket
import argparse
from pathlib import Path
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from gui.udp_client import (
    MamlUdpClient,
    MAML_CMD_CENTER_WEIGHTS,
    COLOR_WHITE,
)
from FPGA_code.scripts.verify_and_guard_version import ensure_version_guard
from FPGA_code.scripts.run_card1_extended_thermal_sweep import (
    drain_udp,
    send_binary_reliable,
    verify_hw_clamp,
    build_custom_weights_payload,
)
from FPGA_code.temporal_5strata.run_temporal_5strata_bitslicing import (
    execute_strata_beat,
    calibrate_slice_temporal,
    measure_temporal_profile,
)

running = True


def signal_handler(sig, frame):
    global running
    print("\n[!] Ctrl+C / SIGTERM detected! Safely shutting down heaters and saving checkpoint...")
    running = False


signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)


# 11-block (~116 min ≈ 2h) systematic parameter sweep schedule
# Starting explicitly with LR=0.02 for both M(3) and M(8) as requested.
SWEEP_SCHEDULE = [
    {"id": "B01", "label": "LR=0.020 L2=1920 Mom=0.90 K=1 M3=1.0x", "lr": 0.020, "l2": 1920, "mom": 0.90, "k": 1, "m3_sh": 6, "m3_l2_q8": 256},
    {"id": "B02", "label": "LR=0.020 L2=1920 Mom=0.50 K=1 M3=1.0x", "lr": 0.020, "l2": 1920, "mom": 0.50, "k": 1, "m3_sh": 6, "m3_l2_q8": 256},
    {"id": "B03", "label": "LR=0.020 L2=960  Mom=0.50 K=1 M3=1.0x", "lr": 0.020, "l2":  960, "mom": 0.50, "k": 1, "m3_sh": 6, "m3_l2_q8": 256},
    {"id": "B04", "label": "LR=0.020 L2=1920 Mom=0.90 K=2 M3=1.0x", "lr": 0.020, "l2": 1920, "mom": 0.90, "k": 2, "m3_sh": 6, "m3_l2_q8": 256},
    {"id": "B05", "label": "LR=0.020 L2=1920 Mom=0.50 K=2 M3=1.0x", "lr": 0.020, "l2": 1920, "mom": 0.50, "k": 2, "m3_sh": 6, "m3_l2_q8": 256},
    {"id": "B06", "label": "LR=0.035 L2=1920 Mom=0.50 K=2 M3=1.0x", "lr": 0.035, "l2": 1920, "mom": 0.50, "k": 2, "m3_sh": 6, "m3_l2_q8": 256},
    {"id": "B07", "label": "LR=0.055 L2=1920 Mom=0.50 K=2 M3=0.5x", "lr": 0.055, "l2": 1920, "mom": 0.50, "k": 2, "m3_sh": 7, "m3_l2_q8": 128},
    {"id": "B08", "label": "LR=0.055 L2=1920 Mom=0.90 K=2 M3=0.25x","lr": 0.055, "l2": 1920, "mom": 0.90, "k": 2, "m3_sh": 8, "m3_l2_q8":  64},
    {"id": "B09", "label": "LR=0.035 L2=1920 Mom=0.50 K=4 M3=1.0x", "lr": 0.035, "l2": 1920, "mom": 0.50, "k": 4, "m3_sh": 6, "m3_l2_q8": 256},
    {"id": "B10", "label": "LR=0.055 L2=1920 Mom=0.90 K=4 M3=0.5x", "lr": 0.055, "l2": 1920, "mom": 0.90, "k": 4, "m3_sh": 7, "m3_l2_q8": 128},
    {"id": "B11", "label": "LR=0.035 L2=960  Mom=0.50 K=4 M3=0.5x", "lr": 0.035, "l2":  960, "mom": 0.50, "k": 4, "m3_sh": 7, "m3_l2_q8": 128},
]


def compute_oscillation_stats(weight_snaps: list[dict], key: str, n_rows: int = 6) -> tuple[float, float, float]:
    """Return (mean_std_lsb, mean_p2p_lsb, max_abs_lsb) over data rows 0..n_rows-1."""
    if len(weight_snaps) < 4:
        return 0.0, 0.0, 0.0
    arr = np.array([w[key][:n_rows] for w in weight_snaps], dtype=np.float64)  # (T, n_rows, 6)
    stds = np.std(arr, axis=0)
    p2ps = np.ptp(arr, axis=0)
    return float(np.mean(stds)), float(np.mean(p2ps)), float(np.max(np.abs(arr)))


def write_json_atomic(path: str, data: dict) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    os.replace(tmp, path)


def main():
    global running
    parser = argparse.ArgumentParser(description="2-Hour 60% Heat Parameter Sweep & M(3) Oscillation Study")
    parser.add_argument("--ip", default="192.168.1.50")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--t-min-us", type=int, default=5000)
    parser.add_argument("--t-max-us", type=int, default=6000)
    parser.add_argument("--num-strata", type=int, default=5)
    parser.add_argument("--duty-pct", type=float, default=60.0)
    parser.add_argument("--cooldown-sec", type=float, default=20.0)
    parser.add_argument("--off-duration-sec", type=float, default=30.0)
    parser.add_argument("--trn-duration-sec", type=float, default=300.0)
    parser.add_argument("--frz-duration-sec", type=float, default=150.0)
    parser.add_argument("--m3c-duration-sec", type=float, default=150.0)
    parser.add_argument("--clamp", type=int, default=90)
    parser.add_argument("--freeze-avg-window", type=int, default=10)
    parser.add_argument("--staircase-json", default="FPGA_code/config/w3_staircase_pattern.json")
    parser.add_argument("--save-dc-calib", default="FPGA_code/config/card2_temporal_5strata_dc_cal_r27.json")
    parser.add_argument("--out-json", default="FPGA_code/logs/bit_slicing/card2_temporal_5strata_2h_sweep_60pct_r27.json")
    args = parser.parse_args()

    os.makedirs(os.path.dirname(os.path.abspath(args.out_json)), exist_ok=True)
    ensure_version_guard(host=args.ip, port=args.port)
    client = MamlUdpClient(args.ip, args.port, timeout=1.2)
    try:
        client.sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 1024 * 1024)
    except Exception:
        pass

    k_default_m33 = np.array([
        [+76, -20, +28, -4, +44, -36],
        [-20, +84, -12, +44, -4, +36],
        [+36, -4, +80, -16, +32, -4],
        [-4, +40, -8, +72, -12, +44],
        [+44, -12, +28, -12, +76, -8],
        [-28, +32, -4, +40, -8, +82],
    ])
    M_msb = np.round(k_default_m33 * (50.0 / 84.0)).astype(np.int32)
    M_lsb = np.round(M_msb * 0.75).astype(np.int32)
    W_msb_si, W_lsb_si = M_msb.tolist(), M_lsb.tolist()

    client.clear_w33_hidden_offset()
    verify_hw_clamp(client, args.clamp, attempts=8)
    mid_us = (args.t_min_us + args.t_max_us) // 2

    client.set_config(
        mode=0, jumper_mode=3, led_switches=3, max_meas_win_pct=100, hadamard_khz=500,
        inner_loop_n=100, seed_pct=28, seed_mode=1, w_hid_mag=0, trim_hid_mag=0,
        hadamard_delay_us=mid_us, lr_inner_q16=int(round(0.020 * 1024.0)),
    )
    client._send_binary(0x13, struct.pack("<BB", 1, 1))
    client.set_data_color(COLOR_WHITE, 0.0)

    with open(args.staircase_json) as f_sc:
        cfg = json.load(f_sc)
    init_w_m3 = [row[:] for row in cfg["w_m3_lsb"]]
    w_m8_zero = [[0] * 6 for _ in range(7)]
    init_payload = build_custom_weights_payload(init_w_m3, cfg["w_m8_lsb"], 1)
    payload_zero_w8 = build_custom_weights_payload(init_w_m3, w_m8_zero, 1)

    client.set_heaters(False, [0, 0, 0, 0])
    send_binary_reliable(client, MAML_CMD_CENTER_WEIGHTS, payload_zero_w8)
    if args.cooldown_sec > 0:
        print(f"[*] Cooling board {args.cooldown_sec:.0f}s before Cold DC Cal...")
        t_c0 = time.time()
        while running and (time.time() - t_c0) < args.cooldown_sec:
            client.set_heaters(False, [0, 0, 0, 0])
            time.sleep(1.5)

    flat_m3 = [init_w_m3[r][c] for r in range(8) for c in range(6)]
    send_binary_reliable(client, MAML_CMD_CENTER_WEIGHTS, struct.pack("<B48b42b", 0, *flat_m3, *([0] * 42)))
    time.sleep(0.05)
    send_binary_reliable(client, MAML_CMD_CENTER_WEIGHTS, init_payload)
    time.sleep(0.05)

    print(f"[*] Cold DC Cal (mid={mid_us} us, [{args.t_min_us}..{args.t_max_us}] us)...")
    a_msb, b_msb = calibrate_slice_temporal(client, M_msb, args.t_min_us, args.t_max_us)
    a_lsb, b_lsb = calibrate_slice_temporal(client, M_lsb, args.t_min_us, args.t_max_us)
    if args.save_dc_calib:
        os.makedirs(os.path.dirname(os.path.abspath(args.save_dc_calib)), exist_ok=True)
        with open(args.save_dc_calib, "w") as f_cal:
            json.dump({
                "calib_msb": {"alpha": a_msb.tolist(), "beta": b_msb.tolist()},
                "calib_lsb": {"alpha": a_lsb.tolist(), "beta": b_lsb.tolist()},
            }, f_cal, indent=2)
    for sid, (alp, bet) in [(0, (a_msb, b_msb)), (1, (a_lsb, b_lsb))]:
        send_binary_reliable(client, 0x1E, struct.pack(
            "<BB6i6h", 5, sid,
            *[int(round(float(a) * 65536.0)) for a in alp],
            *[max(-32768, min(32767, int(round(float(b))))) for b in bet],
        ))

    # Build linear phase timeline: for each block, 30s OFF Center Ref + 600s ON (300s TRN + 150s FRZ + 150s M3C)
    on_dur_s = args.trn_duration_sec + args.frz_duration_sec + args.m3c_duration_sec
    frz_frac = args.trn_duration_sec / on_dur_s
    m3c_frac = (args.trn_duration_sec + args.frz_duration_sec) / on_dur_s

    phases = []
    for bi, blk in enumerate(SWEEP_SCHEDULE):
        phases.append({
            "block_idx": bi,
            "block_id": blk["id"],
            "name": f"{blk['id']} OFF Ref ({args.duty_pct:.0f}% Heat)",
            "heater": True, "duty": args.duty_pct, "regler": False,
            "dur_s": args.off_duration_sec, "params": blk,
        })
        phases.append({
            "block_idx": bi,
            "block_id": blk["id"],
            "name": f"{blk['id']} ON: {blk['label']}",
            "heater": True, "duty": args.duty_pct, "regler": True,
            "dur_s": on_dur_s, "params": blk,
        })

    phase_starts = []
    acc = 0.0
    for p in phases:
        phase_starts.append(acc)
        acc += p["dur_s"]
    total_duration_s = acc

    eval_delays = [
        int(round(args.t_min_us + i * (args.t_max_us - args.t_min_us) / (args.num_strata - 1)))
        for i in range(args.num_strata)
    ]

    full_history = []
    temporal_profiles = {}
    block_summaries = []

    def build_output_dict() -> dict:
        return {
            "metadata": {
                "card": "Card 2 (1k/1k)",
                "experiment": "2h_60pct_parameter_sweep_oscillation_study_r27",
                "t_min_us": args.t_min_us, "t_max_us": args.t_max_us,
                "num_strata": args.num_strata, "eval_delays_us": eval_delays,
                "duty_pct": args.duty_pct, "clamp_lsb": args.clamp,
                "refclk_staircase_locked": True,
                "off_duration_sec": args.off_duration_sec,
                "trn_duration_sec": args.trn_duration_sec,
                "frz_duration_sec": args.frz_duration_sec,
                "m3c_duration_sec": args.m3c_duration_sec,
                "freeze_avg_window": args.freeze_avg_window,
                "total_pairs": len(full_history),
                "schedule": SWEEP_SCHEDULE,
                "phases": phases,
            },
            "calib_msb": {"alpha": a_msb.tolist(), "beta": b_msb.tolist()},
            "calib_lsb": {"alpha": a_lsb.tolist(), "beta": b_lsb.tolist()},
            "block_summaries": block_summaries,
            "temporal_profiles": temporal_profiles,
            "history": full_history,
        }

    def finalize_block_summary(bidx: int, blk: dict, trn_w_snaps: list[dict]) -> None:
        off_pidx = bidx * 2
        on_pidx = bidx * 2 + 1
        off_rows = [r for r in full_history if r["phase_idx"] == off_pidx]
        on_rows = [r for r in full_history if r["phase_idx"] == on_pidx]
        trn_rows = [r for r in on_rows if not r["weights_frozen_hold"] and not r["m3_centered_hold"]]
        frz_rows = [r for r in on_rows if r["weights_frozen_hold"] and not r["m3_centered_hold"]]
        m3c_rows = [r for r in on_rows if r["m3_centered_hold"]]

        if not on_rows:
            return
        t_trn_end = trn_rows[-1]["elapsed_s"] if trn_rows else 0.0
        trn_tail = [r for r in trn_rows if r["elapsed_s"] >= t_trn_end - 60.0]
        w_tail = [w for w in trn_w_snaps if w["elapsed_s"] >= t_trn_end - 120.0]

        m3_std_msb, m3_p2p_msb, m3_max_msb = compute_oscillation_stats(w_tail, "m3_msb", 6)
        m3_std_lsb, m3_p2p_lsb, m3_max_lsb = compute_oscillation_stats(w_tail, "m3_lsb", 6)
        m8_std_msb, m8_p2p_msb, m8_max_msb = compute_oscillation_stats(w_tail, "m8_msb", 6)
        m8_std_lsb, m8_p2p_lsb, m8_max_lsb = compute_oscillation_stats(w_tail, "m8_lsb", 6)

        # Verify Refclk staircase (R6, R7) never drifted from init_w_m3
        refclk_drift = 0
        for w in w_tail:
            for key in ("m3_msb", "m3_lsb"):
                for r_idx in (6, 7):
                    for c_idx in range(6):
                        d = abs(int(w[key][r_idx][c_idx]) - int(init_w_m3[r_idx][c_idx]))
                        if d > refclk_drift:
                            refclk_drift = d

        off_enob = float(np.mean([r["combined_enob_raw"] for r in off_rows])) if off_rows else 0.0
        trn_enob = float(np.mean([r["combined_enob_raw"] for r in trn_tail])) if trn_tail else 0.0
        frz_enob = float(np.mean([r["combined_enob_raw"] for r in frz_rows])) if frz_rows else 0.0
        m3c_enob = float(np.mean([r["combined_enob_raw"] for r in m3c_rows])) if m3c_rows else 0.0
        frz_loss = float(np.mean([r["loss_msb"] + r["loss_lsb"] for r in frz_rows])) if frz_rows else 0.0
        off_loss = float(np.mean([r["loss_msb"] + r["loss_lsb"] for r in off_rows])) if off_rows else 0.0

        summary = {
            "block_id": blk["id"],
            "label": blk["label"],
            "params": blk,
            "off_enob": round(off_enob, 3),
            "trn_last60s_enob": round(trn_enob, 3),
            "frz_enob": round(frz_enob, 3),
            "m3c_enob": round(m3c_enob, 3),
            "delta_m3": round(frz_enob - m3c_enob, 3),
            "lift_frz_vs_off": round(frz_enob - off_enob, 3),
            "off_loss": round(off_loss, 1),
            "frz_loss": round(frz_loss, 1),
            "m3_osc_std_lsb": round(0.5 * (m3_std_msb + m3_std_lsb), 2),
            "m3_osc_p2p_lsb": round(0.5 * (m3_p2p_msb + m3_p2p_lsb), 2),
            "m3_max_abs_lsb": round(max(m3_max_msb, m3_max_lsb), 1),
            "m8_osc_std_lsb": round(0.5 * (m8_std_msb + m8_std_lsb), 2),
            "m8_osc_p2p_lsb": round(0.5 * (m8_p2p_msb + m8_p2p_lsb), 2),
            "m8_max_abs_lsb": round(max(m8_max_msb, m8_max_lsb), 1),
            "refclk_max_drift_lsb": int(refclk_drift),
            "n_trn_pairs": len(trn_rows),
            "n_frz_pairs": len(frz_rows),
            "n_m3c_pairs": len(m3c_rows),
        }
        block_summaries.append(summary)
        print(
            f"\n[SUMMARY {blk['id']}] {blk['label']}\n"
            f"   OFF={off_enob:.3f} | TRN(last60s)={trn_enob:.3f} | FRZ={frz_enob:.3f} (Lift +{frz_enob-off_enob:.3f}) "
            f"| M3C={m3c_enob:.3f} | dM3={frz_enob-m3c_enob:+.3f}\n"
            f"   M3 Osc: std={summary['m3_osc_std_lsb']:.2f} p2p={summary['m3_osc_p2p_lsb']:.2f} max={summary['m3_max_abs_lsb']:.0f} | "
            f"M8 Osc: std={summary['m8_osc_std_lsb']:.2f} p2p={summary['m8_osc_p2p_lsb']:.2f} max={summary['m8_max_abs_lsb']:.0f} | "
            f"RefclkDrift={refclk_drift} LSB"
        )
        write_json_atomic(args.out_json, build_output_dict())
        print(f"   [+] Checkpoint saved -> {args.out_json} ({len(full_history)} pairs)")

    t_start = time.time()
    pwr = int(round(args.duty_pct))
    client.set_heaters(True, [pwr, pwr, pwr, pwr])
    print(f"\n[*] Starting 2-hour 60% Heat Sweep ({len(SWEEP_SCHEDULE)} blocks, total {total_duration_s/60.0:.1f} min)...")

    last_p = -1
    phase_active_w = []
    phase_frozen = False
    phase_m3_centered = False
    frozen_am8 = {}
    pair_idx = 0
    lr_q16 = 0
    reg_q16 = 0
    k_active = 1

    try:
        while running:
            elapsed = time.time() - t_start
            if elapsed >= total_duration_s:
                break
            pidx = max(pi for pi, ps in enumerate(phase_starts) if elapsed >= ps)
            cp = phases[pidx]
            blk = cp["params"]
            time_in_p = elapsed - phase_starts[pidx]

            p_changed = (pidx != last_p)
            if p_changed:
                # If finishing an ON block, summarize & checkpoint it
                if last_p >= 0 and phases[last_p]["regler"]:
                    prev_blk = phases[last_p]["params"]
                    finalize_block_summary(phases[last_p]["block_idx"], prev_blk, phase_active_w)

                last_p = pidx
                phase_active_w = []
                phase_frozen = False
                phase_m3_centered = False
                frozen_am8 = {}
                print(f"\n>>> [T={elapsed/60:.2f} min] P{pidx+1:02d}/{len(phases)} | {cp['name']} <<<")

                # Always keep 60% heat ON
                client.set_heaters(True, [pwr, pwr, pwr, pwr])

                if cp["regler"]:
                    # Start EVERY training block fresh from Center + apply block's (LR, L2, Mom, K, M3_sh, M3_L2)
                    drain_udp(client)
                    send_binary_reliable(client, MAML_CMD_CENTER_WEIGHTS, payload_zero_w8)
                    mom_q16 = max(0, min(65535, int(round(blk["mom"] * 65536.0))))
                    send_binary_reliable(client, 0x1E, struct.pack("<BH", 7, mom_q16))
                    send_binary_reliable(client, 0x1E, struct.pack("<BBH", 9, int(blk["m3_sh"]), int(blk["m3_l2_q8"])))
                    lr_q16 = int(round(blk["lr"] * 1024.0))
                    reg_q16 = int(blk["l2"])
                    k_active = int(blk["k"])
                else:
                    # Short 30s OFF Center Reference
                    lr_q16 = 0
                    reg_q16 = 0
                    k_active = 1
                    drain_udp(client)
                    send_binary_reliable(client, MAML_CMD_CENTER_WEIGHTS, payload_zero_w8)

            # Transition 1: End of 5 min TRN -> 2.5 min FRZ (M3+M8, LR=0)
            if cp["regler"] and not phase_frozen and time_in_p >= frz_frac * cp["dur_s"] and phase_active_w:
                win = phase_active_w[-max(1, args.freeze_avg_window):]
                for sid, key_m3, key_m8 in [(0, "m3_msb", "m8_msb"), (1, "m3_lsb", "m8_lsb")]:
                    am3 = np.clip(np.round(np.mean([w[key_m3] for w in win], axis=0)), -120, 120).astype(int)
                    am8 = np.clip(np.round(np.mean([w[key_m8] for w in win], axis=0)), -120, 120).astype(int)
                    frozen_am8[sid] = am8
                    drain_udp(client)
                    send_binary_reliable(client, 0x1E, struct.pack("<BB", 4, sid))
                    send_binary_reliable(client, 0x1E, struct.pack(
                        "<B48b42b", 8,
                        *[int(v) for r in am3 for v in r],
                        *[int(v) for r in am8 for v in r],
                    ))
                lr_q16, reg_q16, k_active, phase_frozen = 0, 0, 1, True
                print(f"    --> WEIGHT FREEZE (M3+M8) @ T={elapsed/60:.2f} min ({len(win)}-pt avg, LR=0)")
                # Measure 5-point frozen temporal profile for this block
                temporal_profiles[f"{blk['id']}_FRZ"] = measure_temporal_profile(
                    client, W_msb_si, W_lsb_si, M_msb, M_lsb, a_msb, b_msb, a_lsb, b_lsb, eval_delays, samples_per_delay=8
                )

            # Transition 2: End of 2.5 min FRZ -> 2.5 min M3C (M8 Only, W3 reset to Center, LR=0)
            if cp["regler"] and phase_frozen and not phase_m3_centered and time_in_p >= m3c_frac * cp["dur_s"]:
                for sid in (0, 1):
                    am8 = frozen_am8.get(sid, np.zeros((7, 6), dtype=int))
                    drain_udp(client)
                    send_binary_reliable(client, 0x1E, struct.pack("<BB", 4, sid))
                    send_binary_reliable(client, 0x1E, struct.pack(
                        "<B48b42b", 8,
                        *[int(v) for r in init_w_m3 for v in r],
                        *[int(v) for r in am8 for v in r],
                    ))
                phase_m3_centered = True
                print(f"    --> M3 CENTERED (M8 ONLY HOLD) @ T={elapsed/60:.2f} min (LR=0)")

            # Execute 2-Beat Bit-Slicing Pair (MSB + LSB) across 5 strata [5.00..6.00 ms]
            drain_udp(client)
            send_binary_reliable(client, 0x1E, struct.pack("<BB", 4, 0))
            client.set_w33_matrix(W_msb_si)
            rm = execute_strata_beat(client, args.t_min_us, args.t_max_us, args.num_strata, lr_q16, reg_q16, k_active, M_msb, a_msb, b_msb)

            drain_udp(client)
            send_binary_reliable(client, 0x1E, struct.pack("<BB", 4, 1))
            client.set_w33_matrix(W_lsb_si)
            rl = execute_strata_beat(client, args.t_min_us, args.t_max_us, args.num_strata, lr_q16, reg_q16, k_active, M_lsb, a_lsb, b_lsb)

            em, el = rm["enob_bits"], rl["enob_bits"]
            cb = min(9.5, max(0.0, min(4.0, em) + el * min(1.0, max(0.0, em / 4.0))))
            tm, tl = rm["telem"], rl["telem"]

            w_m3_msb = [[int(v) for v in r] for r in tm.w_m3]
            w_m8_msb = [[int(v) for v in r] for r in tm.w_m8]
            w_m3_lsb = [[int(v) for v in r] for r in tl.w_m3]
            w_m8_lsb = [[int(v) for v in r] for r in tl.w_m8]

            if cp["regler"] and not phase_frozen:
                phase_active_w.append({
                    "elapsed_s": round(elapsed, 1),
                    "m3_msb": w_m3_msb, "m8_msb": w_m8_msb,
                    "m3_lsb": w_m3_lsb, "m8_lsb": w_m8_lsb,
                })

            rec = {
                "pair": pair_idx, "elapsed_s": round(elapsed, 1),
                "phase_idx": pidx, "block_id": blk["id"], "phase_name": cp["name"],
                "heater_on": True, "heater_duty_pct": args.duty_pct,
                "reglering_on": cp["regler"],
                "weights_frozen_hold": bool(phase_frozen),
                "m3_centered_hold": bool(phase_m3_centered),
                "k_active": k_active,
                "enob_msb": round(em, 2), "enob_lsb": round(el, 2), "combined_enob_raw": round(cb, 2),
                "loss_msb": round(rm["loss_lsb2"], 1), "loss_lsb": round(rl["loss_lsb2"], 1),
                "w8_msb_range": [min(min(r) for r in w_m8_msb), max(max(r) for r in w_m8_msb)],
                "w8_lsb_range": [min(min(r) for r in w_m8_lsb), max(max(r) for r in w_m8_lsb)],
                "w3_msb_range": [min(min(r) for r in w_m3_msb[:6]), max(max(r) for r in w_m3_msb[:6])],
                "w3_lsb_range": [min(min(r) for r in w_m3_lsb[:6]), max(max(r) for r in w_m3_lsb[:6])],
            }
            # Keep full 180-weight snapshots every 2nd pair when K=1 (5 Hz) and every pair when K>=2 (~2.5-5 Hz)
            if k_active >= 2 or (pair_idx % 2 == 0):
                rec["w8_msb"] = w_m8_msb
                rec["w8_lsb"] = w_m8_lsb
                rec["w3_msb"] = w_m3_msb
                rec["w3_lsb"] = w_m3_lsb

            full_history.append(rec)

            if pair_idx % 10 == 0:
                print(
                    f"Pair {pair_idx:5d} [{int(elapsed//60):03d}:{int(elapsed%60):02d}] "
                    f"{blk['id']} P{pidx+1:02d} (K={k_active}) | Comb: {cb:.2f} b | "
                    f"FRZ={phase_frozen} M3C={phase_m3_centered} | "
                    f"W3={rec['w3_msb_range']} W8={rec['w8_msb_range']}"
                )
                live_tmp = "FPGA_code/temporal_5strata/temporal_live_status.json.tmp"
                live_dst = "FPGA_code/temporal_5strata/temporal_live_status.json"
                try:
                    with open(live_tmp, "w") as fl:
                        json.dump({
                            "temporal_profiles": temporal_profiles,
                            "history": [
                                {
                                    "elapsed_s": r["elapsed_s"],
                                    "combined_enob_raw": r["combined_enob_raw"],
                                    "phase_idx": r["phase_idx"],
                                    "reglering_on": r["reglering_on"],
                                    "weights_frozen_hold": r["weights_frozen_hold"],
                                    "m3_centered_hold": r["m3_centered_hold"],
                                }
                                for r in full_history
                            ],
                        }, fl)
                    os.replace(live_tmp, live_dst)
                except Exception:
                    pass

            pair_idx += 1
            time.sleep(0.005)

        # Finalize the last block if completed normally
        if last_p >= 0 and phases[last_p]["regler"]:
            finalize_block_summary(phases[last_p]["block_idx"], phases[last_p]["params"], phase_active_w)

    finally:
        print("\n[*] Safely disabling heaters and centering compensation weights...")
        client.set_heaters(False, [0, 0, 0, 0])
        try:
            send_binary_reliable(client, MAML_CMD_CENTER_WEIGHTS, payload_zero_w8)
        except Exception:
            pass
        write_json_atomic(args.out_json, build_output_dict())
        print(f"[+] Final JSON saved ({len(full_history)} pairs, {len(block_summaries)} blocks) -> {args.out_json}")


if __name__ == "__main__":
    main()
