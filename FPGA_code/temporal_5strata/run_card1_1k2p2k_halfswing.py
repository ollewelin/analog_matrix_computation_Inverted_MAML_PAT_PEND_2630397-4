#!/usr/bin/env python3
"""Card 1 (1k/2.2k Attenuator) r35: Half-Swing (0.5x) M(33) Bit-Slicing Verification Run.

Hypothesis (Olle Welin, 2026-12-17):
  - Card 1 currently has 1k/2.2k passive summing resistors (~0.31x compensation authority vs 0.50x on Card 2 1k/1k).
  - Under full-swing M(33) matrices (r34), both M(3) and M(8) hit the ±90 LSB clamp rails.
  - By halving BOTH M_msb and M_lsb by 0.5x (preserving exact 0.75 MSB:LSB bit-slicing ratio) and
    re-running Cold DC Calibration so the digital truth target scales 0.5x accordingly, the 1k/2.2k
    compensation branch gains 2x relative authority (~0.62x) — testing if it converges cleanly without clamping!
  - Original full-swing matrices are preserved untouched in FPGA_code/config/original_m33_bitslice_matrices.json.
"""

from __future__ import annotations
import sys
import os
import time
import json
import struct
import signal
import socket
import argparse
from pathlib import Path
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from gui.udp_client import MamlUdpClient, MAML_CMD_CENTER_WEIGHTS, COLOR_WHITE
from FPGA_code.scripts.verify_and_guard_version import ensure_version_guard
from FPGA_code.scripts.run_card1_extended_thermal_sweep import (
    drain_udp, send_binary_reliable, verify_hw_clamp, build_custom_weights_payload,
)
from FPGA_code.temporal_5strata.run_temporal_5strata_bitslicing import (
    execute_strata_beat, calibrate_slice_temporal, measure_temporal_profile,
)
from FPGA_code.temporal_5strata.run_temporal_5strata_2h_sweep import (
    compute_oscillation_stats, write_json_atomic,
)

running = True


def signal_handler(sig, frame):
    global running
    print("\n[!] Ctrl+C / SIGTERM detected! Safely disabling heaters and saving checkpoint...")
    running = False


signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

CHAMPION_PARAMS = {
    "lr": 0.035,
    "l2": 640,
    "mom": 0.50,
    "k": 4,
    "m3_sh": 4,       # 4x M(3) LR
    "m3_l2_q8": 32,   # 0.125x M(3) L2
}
MATRICES_JSON = "FPGA_code/config/original_m33_bitslice_matrices.json"
STAIRCASE_JSON = "FPGA_code/config/w3_staircase_pattern.json"


