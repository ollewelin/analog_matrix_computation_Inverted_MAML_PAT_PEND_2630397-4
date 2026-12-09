#!/usr/bin/env python3
"""Isolated 5-Strata Temporal Window [5.0 .. 6.0 ms] 2-Beat Bit-Slicing & Thermal Stress Runner.

Stored in FPGA_code/temporal_5strata/ so all existing demo scripts remain untouched.
Uses existing T120 firmware (HW_LOGIC: 0x20261128, v2.2-MAML):
  - Training beats execute MAML_CMD_BATCH_STEP with num_strata=5 across [t_min_us, t_max_us]
  - Supports 50% midpoint 10-sample weight averaging & freeze (LR=0)
  - Performs a fast 5-point frozen temporal sweep (5.00..6.00 ms) at the end of P4, P5, P10, P11
    for direct 2D ENOB(t) comparison of leaky capacitors (OFF vs ON-Frozen).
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
from collections import deque
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from gui.udp_client import (
    MamlUdpClient,
    MAML_CMD_CENTER_WEIGHTS,
    MAML_CMD_BATCH_STEP,
    COLOR_WHITE,
)
from FPGA_code.scripts.verify_and_guard_version import ensure_version_guard
from FPGA_code.scripts.run_card1_extended_thermal_sweep import (
    drain_udp,
    send_binary_reliable,
    verify_hw_clamp,
    build_custom_weights_payload,
    build_center_weights_payload,
    get_staircase_config,
)

running = True


def signal_handler(sig, frame):
    global running
    print("\n[!] Ctrl+C detected! Safely shutting down heaters and centering weights...")
    running = False


signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)


def execute_strata_beat(
    client: MamlUdpClient,
    t_min_us: int,
    t_max_us: int,
    num_strata: int,
    lr_q16: int,
    reg_q16: int,
    k_batch: int = 1,
    W_mat: np.ndarray | None = None,
    alpha: np.ndarray | None = None,
    beta: np.ndarray | None = None,
) -> dict:
    pkt = struct.pack("<BBHHHH", k_batch, num_strata, t_min_us, t_max_us, lr_q16, reg_q16)
    raw = None
    for attempt in range(12):
        if attempt > 0:
            drain_udp(client)
        raw = client._send_binary(MAML_CMD_BATCH_STEP, pkt)
        if raw is not None and len(raw) >= client.TELEM_SIZE:
            break
        time.sleep(0.005 * min(attempt + 1, 4))
    if raw is None or len(raw) < client.TELEM_SIZE:
        raise RuntimeError(f"UDP timeout on BATCH_STEP [{t_min_us}..{t_max_us}] us")

    telem = client._parse_hw_telemetry(raw)
    u_raw = struct.unpack(client.TELEM_FMT, raw[:client.TELEM_SIZE])
    raw_loss_total_milli = int(u_raw[29])
    if num_strata > 1:
        # Firmware accumulates squared error across ALL num_strata delays [t_min_us..t_max_us]
        # and returns the exact unclipped 32-bit mean sum-of-6-columns squared error in u[29]!
        loss_lsb2 = float(raw_loss_total_milli) / 6.0
    else:
        x = np.array(telem.x_ref, dtype=np.float64)
        y = np.array(telem.adc49_sig, dtype=np.float64)
        if alpha is not None and beta is not None and W_mat is not None:
            target = (x @ W_mat) * alpha + beta
            err = y - target
        else:
            err = y - np.array(telem.z_target, dtype=np.float64)
        loss_lsb2 = float(np.mean(err ** 2))

    rmse = float(np.sqrt(max(loss_lsb2, 0.0)))
    enob = max(0.0, 11.0 - math.log2(max(rmse, 1.0)))
    return {"loss_lsb2": loss_lsb2, "rmse_lsb": rmse, "enob_bits": enob, "telem": telem}


def calibrate_slice_temporal(client, W_mat, t_min_us: int, t_max_us: int, num_samples: int = 40):
    xs, ys = [], []
    mid_us = (t_min_us + t_max_us) // 2
    pkt = struct.pack("<BBHHHH", 1, 1, mid_us, mid_us, 0, 0)
    for _ in range(num_samples):
        drain_udp(client)
        raw = client._send_binary(MAML_CMD_BATCH_STEP, pkt)
        if raw is not None and len(raw) >= client.TELEM_SIZE:
            telem = client._parse_hw_telemetry(raw)
            xs.append(np.array(telem.x_ref, dtype=np.float64) @ W_mat)
            ys.append(np.array(telem.adc49_sig, dtype=np.float64))
        time.sleep(0.015)
    X_id, Y_m = np.array(xs), np.array(ys)
    alphas, betas = np.zeros(6), np.zeros(6)
    for c in range(6):
        p = np.polyfit(X_id[:, c], Y_m[:, c], deg=1)
        alphas[c], betas[c] = float(p[0]), float(p[1])
    return alphas, betas


def measure_temporal_profile(
    client, W_msb, W_lsb, M_msb, M_lsb, a_msb, b_msb, a_lsb, b_lsb,
    delays_us: list[int], samples_per_delay: int = 12
) -> dict:
    """Measure ENOB(t) across all temporal delays with LR=0, reg=0 (frozen weights)."""
    profile = {}
    for dly in delays_us:
        combs, msbs, lsbs, losses = [], [], [], []
        for _ in range(samples_per_delay):
            drain_udp(client)
            send_binary_reliable(client, 0x1E, struct.pack("<BB", 4, 0))
            client.set_w33_matrix(W_msb)
            rm = execute_strata_beat(client, dly, dly, 1, 0, 0, 1, M_msb, a_msb, b_msb)

            drain_udp(client)
            send_binary_reliable(client, 0x1E, struct.pack("<BB", 4, 1))
            client.set_w33_matrix(W_lsb)
            rl = execute_strata_beat(client, dly, dly, 1, 0, 0, 1, M_lsb, a_lsb, b_lsb)

            em, el = rm["enob_bits"], rl["enob_bits"]
            cb = min(9.5, max(0.0, min(4.0, em) + el * min(1.0, max(0.0, em / 4.0))))
            combs.append(cb)
            msbs.append(em)
            lsbs.append(el)
            losses.append(rm["loss_lsb2"] + rl["loss_lsb2"])
        profile[str(dly)] = {
            "delay_ms": dly / 1000.0,
            "comb_mean": round(float(np.mean(combs)), 3),
            "comb_std": round(float(np.std(combs)), 3),
            "msb_mean": round(float(np.mean(msbs)), 3),
            "lsb_mean": round(float(np.mean(lsbs)), 3),
            "loss_mean": round(float(np.mean(losses)), 1),
        }
    return profile


def main():
    global running
    parser = argparse.ArgumentParser(description="5-Strata Temporal [5.0..6.0ms] Bit-Slicing Thermal Sweep")
    parser.add_argument("--ip", default="192.168.1.50")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--t-min-us", type=int, default=5000)
    parser.add_argument("--t-max-us", type=int, default=6000)
    parser.add_argument("--num-strata", type=int, default=5)
    parser.add_argument("--cold-duration-sec", type=float, default=30.0)
    parser.add_argument("--on-duration-sec", type=float, default=120.0)
    parser.add_argument("--off-duration-sec", type=float, default=30.0)
    parser.add_argument("--stage1-phases", type=int, default=6)
    parser.add_argument("--stage1-duty-pct", type=float, default=60.0)
    parser.add_argument("--stage2-phases", type=int, default=6)
    parser.add_argument("--stage2-duty-pct", type=float, default=60.0)
    parser.add_argument("--cooldown-sec", type=float, default=30.0)
    parser.add_argument("--k-batch", type=int, default=1)
    parser.add_argument("--lr", type=float, default=0.055)
    parser.add_argument("--l2-reg", type=int, default=1920)
    parser.add_argument("--momentum", type=float, default=0.90)
    parser.add_argument("--clamp", type=int, default=90)
    parser.add_argument("--freeze-midpoint", type=float, default=0.5)
    parser.add_argument("--m3-center-midpoint", type=float, default=0.75)
    parser.add_argument("--freeze-avg-window", type=int, default=10)
    parser.add_argument("--staircase-json", default="FPGA_code/config/w3_staircase_pattern.json")
    parser.add_argument("--save-dc-calib", default="FPGA_code/config/card2_temporal_5strata_dc_cal.json")
    parser.add_argument("--out-json", default="FPGA_code/logs/bit_slicing/card2_temporal_5strata_5to6ms_integral_frz50_r20.json")
    args = parser.parse_args()

    os.makedirs(os.path.dirname(os.path.abspath(args.out_json)), exist_ok=True)
    ensure_version_guard(host=args.ip, port=args.port)
    client = MamlUdpClient(args.ip, args.port, timeout=0.45)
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
    lr_q16_active = int(round(args.lr * 1024.0))
    reg_q16_active = args.l2_reg
    mid_us = (args.t_min_us + args.t_max_us) // 2

    client.set_config(
        mode=0, jumper_mode=3, led_switches=3, max_meas_win_pct=100, hadamard_khz=500,
        inner_loop_n=100, seed_pct=28, seed_mode=1, w_hid_mag=0, trim_hid_mag=0,
        hadamard_delay_us=mid_us, lr_inner_q16=lr_q16_active,
    )
    mom_q16 = max(0, min(65535, int(round(args.momentum * 65536.0))))
    client._send_binary(0x1E, struct.pack("<BH", 7, mom_q16))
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
        print(f"[*] Cooling board {args.cooldown_sec:.0f}s...")
        t_c0 = time.time()
        while running and (time.time() - t_c0) < args.cooldown_sec:
            client.set_heaters(False, [0, 0, 0, 0])
            time.sleep(1.5)

    flat_m3 = [init_w_m3[r][c] for r in range(8) for c in range(6)]
    send_binary_reliable(client, MAML_CMD_CENTER_WEIGHTS, struct.pack("<B48b42b", 0, *flat_m3, *([0] * 42)))
    time.sleep(0.05)
    send_binary_reliable(client, MAML_CMD_CENTER_WEIGHTS, init_payload)
    time.sleep(0.05)

    print(f"[*] Cold DC Cal (mid={mid_us} us)...")
    a_msb, b_msb = calibrate_slice_temporal(client, M_msb, args.t_min_us, args.t_max_us)
    a_lsb, b_lsb = calibrate_slice_temporal(client, M_lsb, args.t_min_us, args.t_max_us)
    if args.save_dc_calib:
        os.makedirs(os.path.dirname(os.path.abspath(args.save_dc_calib)), exist_ok=True)
        with open(args.save_dc_calib, "w") as f_cal:
            json.dump({"calib_msb": {"alpha": a_msb.tolist(), "beta": b_msb.tolist()},
                       "calib_lsb": {"alpha": a_lsb.tolist(), "beta": b_lsb.tolist()}}, f_cal, indent=2)
    for sid, (alp, bet) in [(0, (a_msb, b_msb)), (1, (a_lsb, b_lsb))]:
        send_binary_reliable(client, 0x1E, struct.pack(
            "<BB6i6h", 5, sid,
            *[int(round(float(a) * 65536.0)) for a in alp],
            *[max(-32768, min(32767, int(round(float(b))))) for b in bet],
        ))

    phases = [
        {"name": "Phase 1: Cold / Regler ON", "heater": False, "duty": 0.0, "regler": True, "dur_s": args.cold_duration_sec},
        {"name": "Phase 2: Cold / Regler OFF", "heater": False, "duty": 0.0, "regler": False, "dur_s": args.cold_duration_sec},
    ]
    p_num = 3
    for st_n, st_d in [(args.stage1_phases, args.stage1_duty_pct), (args.stage2_phases, args.stage2_duty_pct)]:
        for i in range(st_n):
            reg = (i % 2 == 0)
            phases.append({
                "name": f"Phase {p_num}: {st_d:.0f}% Heat / Regler {'ON' if reg else 'OFF'}",
                "heater": True, "duty": st_d, "regler": reg,
                "dur_s": args.on_duration_sec if reg else args.off_duration_sec,
            })
            p_num += 1

    phase_starts = []
    acc = 0.0
    for p in phases:
        phase_starts.append(acc)
        acc += p["dur_s"]
    total_duration_s = acc

    eval_delays = [int(round(args.t_min_us + i * (args.t_max_us - args.t_min_us) / (args.num_strata - 1))) for i in range(args.num_strata)]
    eval_target_phases = {3, 4, 9, 10}  # 0-indexed: P4, P5, P10, P11
    temporal_profiles = {}

    full_history = []
    t_start = time.time()
    last_p, last_heat, last_duty, last_reg = -1, None, None, None
    phase_active_w = []
    phase_frozen = False
    phase_m3_centered = False
    frozen_am8 = {}
    pair_idx = 0

    try:
        while running:
            elapsed = time.time() - t_start
            if elapsed >= total_duration_s:
                break
            pidx = max(pi for pi, ps in enumerate(phase_starts) if elapsed >= ps)
            cp = phases[pidx]
            time_in_p = elapsed - phase_starts[pidx]

            p_changed = (pidx != last_p)
            if p_changed:
                if last_p in eval_target_phases and str(last_p + 1) not in temporal_profiles:
                    print(f"    [*] Measuring 5-point temporal profile [{args.t_min_us}..{args.t_max_us} us] at end of P{last_p + 1}...")
                    temporal_profiles[f"P{last_p + 1}"] = measure_temporal_profile(
                        client, W_msb_si, W_lsb_si, M_msb, M_lsb, a_msb, b_msb, a_lsb, b_lsb, eval_delays
                    )
                last_p = pidx
                phase_active_w = []
                phase_frozen = False
                phase_m3_centered = False
                frozen_am8 = {}
                print(f"\n>>> [T={elapsed/60:.2f} min] {cp['name']} <<<")

            if cp["heater"] != last_heat or cp["duty"] != last_duty:
                pwr = int(round(cp["duty"])) if cp["heater"] else 0
                client.set_heaters(cp["heater"], [pwr, pwr, pwr, pwr])
                last_heat, last_duty = cp["heater"], cp["duty"]

            if cp["regler"] != last_reg or (p_changed and cp["regler"]):
                last_reg = cp["regler"]
                if cp["regler"]:
                    lr_q16, reg_q16 = lr_q16_active, reg_q16_active
                else:
                    lr_q16, reg_q16 = 0, 0
                    drain_udp(client)
                    send_binary_reliable(client, MAML_CMD_CENTER_WEIGHTS, payload_zero_w8)

            if cp["regler"] and args.freeze_midpoint > 0 and not phase_frozen and time_in_p >= args.freeze_midpoint * cp["dur_s"] and phase_active_w:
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
                lr_q16, reg_q16, phase_frozen = 0, 0, True
                print(f"    --> WEIGHT FREEZE (M3+M8) @ T={elapsed/60:.2f} min ({len(win)}-pt avg, LR=0)")

            if cp["regler"] and args.m3_center_midpoint > 0 and phase_frozen and not phase_m3_centered and time_in_p >= args.m3_center_midpoint * cp["dur_s"]:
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

            drain_udp(client)
            send_binary_reliable(client, 0x1E, struct.pack("<BB", 4, 0))
            client.set_w33_matrix(W_msb_si)
            rm = execute_strata_beat(client, args.t_min_us, args.t_max_us, args.num_strata, lr_q16, reg_q16, args.k_batch, M_msb, a_msb, b_msb)

            drain_udp(client)
            send_binary_reliable(client, 0x1E, struct.pack("<BB", 4, 1))
            client.set_w33_matrix(W_lsb_si)
            rl = execute_strata_beat(client, args.t_min_us, args.t_max_us, args.num_strata, lr_q16, reg_q16, args.k_batch, M_lsb, a_lsb, b_lsb)

            em, el = rm["enob_bits"], rl["enob_bits"]
            cb = min(9.5, max(0.0, min(4.0, em) + el * min(1.0, max(0.0, em / 4.0))))
            tm, tl = rm["telem"], rl["telem"]
            if cp["regler"] and not phase_frozen:
                phase_active_w.append({
                    "m3_msb": [[int(v) for v in r] for r in tm.w_m3],
                    "m8_msb": [[int(v) for v in r] for r in tm.w_m8],
                    "m3_lsb": [[int(v) for v in r] for r in tl.w_m3],
                    "m8_lsb": [[int(v) for v in r] for r in tl.w_m8],
                })
            full_history.append({
                "pair": pair_idx, "elapsed_s": round(elapsed, 1), "phase_idx": pidx, "phase_name": cp["name"],
                "heater_on": cp["heater"], "heater_duty_pct": cp["duty"], "reglering_on": cp["regler"],
                "weights_frozen_hold": bool(phase_frozen),
                "m3_centered_hold": bool(phase_m3_centered),
                "enob_msb": round(em, 2), "enob_lsb": round(el, 2), "combined_enob_raw": round(cb, 2),
                "loss_msb": round(rm["loss_lsb2"], 1), "loss_lsb": round(rl["loss_lsb2"], 1),
                "w8_msb_range": [min(min(r) for r in tm.w_m8), max(max(r) for r in tm.w_m8)],
                "w8_lsb_range": [min(min(r) for r in tl.w_m8), max(max(r) for r in tl.w_m8)],
                "w3_msb_range": [min(min(r) for r in tm.w_m3[:6]), max(max(r) for r in tm.w_m3[:6])],
                "w3_lsb_range": [min(min(r) for r in tl.w_m3[:6]), max(max(r) for r in tl.w_m3[:6])],
                "w8_msb": [[int(v) for v in r] for r in tm.w_m8],
                "w8_lsb": [[int(v) for v in r] for r in tl.w_m8],
                "w3_msb": [[int(v) for v in r] for r in tm.w_m3],
                "w3_lsb": [[int(v) for v in r] for r in tl.w_m3],
            })
            if pair_idx % 10 == 0:
                print(f"Pair {pair_idx:4d} [{int(elapsed//60):02d}:{int(elapsed%60):02d}] P{pidx+1:2d} | Comb: {cb:.2f} b | FRZ={phase_frozen} M3C={phase_m3_centered}")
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
            time.sleep(0.01)
    finally:
        client.set_heaters(False, [0, 0, 0, 0])
        send_binary_reliable(client, MAML_CMD_CENTER_WEIGHTS, payload_zero_w8)

    with open(args.out_json, "w") as f:
        json.dump({
            "metadata": {
                "card": "Card 2 (1k/1k)", "t_min_us": args.t_min_us, "t_max_us": args.t_max_us,
                "num_strata": args.num_strata, "eval_delays_us": eval_delays,
                "lr": args.lr, "l2_reg": args.l2_reg, "momentum": args.momentum, "clamp_lsb": args.clamp,
                "freeze_midpoint": args.freeze_midpoint, "m3_center_midpoint": args.m3_center_midpoint, "freeze_avg_window": args.freeze_avg_window,
                "total_pairs": len(full_history), "phases": phases,
            },
            "calib_msb": {"alpha": a_msb.tolist(), "beta": b_msb.tolist()},
            "calib_lsb": {"alpha": a_lsb.tolist(), "beta": b_lsb.tolist()},
            "temporal_profiles": temporal_profiles,
            "history": full_history,
        }, f)
    print(f"[+] Saved {len(full_history)} pairs + temporal profiles ({list(temporal_profiles.keys())}) to {args.out_json}")


if __name__ == "__main__":
    main()