def main():
    global running
    parser = argparse.ArgumentParser(description="Card 1 (1k/2.2k) Half-Swing M(33) Bit-Slicing Run")
    parser.add_argument("--trn-sec", type=float, default=180.0)
    parser.add_argument("--cooldown-sec", type=float, default=0.0)
    parser.add_argument("--t-min-us", type=int, default=5000)
    parser.add_argument("--t-max-us", type=int, default=6000)
    parser.add_argument("--num-strata", type=int, default=5)
    parser.add_argument("--blocks", type=int, default=5)
    parser.add_argument("--full-swing", action="store_true", help="Use original 1.0x full-swing M(33) matrices instead of 0.5x half-swing")
    parser.add_argument("--out-json", default="FPGA_code/logs/bit_slicing/card1_1k2p2k_r35_halfswing_5block.json")
    parser.add_argument("--dc-cal-json", default="FPGA_code/config/card1_1k2p2k_halfswing_dc_cal_r35.json")
    cli = parser.parse_args()

    ip, port = "192.168.1.50", 5000
    t_min_us, t_max_us, num_strata = cli.t_min_us, cli.t_max_us, cli.num_strata
    duty_pct, clamp_lsb = 60.0, 90
    off_s, trn_s, frz_s, m3c_s = 30.0, cli.trn_sec, 60.0, 60.0
    freeze_avg_window = 10

    os.makedirs(os.path.dirname(os.path.abspath(cli.out_json)), exist_ok=True)
    ensure_version_guard(host=ip, port=port)
    client = MamlUdpClient(ip, port, timeout=1.8)
    try:
        client.sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 1024 * 1024)
    except Exception:
        pass

    # Load saved original matrices (1.0x full-swing or 0.5x half-swing)
    with open(MATRICES_JSON) as fm:
        m_cfg = json.load(fm)
    if cli.full_swing:
        M_msb = np.array(m_cfg["M_msb_full_swing"], dtype=np.int32)
        M_lsb = np.array(m_cfg["M_lsb_full_swing"], dtype=np.int32)
        swing_scale, swing_tag = 1.0, "1.0x-FullSwing"
    else:
        M_msb = np.array(m_cfg["M_msb_half_swing_0p5x"], dtype=np.int32)
        M_lsb = np.array(m_cfg["M_lsb_half_swing_0p5x"], dtype=np.int32)
        swing_scale, swing_tag = 0.5, "0.5x-HalfSwing"
    W_msb_si, W_lsb_si = M_msb.tolist(), M_lsb.tolist()
    print(f"[*] Loaded {swing_tag} M(33) Matrices from {MATRICES_JSON}:")
    print(f"    M_msb range=[{M_msb.min()}, {M_msb.max()}], M_lsb range=[{M_lsb.min()}, {M_lsb.max()}]")

    client.clear_w33_hidden_offset()
    verify_hw_clamp(client, clamp_lsb, attempts=8)
    mid_us = (t_min_us + t_max_us) // 2

    client.set_config(
        mode=0, jumper_mode=3, led_switches=3, max_meas_win_pct=100, hadamard_khz=500,
        inner_loop_n=100, seed_pct=28, seed_mode=1, w_hid_mag=0, trim_hid_mag=0,
        hadamard_delay_us=mid_us, lr_inner_q16=int(round(CHAMPION_PARAMS["lr"] * 1024.0)),
    )
    client._send_binary(0x13, struct.pack("<BB", 1, 1))
    client.set_data_color(COLOR_WHITE, 0.0)

    with open(STAIRCASE_JSON) as f_sc:
        cfg = json.load(f_sc)
    init_w_m3 = [row[:] for row in cfg["w_m3_lsb"]]
    w_m8_zero = [[0] * 6 for _ in range(7)]
    init_payload = build_custom_weights_payload(init_w_m3, cfg["w_m8_lsb"], 1)
    payload_zero_w8 = build_custom_weights_payload(init_w_m3, w_m8_zero, 1)

    client.set_heaters(False, [0, 0, 0, 0])
    send_binary_reliable(client, MAML_CMD_CENTER_WEIGHTS, payload_zero_w8)
    if cli.cooldown_sec > 0:
        print(f"[*] [card1_r35] Cooling board {cli.cooldown_sec:.0f}s (heaters OFF) before Cold DC Cal...")
        t_c0 = time.time()
        while running and (time.time() - t_c0) < cli.cooldown_sec:
            client.set_heaters(False, [0, 0, 0, 0])
            time.sleep(2.0)

    flat_m3 = [init_w_m3[r][c] for r in range(8) for c in range(6)]
    send_binary_reliable(client, MAML_CMD_CENTER_WEIGHTS, struct.pack("<B48b42b", 0, *flat_m3, *([0] * 42)))
    time.sleep(0.05)
    send_binary_reliable(client, MAML_CMD_CENTER_WEIGHTS, init_payload)
    time.sleep(0.05)

    # IMPORTANT: Load half-swing W_msb / W_lsb into M(33) BEFORE calibrating each slice!
    print(f"[*] [card1_r35] Fresh Cold DC Cal for 0.5x Half-Swing M(33) (mid={mid_us} us)...")
    client.set_w33_matrix(W_msb_si)
    a_msb, b_msb = calibrate_slice_temporal(client, M_msb, t_min_us, t_max_us)
    client.set_w33_matrix(W_lsb_si)
    a_lsb, b_lsb = calibrate_slice_temporal(client, M_lsb, t_min_us, t_max_us)

    print(f"    MSB alpha = {[round(float(x), 4) for x in a_msb]}")
    print(f"    MSB beta  = {[round(float(x), 1) for x in b_msb]}")
    os.makedirs(os.path.dirname(os.path.abspath(cli.dc_cal_json)), exist_ok=True)
    with open(cli.dc_cal_json, "w") as f_cal:
        json.dump({
            "card": "Card 1 (1k/2.2k, 0.5x Half-Swing M33)",
            "calib_msb": {"alpha": a_msb.tolist(), "beta": b_msb.tolist()},
            "calib_lsb": {"alpha": a_lsb.tolist(), "beta": b_lsb.tolist()},
        }, f_cal, indent=2)
    for sid, (alp, bet) in [(0, (a_msb, b_msb)), (1, (a_lsb, b_lsb))]:
        send_binary_reliable(client, 0x1E, struct.pack(
            "<BB6i6h", 5, sid,
            *[int(round(float(a) * 65536.0)) for a in alp],
            *[max(-32768, min(32767, int(round(float(b))))) for b in bet],
        ))

    on_dur_s = trn_s + frz_s + m3c_s
    phases = []
    for bi in range(cli.blocks):
        bid = f"B{bi+1:02d}"
        blk = {"id": bid, "label": f"Card1 1k/2.2k 0.5x-M33 {bi+1}/{cli.blocks}", **CHAMPION_PARAMS}
        phases.append({
            "block_idx": bi, "block_id": bid,
            "name": f"{bid} OFF Ref (60% Heat)", "heater": True, "duty": duty_pct,
            "regler": False, "dur_s": off_s, "params": blk,
        })
        phases.append({
            "block_idx": bi, "block_id": bid,
            "name": f"{bid} ON: 3m TRN / 1m FRZ / 1m M3C", "heater": True, "duty": duty_pct,
            "regler": True, "dur_s": on_dur_s, "params": blk,
        })
    phases.append({
        "block_idx": cli.blocks, "block_id": "END",
        "name": "Final OFF Ref (60% Heat)", "heater": True, "duty": duty_pct,
        "regler": False, "dur_s": off_s, "params": {"id": "END", "label": "Final OFF", **CHAMPION_PARAMS},
    })

    phase_starts, acc = [], 0.0
    for p in phases:
        phase_starts.append(acc)
        acc += p["dur_s"]
    total_duration_s = acc
    eval_delays = [int(round(t_min_us + i * (t_max_us - t_min_us) / (num_strata - 1))) for i in range(num_strata)]

    full_history, temporal_profiles, block_summaries = [], {}, []

    def build_output_dict() -> dict:
        return {
            "metadata": {
                "card": "Card 1 (1k/2.2k)", "campaign": f"card1_1k2p2k_{swing_tag}_{t_min_us}to{t_max_us}us",
                "m33_scale_factor": swing_scale,
                "note_dynamic_range": (
                    "1.0x original full-swing M(33) payload (0.0 bit FS offset vs Card 2 r33)"
                    if cli.full_swing else
                    "0.5x M33 payload swing (-1.0 bit signal FS relative to 12-bit ADC49; +2x relative comp authority)"
                ),
                "t_min_us": t_min_us, "t_max_us": t_max_us, "num_strata": num_strata,
                "eval_delays_us": eval_delays, "duty_pct": duty_pct, "clamp_lsb": clamp_lsb,
                "champion_params": CHAMPION_PARAMS,
                "M_msb_used": W_msb_si, "M_lsb_used": W_lsb_si,
                "refclk_staircase_locked": True, "m3_u1cbb1_4_signfix": True,
                "total_pairs": len(full_history), "phases": phases,
            },
            "calib_msb": {"alpha": a_msb.tolist(), "beta": b_msb.tolist()},
            "calib_lsb": {"alpha": a_lsb.tolist(), "beta": b_lsb.tolist()},
            "block_summaries": block_summaries,
            "temporal_profiles": temporal_profiles,
            "history": full_history,
        }

    def finalize_block_summary(bidx: int, blk: dict, trn_w_snaps: list[dict]) -> None:
        off_pidx, on_pidx = bidx * 2, bidx * 2 + 1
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

        m3_std_m, m3_p2p_m, m3_max_m = compute_oscillation_stats(w_tail, "m3_msb", 6)
        m3_std_l, m3_p2p_l, m3_max_l = compute_oscillation_stats(w_tail, "m3_lsb", 6)
        m8_std_m, m8_p2p_m, m8_max_m = compute_oscillation_stats(w_tail, "m8_msb", 6)
        m8_std_l, m8_p2p_l, m8_max_l = compute_oscillation_stats(w_tail, "m8_lsb", 6)

        refclk_drift = 0
        for w in w_tail:
            for key in ("m3_msb", "m3_lsb"):
                for r_idx in (6, 7):
                    for c_idx in range(6):
                        d = abs(int(w[key][r_idx][c_idx]) - int(init_w_m3[r_idx][c_idx]))
                        if d > refclk_drift:
                            refclk_drift = d

        off_e = float(np.mean([r["combined_enob_raw"] for r in off_rows])) if off_rows else 0.0
        trn_e = float(np.mean([r["combined_enob_raw"] for r in trn_tail])) if trn_tail else 0.0
        frz_e = float(np.mean([r["combined_enob_raw"] for r in frz_rows])) if frz_rows else 0.0
        m3c_e = float(np.mean([r["combined_enob_raw"] for r in m3c_rows])) if m3c_rows else 0.0

        summary = {
            "block_id": blk["id"], "label": blk["label"], "params": blk,
            "off_enob": round(off_e, 3), "trn_last60s_enob": round(trn_e, 3),
            "frz_enob": round(frz_e, 3), "m3c_enob": round(m3c_e, 3),
            "frz_enob_signal_rel": round(max(0.0, frz_e - 1.0), 3),
            "delta_m3": round(frz_e - m3c_e, 3), "lift_frz_vs_off": round(frz_e - off_e, 3),
            "m3_osc_std_lsb": round(0.5 * (m3_std_m + m3_std_l), 2),
            "m3_max_abs_lsb": round(max(m3_max_m, m3_max_l), 1),
            "m8_osc_std_lsb": round(0.5 * (m8_std_m + m8_std_l), 2),
            "m8_max_abs_lsb": round(max(m8_max_m, m8_max_l), 1),
            "refclk_max_drift_lsb": int(refclk_drift),
        }
        block_summaries.append(summary)
        print(
            f"\n[SUMMARY r35:{blk['id']}] OFF={off_e:.3f} | TRN={trn_e:.3f} | FRZ={frz_e:.3f} "
            f"(SigRel={frz_e-1.0:.3f}, Lift {frz_e-off_e:+.3f}) | M3C={m3c_e:.3f} | dM3={frz_e-m3c_e:+.3f} | "
            f"M3={summary['m3_osc_std_lsb']:.2f}/{summary['m3_max_abs_lsb']:.0f} "
            f"M8={summary['m8_osc_std_lsb']:.2f}/{summary['m8_max_abs_lsb']:.0f} ClkDr={refclk_drift}"
        )
        write_json_atomic(cli.out_json, build_output_dict())
        print(f"   [+] Checkpoint saved -> {cli.out_json} ({len(full_history)} pairs)")

    t_start = time.time()
    pwr = int(round(duty_pct))
    client.set_heaters(True, [pwr, pwr, pwr, pwr])
    print(f"\n[*] Starting Card 1 (1k/2.2k) Half-Swing 0.5x M(33) Run ({total_duration_s/60.0:.1f} min total)...")

    last_p, phase_active_w = -1, []
    phase_frozen, phase_m3_centered, frozen_am8 = False, False, {}
    pair_idx, lr_q16, reg_q16, k_active = 0, 0, 0, 1

    try:
        while running:
            elapsed = time.time() - t_start
            if elapsed >= total_duration_s:
                break
            pidx = max(pi for pi, ps in enumerate(phase_starts) if elapsed >= ps)
            cp = phases[pidx]
            blk = cp["params"]
            time_in_p = elapsed - phase_starts[pidx]

            if pidx != last_p:
                if last_p >= 0 and phases[last_p]["regler"]:
                    finalize_block_summary(phases[last_p]["block_idx"], phases[last_p]["params"], phase_active_w)
                last_p = pidx
                phase_active_w, phase_frozen, phase_m3_centered, frozen_am8 = [], False, False, {}
                print(f"\n>>> [r35 T={elapsed/60:.2f} min] P{pidx+1:02d}/{len(phases)} | {cp['name']} <<<")
                client.set_heaters(True, [pwr, pwr, pwr, pwr])
                drain_udp(client)
                send_binary_reliable(client, MAML_CMD_CENTER_WEIGHTS, payload_zero_w8)

                if cp["regler"]:
                    mom_q16 = max(0, min(65535, int(round(blk["mom"] * 65536.0))))
                    send_binary_reliable(client, 0x1E, struct.pack("<BH", 7, mom_q16))
                    send_binary_reliable(client, 0x1E, struct.pack("<BBH", 9, int(blk["m3_sh"]), int(blk["m3_l2_q8"])))
                    lr_q16 = int(round(blk["lr"] * 1024.0))
                    reg_q16 = int(blk["l2"])
                    k_active = int(blk["k"])
                else:
                    lr_q16, reg_q16, k_active = 0, 0, 1
                    temporal_profiles[f"{blk['id']}_OFF"] = measure_temporal_profile(
                        client, W_msb_si, W_lsb_si, M_msb, M_lsb, a_msb, b_msb, a_lsb, b_lsb, eval_delays, samples_per_delay=8
                    )

            if cp["regler"] and not phase_frozen and time_in_p >= trn_s and phase_active_w:
                win = phase_active_w[-freeze_avg_window:]
                for sid, key_m3, key_m8 in [(0, "m3_msb", "m8_msb"), (1, "m3_lsb", "m8_lsb")]:
                    am3 = np.clip(np.round(np.mean([w[key_m3] for w in win], axis=0)), -120, 120).astype(int)
                    am8 = np.clip(np.round(np.mean([w[key_m8] for w in win], axis=0)), -120, 120).astype(int)
                    frozen_am8[sid] = am8
                    drain_udp(client)
                    send_binary_reliable(client, 0x1E, struct.pack("<BB", 4, sid))
                    send_binary_reliable(client, 0x1E, struct.pack(
                        "<B48b42b", 8, *[int(v) for r in am3 for v in r], *[int(v) for r in am8 for v in r],
                    ))
                lr_q16, reg_q16, k_active, phase_frozen = 0, 0, 1, True
                print(f"    --> WEIGHT FREEZE (M3+M8, 1 min) @ T={elapsed/60:.2f} min ({len(win)}-pt avg, LR=0)")
                temporal_profiles[f"{blk['id']}_FRZ"] = measure_temporal_profile(
                    client, W_msb_si, W_lsb_si, M_msb, M_lsb, a_msb, b_msb, a_lsb, b_lsb, eval_delays, samples_per_delay=8
                )

            if cp["regler"] and phase_frozen and not phase_m3_centered and time_in_p >= (trn_s + frz_s):
                for sid in (0, 1):
                    am8 = frozen_am8.get(sid, np.zeros((7, 6), dtype=int))
                    drain_udp(client)
                    send_binary_reliable(client, 0x1E, struct.pack("<BB", 4, sid))
                    send_binary_reliable(client, 0x1E, struct.pack(
                        "<B48b42b", 8, *[int(v) for r in init_w_m3 for v in r], *[int(v) for r in am8 for v in r],
                    ))
                phase_m3_centered = True
                print(f"    --> M3 CENTERED (M8 ONLY, 1 min) @ T={elapsed/60:.2f} min (LR=0)")
                temporal_profiles[f"{blk['id']}_M3C"] = measure_temporal_profile(
                    client, W_msb_si, W_lsb_si, M_msb, M_lsb, a_msb, b_msb, a_lsb, b_lsb, eval_delays, samples_per_delay=8
                )

            rm = None
            for _att in range(4):
                try:
                    drain_udp(client)
                    send_binary_reliable(client, 0x1E, struct.pack("<BB", 4, 0))
                    if not client.set_w33_matrix(W_msb_si):
                        raise RuntimeError("SET_W33 MSB ACK missed")
                    rm = execute_strata_beat(client, t_min_us, t_max_us, num_strata, lr_q16, reg_q16, k_active, M_msb, a_msb, b_msb)
                    break
                except RuntimeError:
                    time.sleep(0.1)
            if rm is None:
                continue

            rl = None
            for _att in range(4):
                try:
                    drain_udp(client)
                    send_binary_reliable(client, 0x1E, struct.pack("<BB", 4, 1))
                    if not client.set_w33_matrix(W_lsb_si):
                        raise RuntimeError("SET_W33 LSB ACK missed")
                    rl = execute_strata_beat(client, t_min_us, t_max_us, num_strata, lr_q16, reg_q16, k_active, M_lsb, a_lsb, b_lsb)
                    break
                except RuntimeError:
                    time.sleep(0.1)
            if rl is None:
                continue

            em, el = rm["enob_bits"], rl["enob_bits"]
            cb = min(9.5, max(0.0, min(4.0, em) + el * min(1.0, max(0.0, em / 4.0))))
            tm, tl = rm["telem"], rl["telem"]
            w_m3_m = [[int(v) for v in r] for r in tm.w_m3]
            w_m8_m = [[int(v) for v in r] for r in tm.w_m8]
            w_m3_l = [[int(v) for v in r] for r in tl.w_m3]
            w_m8_l = [[int(v) for v in r] for r in tl.w_m8]

            if cp["regler"] and not phase_frozen:
                phase_active_w.append({
                    "elapsed_s": round(elapsed, 1),
                    "m3_msb": w_m3_m, "m8_msb": w_m8_m, "m3_lsb": w_m3_l, "m8_lsb": w_m8_l,
                })

            rec = {
                "pair": pair_idx, "elapsed_s": round(elapsed, 1),
                "phase_idx": pidx, "block_id": blk["id"], "phase_name": cp["name"],
                "heater_on": True, "heater_duty_pct": duty_pct,
                "reglering_on": cp["regler"],
                "weights_frozen_hold": bool(phase_frozen),
                "m3_centered_hold": bool(phase_m3_centered),
                "k_active": k_active,
                "enob_msb": round(em, 2), "enob_lsb": round(el, 2), "combined_enob_raw": round(cb, 2),
                "loss_msb": round(rm["loss_lsb2"], 1), "loss_lsb": round(rl["loss_lsb2"], 1),
                "w8_msb_range": [min(min(r) for r in w_m8_m), max(max(r) for r in w_m8_m)],
                "w8_lsb_range": [min(min(r) for r in w_m8_l), max(max(r) for r in w_m8_l)],
                "w3_msb_range": [min(min(r) for r in w_m3_m[:6]), max(max(r) for r in w_m3_m[:6])],
                "w3_lsb_range": [min(min(r) for r in w_m3_l[:6]), max(max(r) for r in w_m3_l[:6])],
            }
            if pair_idx % 3 == 0:
                rec["w8_msb"], rec["w8_lsb"], rec["w3_msb"], rec["w3_lsb"] = w_m8_m, w_m8_l, w_m3_m, w_m3_l
            full_history.append(rec)

            if pair_idx % 10 == 0:
                print(
                    f"Pair {pair_idx:5d} [{int(elapsed//60):02d}:{int(elapsed%60):02d}] "
                    f"r35:{blk['id']} (K={k_active}) | Comb: {cb:.2f} b | "
                    f"FRZ={phase_frozen} M3C={phase_m3_centered} | "
                    f"W3={rec['w3_msb_range']} W8={rec['w8_msb_range']}"
                )
                live_tmp = "FPGA_code/temporal_5strata/temporal_live_status.json.tmp"
                live_dst = "FPGA_code/temporal_5strata/temporal_live_status.json"
                try:
                    with open(live_tmp, "w") as fl:
                        json.dump({
                            "metadata": {"num_strata": num_strata, "t_min_us": t_min_us, "t_max_us": t_max_us},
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

        if last_p >= 0 and phases[last_p]["regler"]:
            finalize_block_summary(phases[last_p]["block_idx"], phases[last_p]["params"], phase_active_w)

    finally:
        print("\n[*] [card1_r35] Safely disabling heaters and centering compensation weights...")
        client.set_heaters(False, [0, 0, 0, 0])
        try:
            send_binary_reliable(client, MAML_CMD_CENTER_WEIGHTS, payload_zero_w8)
        except Exception:
            pass
        write_json_atomic(cli.out_json, build_output_dict())
        print(f"[+] [card1_r35] Final JSON saved ({len(full_history)} pairs, {len(block_summaries)} blocks) -> {cli.out_json}")


if __name__ == "__main__":
    main()
