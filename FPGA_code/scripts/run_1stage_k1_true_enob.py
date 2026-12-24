#!/usr/bin/env python3
"""
1-Stage Single-Matrix K=1 Cumulative Training with TRUE Signal-Relative ENOB.

Strict Anti-AI-Slop Rules (2026-12-19):
  - NO 2-stage bit-slicing, NO thermal stress (heaters OFF).
  - On-chip 64-vector Gain + DC-offset calibration inside T120 (common scalar gain
    with hard minimum floor -> z_target is a TRUE vector-in / vector-out calculation).
  - ONLY reports TRUE signal-relative metrics:
      sig_RMS (LSB), RMSE (LSB), AC_RMSE (LSB), corr(y, z_target),
      TRUE SNR = 20 * log10(sig_RMS / RMSE), TRUE ENOB = log2(sig_RMS / RMSE).
  - Cumulative training: weights (M3, M8) are NEVER reset between checkpoints!
    Every --checkpoint-sec (default 120s):
      1) Save trained (M3, M8) weights
      2) Evaluate COMP ON (FRZ, LR=0) on 60 fresh random vectors
      3) Switch COMP OFF (M8=0, M3=init) and evaluate COMP OFF on 60 fresh vectors
      4) Restore exact saved (M3, M8) weights via 0x1E subcmd 8 and CONTINUE training!
  - Logs verified 1/100 hardware truth spot-checks (x_in, z_target, adc49_out) from T120.
"""
import argparse
import json
import math
import os
import struct
import sys
import time
from pathlib import Path
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from gui.udp_client import (
    MamlUdpClient,
    MAML_CMD_CENTER_WEIGHTS,
    MAML_CMD_BATCH_STEP,
    MAML_CMD_CONFIG_GAIN_EXP,
    COLOR_WHITE,
)
from FPGA_code.scripts.run_card1_extended_thermal_sweep import (
    drain_udp,
    send_binary_reliable,
    build_custom_weights_payload,
)

SPOT_FMT = "<IBBHIII6i6h6h6h6h"  # 92 bytes
BEST_FMT = "<IBBBBIIII48b42b"    # 114 bytes


def read_best_ckpt(c: MamlUdpClient) -> dict:
    drain_udp(c)
    raw = c._send_binary(0x1E, struct.pack("<B", 13))
    if not raw or len(raw) < 114:
        raise RuntimeError(f"BEST_CKPT read failed (len={len(raw) if raw else None})")
    u = struct.unpack(BEST_FMT, raw[:114])
    loss_10 = u[7]
    sig_10 = u[8]
    rmse_10 = math.sqrt(max(loss_10, 0) / 6.0)
    sig_rms_10 = math.sqrt(max(sig_10, 0) / 6.0)
    snr_10 = 20.0 * math.log10(max(sig_rms_10 / max(rmse_10, 1e-6), 1e-6)) if sig_10 > 0 else -99.0
    enob_10 = math.log2(max(sig_rms_10 / max(rmse_10, 1e-6), 1e-6)) if sig_10 > 0 else -9.9
    flat_m3 = list(u[9:57])
    flat_m8 = list(u[57:99])
    return {
        "anchor_l2_en": u[2],
        "best_valid": u[3],
        "best_seq": u[5],
        "best_epoch": u[6],
        "best_loss_10": loss_10,
        "best_sig_10": sig_10,
        "rmse_10": round(rmse_10, 2),
        "sig_rms_10": round(sig_rms_10, 2),
        "snr_10_db": round(snr_10, 2),
        "enob_10": round(enob_10, 3),
        "w_m3": [flat_m3[r * 6:(r + 1) * 6] for r in range(8)],
        "w_m8": [flat_m8[r * 6:(r + 1) * 6] for r in range(7)],
    }


def config_best_ckpt(c: MamlUdpClient, action: int, anchor_l2: int) -> None:
    send_binary_reliable(c, 0x1E, struct.pack("<BBB", 12, action, anchor_l2))


def set_t120_trend(c: MamlUdpClient, action: int, cur_bin: int, enable: int) -> None:
    """0x1E subcmd 18: action 0=reset RAM (continue_trend=0), 1=keep RAM (continue_trend=1)."""
    send_binary_reliable(c, 0x1E, struct.pack("<BBBB", 18, int(action) & 0xFF, int(cur_bin) & 0xFF, int(enable) & 0xFF))


def read_t120_trend(c: MamlUdpClient, n_bins: int = 120) -> list:
    """0x1E subcmd 19: read out T120 on-chip 120-bin fine-grained training trend curve."""
    bins = []
    for sb in range(0, min(120, n_bins), 20):
        drain_udp(c)
        raw = c._send_binary(0x1E, struct.pack("<BB", 19, sb))
        if not raw or len(raw) < 8:
            break
        magic, mtype, start_b, nb, _ = struct.unpack("<IBBBB", raw[:8])
        if mtype != 0x9E:
            break
        for k in range(nb):
            off = 8 + k * 20
            if off + 20 > len(raw):
                break
            sig_sum, loss_sum, cnt = struct.unpack("<QQI", raw[off:off + 20])
            enob = round(0.5 * math.log2(sig_sum / max(loss_sum, 1)), 4) if (cnt > 0 and sig_sum > 0 and loss_sum > 0) else None
            snr = round(10.0 * math.log10(sig_sum / max(loss_sum, 1)), 2) if (cnt > 0 and sig_sum > 0 and loss_sum > 0) else None
            bins.append({"bin": start_b + k, "cnt": cnt, "sig_sum": sig_sum, "loss_sum": loss_sum, "enob": enob, "snr_db": snr})
    return bins


def read_spot(c: MamlUdpClient) -> dict:
    drain_udp(c)
    raw = c._send_binary(0x1E, struct.pack("<B", 11))
    if not raw or len(raw) < 92:
        raise RuntimeError(f"SPOT read failed (len={len(raw) if raw else None})")
    u = struct.unpack(SPOT_FMT, raw[:92])
    return {
        "common_gain_mode": u[2],
        "delay_us": u[3],
        "epoch": u[4],
        "sig_var_6col": u[5],
        "loss_var_6col": u[6],
        "alpha": [v / 65536.0 for v in u[7:13]],
        "beta": list(u[13:19]),
        "x_ref": list(u[19:25]),
        "z_target": list(u[25:31]),
        "adc49_sig": list(u[31:37]),
    }


def load_weights_exact(c: MamlUdpClient, w_m3: list, w_m8: list) -> None:
    """Restore exact M3[8][6] and M8[7][6] int8 weights into T120 WITHOUT recalibrating."""
    flat_m3 = [max(-120, min(120, int(w_m3[r][j]))) for r in range(8) for j in range(6)]
    flat_m8 = [max(-120, min(120, int(w_m8[r][j]))) for r in range(7) for j in range(6)]
    payload = struct.pack("<B48b42b", 8, *flat_m3, *flat_m8)
    send_binary_reliable(c, 0x1E, payload)


def evaluate_fresh_vectors(c: MamlUdpClient, W: np.ndarray, alp: np.ndarray, bet: np.ndarray,
                           dly_us: int, n_vecs: int = 60) -> dict:
    pkt = struct.pack("<BBHHHH", 1, 1, dly_us, dly_us, 0, 0)
    ys, tgts = [], []
    for _ in range(n_vecs):
        drain_udp(c)
        raw = c._send_binary(MAML_CMD_BATCH_STEP, pkt)
        if raw and len(raw) >= c.TELEM_SIZE:
            t = c._parse_hw_telemetry(raw)
            xv = np.array(t.x_ref, dtype=float)
            tgts.append((xv @ W.astype(float)) * alp + bet)
            ys.append(np.array(t.adc49_sig, dtype=float))
    Y = np.array(ys)
    T = np.array(tgts)
    E = Y - T
    s_all = float(np.sqrt(np.mean(np.var(T, axis=0))))
    e_all = float(np.sqrt(np.mean(E ** 2)))
    e_ac_all = float(np.sqrt(np.mean(np.var(E, axis=0))))
    corrs = [float(np.corrcoef(Y[:, j], T[:, j])[0, 1]) for j in range(6)]
    col_enobs = []
    for j in range(6):
        sj = float(np.std(T[:, j]))
        ej = float(np.sqrt(np.mean(E[:, j] ** 2)))
        col_enobs.append(round(math.log2(max(sj / max(ej, 1e-6), 1e-6)), 2))
    return {
        "n": len(Y),
        "sig_rms": round(s_all, 1),
        "rmse": round(e_all, 1),
        "ac_rmse": round(e_ac_all, 1),
        "mean_corr": round(float(np.mean(corrs)), 3),
        "col_corrs": [round(v, 3) for v in corrs],
        "true_snr_db": round(20.0 * math.log10(max(s_all / max(e_all, 1e-6), 1e-6)), 2),
        "true_enob": round(math.log2(max(s_all / max(e_all, 1e-6), 1e-6)), 3),
        "col_enobs": col_enobs,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--delay-us", type=int, default=5000)
    ap.add_argument("--k-batch", type=int, default=1)
    ap.add_argument("--fhp-avg", type=int, default=1, help="Repeated FHP measurements averaged per input vector (1..64)")
    ap.add_argument("--lr", type=float, default=0.02, help="Learning rate (Q10 = lr * 1024)")
    ap.add_argument("--mom", type=float, default=0.90, help="SGD momentum (0.0..0.98)")
    ap.add_argument("--l2", type=int, default=64, help="L2 regularization Q16")
    ap.add_argument("--anchor-l2", type=int, default=0, help="1=L2 pulls toward T120 local 10-sample best_weights instead of W_null")
    ap.add_argument("--m3-r6-mask", type=lambda x: int(x, 0), default=0, help="6-bit col mask for training M(3) R6 (e.g. 0x15 for 3/6)")
    ap.add_argument("--m8-r6-mask", type=lambda x: int(x, 0), default=0, help="6-bit col mask for training M(8) R6 bias (e.g. 0x3F for all 6)")
    ap.add_argument("--cal-json", default="FPGA_code/config/card1_36cell_4quad_cal_5ms.json", help="Path to 36-cell or 108-cell calibration JSON")
    ap.add_argument("--preset-m3-m8-null", type=int, default=0, help="1=preset M(3) & M(8) starting weights to calibrated W_null (+rand_init)")
    ap.add_argument("--trim-ref", type=int, default=-1, help="If >=0, set persistent TRIM_REF DAC (0x1E subcmd 15)")
    ap.add_argument("--raw-4quad", type=int, default=0, help="1=use clean signed 4-quadrant W[-16..+20] with zero hidden offset (for patched Vref)")
    ap.add_argument("--trim-dac38", type=int, default=0, help="Ref 38 TRIM_DAC (-120..+120)")
    ap.add_argument("--dac2-zero", type=int, default=0, help="Physical DAC_2 center offset (e.g. -48)")
    ap.add_argument("--x-span", type=int, default=0, help="Physical DAC_2 half-swing override (e.g. 40 -> [-88..-8])")
    ap.add_argument("--m3-diag-init", type=int, default=20, help="Initial diagonal on M3 R0..R5")
    ap.add_argument("--rand-init", type=int, default=0, help="Light random +/-N LSB init on M3[0..5] & M8[0..5] AFTER 0-cal (OFF stays 0)")
    ap.add_argument("--m3-shift", type=int, default=6, help="M3 grad shift (6=1x, 5=2x, 4=4x)")
    ap.add_argument("--m3-l2-scale", type=int, default=128, help="M3 L2 scale Q8 (128=0.5x, 32=0.125x)")
    ap.add_argument("--w-clamp", type=int, default=90, help="Compensation weight clamp rail (+/-LSB, 40..127)")
    ap.add_argument("--max-clamped-frac", type=float, default=0.25, help="Auto-stop if >frac of M3 or M8 weights are clamped for 2 consecutive CPs (0=off)")
    ap.add_argument("--rollback-patience-min", type=float, default=0.0, help="If >0, restore best CP weights if no new ON ENOB record for N minutes")
    ap.add_argument("--alt-freeze", type=int, default=0, help="1=alternating freeze per CP (odd CP: freeze M3/train M8, even CP: freeze M8/train M3)")
    ap.add_argument("--m3-unlock-min", type=float, default=0.0, help="If >0, freeze M(3) and train ONLY M(8) for the first N minutes, then unlock M(3)")
    ap.add_argument("--m3-reset-min", type=float, default=0.0, help="If >0, at this minute save M(3) and reset M(3) back to start weights (frozen)")
    ap.add_argument("--m3-restore-min", type=float, default=0.0, help="If >0, at this minute restore saved M(3) weights and unlock M(3) again")
    ap.add_argument("--both-reset-freeze-min", type=float, default=0.0, help="If >0, at this minute reset BOTH M(3) and M(8) to start weights and freeze both")
    ap.add_argument("--both-freeze-until-min", type=float, default=0.0, help="If >0, freeze BOTH M(3) and M(8) at start weights until this minute, then unlock both")
    ap.add_argument("--continue-trend", type=int, default=0, help="0=reset T120 on-chip trend RAM at start, 1=keep & accumulate onto previous runs in T120 RAM")
    ap.add_argument("--trend-bins", type=int, default=120, help="Number of T120 on-chip trend bins across the run (1..120)")
    ap.add_argument("--heat-on-min", type=float, default=-1.0, help="If >=0, turn ON heaters at this minute")
    ap.add_argument("--heat-pct", type=int, default=50, help="Heater duty percentage (0..100) when --heat-on-min triggers")
    ap.add_argument("--h02-schedule", type=int, default=0, help="1=H02 layer-isolation schedule: 0-5m M8, 5-10m M3+M8, 10-15m M3-only (M8 held), 15-25m M3+M8, 25-30m M3-only (both rst), 30-35m M8-only (both rst), 35-40m both-rst-frozen")
    ap.add_argument("--jumper-mode", type=int, default=3, help="1=OFF, 2=Bypass Sigmoid(10) (linear M8 output), 3=Use Sigmoid(10)")
    ap.add_argument("--resume-json", default="", help="Resume exact alpha/beta/M3/M8/anchor from a previous run JSON without recalibrating")
    ap.add_argument("--w-center", type=int, default=8, help="Mean weight of 6x6 W_M33 matrix (8 for 4.0ms, 10 for 5.0ms)")
    ap.add_argument("--common-gain", type=int, default=0, help="1=common scalar alpha across 6 cols, 0=per-col alpha with hard floor")
    ap.add_argument("--frz-vecs", type=int, default=40, help="Fresh vectors for FRZ eval")
    ap.add_argument("--off-vecs", type=int, default=20, help="Few fresh vectors for OFF eval")
    ap.add_argument("--checkpoint-sec", type=float, default=120.0, help="Training seconds per checkpoint")
    ap.add_argument("--checkpoints", type=int, default=6, help="Number of cumulative checkpoints")
    ap.add_argument("--out-json", default="FPGA_code/logs/1stage_k1_true_enob_run1.json")
    args = ap.parse_args()

    os.makedirs(os.path.dirname(os.path.abspath(args.out_json)), exist_ok=True)
    lr_q10 = 0 if args.lr <= 0.0 else max(1, int(round(args.lr * 1024.0)))
    mom_q16 = max(0, min(64500, int(round(args.mom * 65536.0))))

    # Load 36-cell calibrated W_phys + clean digital target matrix W_ideal_int!
    # T120 uses g_tel.w_m33 (= W_ideal_int) for z_target, and adds g_hid_w_m33 (= W_phys - W_ideal_int)
    # ONLY to the physical M(33) DACs — so physical silicon computes W_ideal_int at +0.85 b / corr=0.865!
    cal = json.load(open(REPO_ROOT / args.cal_json))
    W_ideal = np.array([
        [+1.0, -0.6, +0.8, -0.5, +0.9, -0.7],
        [-0.6, +1.0, -0.5, +0.8, -0.7, +0.9],
        [+0.8, -0.5, +1.0, -0.6, +0.7, -0.8],
        [-0.5, +0.8, -0.6, +1.0, -0.8, +0.7],
        [+0.9, -0.7, +0.7, -0.8, +1.0, -0.6],
        [-0.7, +0.9, -0.8, +0.7, -0.6, +1.0],
    ], dtype=float)
    W_ideal_pos = (W_ideal + 1.0) * 0.45 + 0.10  # [0.10..1.00]
    W = np.round(W_ideal_pos * 20.0).astype(np.int32)  # Clean digital target matrix [2..20]
    if args.raw_4quad:
        W = np.round(W_ideal * 20.0).astype(np.int32)
        W_phys = W.copy()
        W_hid_cal = np.zeros((6, 6), dtype=np.int32)
        print(f"[*] Using RAW 4-quadrant signed matrix W [{np.min(W)}..{np.max(W)}] with W_hid_cal=0")
    elif "W_phys_direct" in cal and "W_ideal_int" in cal:
        W = np.array(cal["W_ideal_int"], dtype=np.int32)
        W_phys = np.array(cal["W_phys_direct"], dtype=np.int32)
        print(f"[*] Loaded direct start-up W_phys_direct [{np.min(W_phys)}..{np.max(W_phys)}] from {args.cal_json}")
    else:
        k_pos = np.array(cal["k_pos"], dtype=float)
        W_null = np.array(cal["W_null"], dtype=float)
        W_phys = np.zeros((6, 6), dtype=float)
        target_g_scale = 0.30 if cal.get("delay_us", 5000) >= 5500 else 0.70
        w_phys_max = 20 if cal.get("delay_us", 5000) >= 5500 else 35
        for r in range(6):
            for j in range(6):
                W_phys[r, j] = W_null[r, j] + (W_ideal_pos[r, j] * target_g_scale) / max(k_pos[r, j], 0.012)
        W_phys = np.clip(np.round(W_phys), 0, w_phys_max).astype(np.int32)
        W_phys[:, 5] = np.clip(W_phys[:, 5] - 2, 0, w_phys_max)  # DC-center Col 5
    W_hid_cal = np.clip(W_phys - W, -120, 120).astype(np.int32)

    udp_timeout = max(2.5, args.k_batch * max(1, args.fhp_avg) * 0.015 + 1.5)
    c = MamlUdpClient("192.168.1.50", 5000, timeout=udp_timeout)
    c.set_heaters(False, [0, 0, 0, 0])
    c.set_config(
        mode=0, jumper_mode=args.jumper_mode, led_switches=3, max_meas_win_pct=100, hadamard_khz=500,
        inner_loop_n=100, seed_pct=28, seed_mode=1, w_hid_mag=0, trim_hid_mag=args.trim_dac38,
        hadamard_delay_us=args.delay_us, lr_inner_q16=lr_q10,
    )
    if args.trim_ref >= 0:
        send_binary_reliable(c, 0x1E, struct.pack("<BB", 15, args.trim_ref & 0xFF))
        time.sleep(0.05)
        print(f"[*] Set persistent TRIM_REF DAC = {args.trim_ref}")
    r5_en = int(cal.get("row5_pedestal_en", 0))
    r5_dac2 = int(cal.get("row5_pedestal_dac2", 0))
    send_binary_reliable(
        c, 0x1E,
        struct.pack("<BbBBb", 16, max(-80, min(80, args.dac2_zero)), max(0, min(100, args.x_span)), r5_en, max(-120, min(120, r5_dac2)))
    )
    if args.dac2_zero != 0 or args.x_span > 0 or r5_en:
        print(f"[*] Set DAC_2 center={args.dac2_zero:+d}, span=±{args.x_span}, row5_pedestal={r5_en} (dac2={r5_dac2:+d})")
    c._send_binary(0x13, struct.pack("<BB", 1, 1))
    c.set_data_color(COLOR_WHITE, 0.0)
    c._send_binary(MAML_CMD_CONFIG_GAIN_EXP, struct.pack("<BBHB", 1, 1, 256, max(40, min(127, args.w_clamp))))  # x in ±80

    # Baseline M3 (staircase on R6/R7 + optional gentle diagonal on R0..R5 so x reaches Sigmoid(4))
    cfg = json.load(open("FPGA_code/config/w3_staircase_pattern.json"))
    init_w_m3 = [row[:] for row in cfg["w_m3_lsb"]]
    for i in range(6):
        for j in range(6):
            init_w_m3[i][j] = args.m3_diag_init if i == j else 0
    w_m8_zero = [[0] * 6 for _ in range(7)]
    payload_off = build_custom_weights_payload(init_w_m3, w_m8_zero, 1)
    send_binary_reliable(c, MAML_CMD_CENTER_WEIGHTS, payload_off)

    c.set_w33_matrix(W.tolist())
    # Apply 36-cell physical calibration offset via hidden offset (0x1E subcmd 2) so DACs get W_phys while z_target uses W!
    flat_hid = [int(W_hid_cal[r, j]) for r in range(6) for j in range(6)]
    send_binary_reliable(c, 0x1E, struct.pack("<B36b", 2, *flat_hid))
    time.sleep(0.15)

    resume_data = None
    if args.resume_json:
        resume_data = json.load(open(REPO_ROOT / args.resume_json))
        print(f"[*] RESUME MODE: preserving T120 RAM alpha/beta & best-anchor from {args.resume_json} (NO recalibration!)")
    else:
        # On-chip 64-vector Gain + DC-offset calibration inside T120 (with hard min_alpha floor >= 0.0156!)
        print(f"[*] T120 on-chip 64-vector calibration at t={args.delay_us/1000:.2f} ms (common_gain={args.common_gain}, W_center=+{args.w_center})...")
        c._send_binary(0x1E, struct.pack("<BBHBH", 10, 64, args.delay_us, args.common_gain, 1024))
        time.sleep(0.15)

    # Set momentum & M3 shift (6=1x, 5=2x, 4=4x) + M3 L2 scale Q8 (32=0.125x)
    c._send_binary(0x1E, struct.pack("<BH", 7, mom_q16))
    c._send_binary(0x1E, struct.pack("<BBH", 9, args.m3_shift, args.m3_l2_scale))

    sp0 = read_spot(c)
    alp = np.array(sp0["alpha"], dtype=float)
    bet = np.array(sp0["beta"], dtype=float)
    if resume_data:
        res_bet = np.array(resume_data["beta"], dtype=float)
        if not np.allclose(bet, res_bet, atol=1.0):
            raise RuntimeError(
                f"RESUME ABORTED: T120 RAM beta {bet.tolist()} != saved beta {res_bet.tolist()} "
                "(board power-cycled? Refusing to silently recalibrate!)"
            )
    print(f"[*] Calibrated T120 common alpha = {[round(a, 4) for a in alp]} | beta = {bet.astype(int).tolist()}")
    print(f"[*] Hyperparams: K={args.k_batch} | LR={args.lr} (Q10={lr_q10}) | Mom={args.mom} | L2={args.l2} | M3_diag_init=+{args.m3_diag_init}")

    # Initial Baseline (t = 0 min, COMP OFF at exact M3=0, M8=0)
    off0 = evaluate_fresh_vectors(c, W, alp, bet, args.delay_us, n_vecs=args.off_vecs)
    print(f"\n[CP 0 | t= 0.0m | COMP OFF] sig={off0['sig_rms']} | RMSE={off0['rmse']} | corr={off0['mean_corr']} | ÄKTA SNR={off0['true_snr_db']:+.2f} dB | ÄKTA ENOB={off0['true_enob']:+.3f} b | cols={off0['col_enobs']}")

    if resume_data and resume_data.get("checkpoints"):
        last_cp = resume_data["checkpoints"][-1]
        log_data = {
            "config": vars(args),
            "W_m33": W.tolist(),
            "alpha": alp.tolist(),
            "beta": bet.tolist(),
            "initial_off": resume_data["initial_off"],
            "checkpoints": [cp_item for cp_item in resume_data["checkpoints"]],
            "spot_checks_1in100": [sp_item for sp_item in resume_data.get("spot_checks_1in100", [])],
            "best_checkpoints_10": [bk_item for bk_item in resume_data.get("best_checkpoints_10", [])],
        }
        cp_offset = int(last_cp["cp"])
        time_offset_min = float(last_cp["cum_min"])
        config_best_ckpt(c, 2, args.anchor_l2)  # Preserve g_best anchor!
        last_best_seq = resume_data["best_checkpoints_10"][-1]["best_seq"] if resume_data.get("best_checkpoints_10") else 0
    else:
        log_data = {
            "config": vars(args),
            "W_m33": W.tolist(),
            "alpha": alp.tolist(),
            "beta": bet.tolist(),
            "initial_off": off0,
            "checkpoints": [],
            "spot_checks_1in100": [],
            "best_checkpoints_10": [],
        }
        cp_offset = 0
        time_offset_min = 0.0
        config_best_ckpt(c, 0, args.anchor_l2)
        last_best_seq = 0
    send_binary_reliable(c, 0x1E, struct.pack("<BBBB", 14, args.m3_r6_mask & 0x3F, 0, args.m8_r6_mask & 0x3F))

    pkt_trn = struct.pack("<BBHHHH", args.k_batch, max(1, min(64, args.fhp_avg)), args.delay_us, args.delay_us, lr_q10, args.l2)
    total_steps = int(resume_data["checkpoints"][-1]["total_steps"]) if (resume_data and resume_data.get("checkpoints")) else 0
    last_spot_epoch = -1
    if resume_data and resume_data.get("checkpoints"):
        last_cp = resume_data["checkpoints"][-1]
        saved_m3 = [row[:] for row in last_cp["w_m3"]]
        saved_m8 = [row[:] for row in last_cp["w_m8"]]
        load_weights_exact(c, saved_m3, saved_m8)
        time.sleep(0.05)
        with open(args.out_json, "w") as f:
            json.dump(log_data, f, indent=2)
        print(f"[*] Resumed & stitched {len(log_data['checkpoints'])} CPs (0..{time_offset_min:.1f}m) from {args.resume_json}")
    else:
        saved_m3 = [row[:] for row in init_w_m3]
        saved_m8 = [row[:] for row in w_m8_zero]

    # Optional preset to calibrated M(3)/M(8) W_null + light random initialization (+/-rand_init LSB) AFTER 0-cal!
    if args.preset_m3_m8_null and "m3" in cal and "m8" in cal:
        w3_null = np.array(cal["m3"]["W_null"], dtype=float)
        w8_null = np.array(cal["m8"]["W_null"], dtype=float)
        for r in range(6):
            for j in range(6):
                saved_m3[r][j] = int(np.clip(round(w3_null[r, j]), -40, 40))
                saved_m8[r][j] = int(np.clip(round(w8_null[r, j]), -40, 40))
        print(f"[*] Preset M3[0..5] & M8[0..5] to calibrated W_null (M3 range [{np.min(w3_null):.1f},{np.max(w3_null):.1f}], M8 range [{np.min(w8_null):.1f},{np.max(w8_null):.1f}])")

    if (not resume_data) and args.rand_init > 0:
        rng = np.random.default_rng(42)
        for r in range(6):
            for j in range(6):
                saved_m3[r][j] = int(np.clip(saved_m3[r][j] + int(rng.integers(-args.rand_init, args.rand_init + 1)), -60, 60))
                saved_m8[r][j] = int(np.clip(saved_m8[r][j] + int(rng.integers(-args.rand_init, args.rand_init + 1)), -60, 60))
        load_weights_exact(c, saved_m3, saved_m8)
        time.sleep(0.05)
        print(f"[*] Applied light random init ±{args.rand_init} LSB to M3[0..5] & M8[0..5] (COMP OFF stays exact 0)")
    elif args.preset_m3_m8_null and "m3" in cal and "m8" in cal:
        load_weights_exact(c, saved_m3, saved_m8)
        time.sleep(0.05)

    prev_w3_vec = np.array(saved_m3[:6], dtype=float).ravel() if (resume_data and resume_data.get("checkpoints")) else None
    prev_w8_vec = np.array(saved_m8, dtype=float).ravel() if (resume_data and resume_data.get("checkpoints")) else None
    clamp_streak = 0
    best_rec_enob = -99.0
    best_rec_m3 = [row[:] for row in saved_m3]
    best_rec_m8 = [row[:] for row in saved_m8]
    best_rec_time_min = time_offset_min
    m3_start_snapshot = [row[:] for row in saved_m3]
    m8_start_snapshot = [row[:] for row in saved_m8]
    m3_saved_before_reset = None
    m3_reset_active = False
    both_reset_active = False
    if resume_data and resume_data.get("checkpoints"):
        m3_start_snapshot = [row[:] for row in resume_data["checkpoints"][0]["w_m3"]]
        m8_start_snapshot = [row[:] for row in resume_data["checkpoints"][0]["w_m8"]]
        best_cp_item = max(resume_data["checkpoints"], key=lambda x: x["frz"]["true_enob"])
        best_rec_enob = float(best_cp_item["frz"]["true_enob"])
        best_rec_m3 = [row[:] for row in best_cp_item["w_m3"]]
        best_rec_m8 = [row[:] for row in best_cp_item["w_m8"]]
        best_rec_time_min = float(best_cp_item["cum_min"])

    # Initialize T120 on-chip fine-grained trend accumulator (0=reset for Run 1, 1=continue/average in RAM)
    n_trend_bins = max(1, min(120, args.trend_bins))
    total_run_sec = max(1.0, args.checkpoints * args.checkpoint_sec)
    set_t120_trend(c, 1 if args.continue_trend else 0, 0, 1)
    last_trend_bin = 0
    heaters_active = False
    print(f"[*] T120 On-Chip Trend Curve: continue_trend={args.continue_trend} ({'KEEP & AVERAGE RAM' if args.continue_trend else 'RESET RAM'}), bins={n_trend_bins}")

    for cp in range(1, args.checkpoints + 1):
        elapsed_before_min = time_offset_min + (cp - 1) * (args.checkpoint_sec / 60.0)
        if args.heat_on_min >= 0.0 and (not heaters_active) and elapsed_before_min >= args.heat_on_min:
            c.set_heaters(True, [args.heat_pct] * 4)
            heaters_active = True
            print(f"  [HEAT-ON] CP {cp} (t={elapsed_before_min:.1f}m): Armed 4 heaters at {args.heat_pct}% duty!")
        # Handle H02 explicit layer-isolation schedule if enabled
        if args.h02_schedule:
            if elapsed_before_min < 5.0:
                frz_m3, frz_m8, tag_s = 1, 0, "M8-ONLY (cold)"
            elif elapsed_before_min < 10.0:
                frz_m3, frz_m8, tag_s = 0, 0, "M3+M8 (cold)"
            elif elapsed_before_min < 15.0:
                frz_m3, frz_m8, tag_s = 0, 1, "M3-ONLY (M8 held @10m, 50% HEAT)"
            elif elapsed_before_min < 25.0:
                frz_m3, frz_m8, tag_s = 0, 0, "M3+M8 (50% HEAT)"
            elif elapsed_before_min < 30.0:
                if abs(elapsed_before_min - 25.0) < 0.05:
                    saved_m3 = [row[:] for row in m3_start_snapshot]
                    saved_m8 = [row[:] for row in m8_start_snapshot]
                    print("  [H02 @ 25.0m] Reset BOTH M(3) & M(8) -> start weights | M(3) ON, M(8) FROZEN!")
                frz_m3, frz_m8, tag_s = 0, 1, "M3-ONLY from start (50% HEAT)"
            elif elapsed_before_min < 35.0:
                if abs(elapsed_before_min - 30.0) < 0.05:
                    saved_m3 = [row[:] for row in m3_start_snapshot]
                    saved_m8 = [row[:] for row in m8_start_snapshot]
                    print("  [H02 @ 30.0m] Reset BOTH M(3) & M(8) -> start weights | M(3) FROZEN, M(8) ON!")
                frz_m3, frz_m8, tag_s = 1, 0, "M8-ONLY from start (50% HEAT)"
            else:
                if abs(elapsed_before_min - 35.0) < 0.05:
                    saved_m3 = [row[:] for row in m3_start_snapshot]
                    saved_m8 = [row[:] for row in m8_start_snapshot]
                    print("  [H02 @ 35.0m] Reset BOTH M(3) & M(8) -> start weights | BOTH FROZEN!")
                frz_m3, frz_m8, tag_s = 1, 1, "BOTH-FROZEN (50% HEAT)"
            if cp > 1 or (resume_data and resume_data.get("checkpoints")):
                load_weights_exact(c, saved_m3, saved_m8)
                time.sleep(0.05)
            send_binary_reliable(c, 0x1E, struct.pack("<BBB", 17, frz_m3, frz_m8))
            print(f"  [H02] CP {cp} (t={elapsed_before_min:.1f}m): {tag_s}")
        else:
            # Handle timed BOTH M(3)+M(8) reset-to-start-and-freeze (e.g. 25-30m sanity check)
            if args.both_reset_freeze_min > 0.0 and elapsed_before_min >= args.both_reset_freeze_min:
                if not both_reset_active:
                    saved_m3 = [row[:] for row in m3_start_snapshot]
                    saved_m8 = [row[:] for row in m8_start_snapshot]
                    both_reset_active = True
                    m3_reset_active = False
                    print(f"  [BOTH-RESET-FREEZE] CP {cp} (t={elapsed_before_min:.1f}m): Reset BOTH M(3) & M(8) -> start weights (BOTH FROZEN)")
            # Handle timed M(3) reset-to-start -> restore-and-unlock ablation (e.g. 20-25m reset, 25-30m restore)
            elif args.m3_reset_min > 0.0 and args.m3_restore_min > args.m3_reset_min:
                if (not m3_reset_active) and elapsed_before_min >= args.m3_reset_min and elapsed_before_min < args.m3_restore_min:
                    m3_saved_before_reset = [row[:] for row in saved_m3]
                    saved_m3 = [row[:] for row in m3_start_snapshot]
                    m3_reset_active = True
                    print(f"  [M3-RESET-START] CP {cp} (t={elapsed_before_min:.1f}m): Saved M(3) & reset M(3) -> start weights (FROZEN until {args.m3_restore_min:.1f}m)")
                elif m3_reset_active and elapsed_before_min >= args.m3_restore_min:
                    if m3_saved_before_reset is not None:
                        saved_m3 = [row[:] for row in m3_saved_before_reset]
                    m3_reset_active = False
                    print(f"  [M3-RESTORE-ON] CP {cp} (t={elapsed_before_min:.1f}m): Restored saved M(3) weights & unlocked M(3)!")

            # Restore exact weights from previous checkpoint (NO RESET!)
            if cp > 1 or (resume_data and resume_data.get("checkpoints")) or m3_reset_active or both_reset_active:
                load_weights_exact(c, saved_m3, saved_m8)
                time.sleep(0.05)

            if both_reset_active:
                send_binary_reliable(c, 0x1E, struct.pack("<BBB", 17, 1, 1))
                print(f"  [BOTH-FROZEN] CP {cp} (t={elapsed_before_min:.1f}m): BOTH M(3) & M(8) at start weights (FROZEN)")
            elif m3_reset_active:
                send_binary_reliable(c, 0x1E, struct.pack("<BBB", 17, 1, 0))
                print(f"  [M3-RESET-FROZEN] CP {cp} (t={elapsed_before_min:.1f}m): M(3) at start weights (FROZEN), M(8) active")
            elif args.both_freeze_until_min > 0.0 and elapsed_before_min < args.both_freeze_until_min:
                send_binary_reliable(c, 0x1E, struct.pack("<BBB", 17, 1, 1))
                print(f"  [BOTH-FROZEN-START] CP {cp} (t={elapsed_before_min:.1f}m < {args.both_freeze_until_min:.1f}m): BOTH M(3) & M(8) FROZEN at start weights")
            elif args.m3_unlock_min > 0.0 and elapsed_before_min < args.m3_unlock_min:
                send_binary_reliable(c, 0x1E, struct.pack("<BBB", 17, 1, 0))
                print(f"  [M8-ONLY] CP {cp} (t={elapsed_before_min:.1f}m < {args.m3_unlock_min:.1f}m): M(3) FROZEN, training ONLY M(8)")
            elif args.alt_freeze:
                frz_m3 = 1 if (cp % 2 == 1) else 0
                frz_m8 = 0 if (cp % 2 == 1) else 1
                send_binary_reliable(c, 0x1E, struct.pack("<BBB", 17, frz_m3, frz_m8))
                print(f"  [ALT-FREEZE] CP {cp}: {'M(3) FROZEN, training M(8)' if frz_m3 else 'M(8) FROZEN, training M(3)'}")
            else:
                if args.m3_unlock_min > 0.0 and abs(elapsed_before_min - args.m3_unlock_min) < (args.checkpoint_sec / 120.0):
                    print(f"  [M3-UNLOCK] CP {cp} (t={elapsed_before_min:.1f}m): Unlocking M(3) — training BOTH M(3) + M(8)!")
                send_binary_reliable(c, 0x1E, struct.pack("<BBB", 17, 0, 0))

        t0 = time.time()
        last_telem = None
        while (time.time() - t0) < args.checkpoint_sec:
            cur_elapsed_sec = (cp - 1) * args.checkpoint_sec + (time.time() - t0)
            cur_bin = min(n_trend_bins - 1, int((cur_elapsed_sec / total_run_sec) * n_trend_bins))
            if cur_bin != last_trend_bin:
                last_trend_bin = cur_bin
                set_t120_trend(c, 1, cur_bin, 1)
            drain_udp(c)
            raw = c._send_binary(MAML_CMD_BATCH_STEP, pkt_trn)
            if raw and len(raw) >= c.TELEM_SIZE:
                total_steps += 1
                last_telem = c._parse_hw_telemetry(raw)
                # Poll 1/100 verified truth spot-check every 100 steps
                if total_steps % 100 == 0:
                    try:
                        sp = read_spot(c)
                        if sp["epoch"] != last_spot_epoch:
                            last_spot_epoch = sp["epoch"]
                            log_data["spot_checks_1in100"].append(sp)
                    except Exception:
                        pass
                # Poll T120 local 10-sample best-weights checkpoint every 10 steps
                if total_steps % 10 == 0:
                    try:
                        bk = read_best_ckpt(c)
                        if bk["best_valid"] and bk["best_seq"] != last_best_seq:
                            last_best_seq = bk["best_seq"]
                            log_data["best_checkpoints_10"].append(bk)
                            print(
                                f"  [BEST-10 #{bk['best_seq']:3d} @ step={bk['best_epoch']:5d}] "
                                f"sig={bk['sig_rms_10']:4.1f} RMSE={bk['rmse_10']:4.1f} "
                                f"SNR={bk['snr_10_db']:+5.2f}dB ENOB={bk['enob_10']:+.3f}b "
                                f"(anchor_l2={bk['anchor_l2_en']})"
                            )
                    except Exception:
                        pass

        # Save exact trained weights before evaluation
        if last_telem is not None:
            saved_m3 = [[int(v) for v in r] for r in last_telem.w_m3]
            saved_m8 = [[int(v) for v in r] for r in last_telem.w_m8]
        m3_max = max(abs(v) for r in saved_m3[:6] for v in r)
        m8_max = max(abs(v) for r in saved_m8 for v in r)
        w3_vec = np.array(saved_m3[:6], dtype=float).ravel()
        w8_vec = np.array(saved_m8, dtype=float).ravel()
        m3_clamped = int(np.sum(np.abs(w3_vec) >= args.w_clamp))
        m8_clamped = int(np.sum(np.abs(w8_vec) >= args.w_clamp))
        if prev_w3_vec is None:
            m3_cos, m8_cos = 1.0, 1.0
        else:
            m3_cos = float(np.dot(w3_vec, prev_w3_vec) / (np.linalg.norm(w3_vec) * np.linalg.norm(prev_w3_vec) + 1e-9))
            m8_cos = float(np.dot(w8_vec, prev_w8_vec) / (np.linalg.norm(w8_vec) * np.linalg.norm(prev_w8_vec) + 1e-9))
        prev_w3_vec, prev_w8_vec = w3_vec.copy(), w8_vec.copy()

        # 1) Evaluate COMP ON (FRZ, LR=0)
        set_t120_trend(c, 1, last_trend_bin, 0)  # Pause trend accumulation during eval
        frz = evaluate_fresh_vectors(c, W, alp, bet, args.delay_us, n_vecs=args.frz_vecs)

        # 2) Switch COMP OFF and evaluate just a few OFF samples
        send_binary_reliable(c, MAML_CMD_CENTER_WEIGHTS, payload_off)
        time.sleep(0.05)
        off = evaluate_fresh_vectors(c, W, alp, bet, args.delay_us, n_vecs=args.off_vecs)

        lift_db = round(frz["true_snr_db"] - off["true_snr_db"], 2)
        lift_b = round(frz["true_enob"] - off["true_enob"], 3)
        cp_num = cp_offset + cp
        cum_min = round(time_offset_min + cp * args.checkpoint_sec / 60.0, 1)
        print(
            f"[CP {cp_num:2d} | t={cum_min:5.1f}m | steps={total_steps:5d} | M3≤{m3_max:2d}({m3_clamped}) M8≤{m8_max:2d}({m8_clamped}) cos={m3_cos:.2f}/{m8_cos:.2f}] "
            f"ON: RMSE={frz['rmse']:4.1f} corr={frz['mean_corr']:.3f} SNR={frz['true_snr_db']:+5.2f}dB ENOB={frz['true_enob']:+.3f}b | "
            f"OFF: RMSE={off['rmse']:4.1f} corr={off['mean_corr']:.3f} SNR={off['true_snr_db']:+5.2f}dB ENOB={off['true_enob']:+.3f}b | "
            f"LIFT: {lift_db:+5.2f}dB ({lift_b:+.3f}b)"
        )
        log_data["checkpoints"].append({
            "cp": cp_num, "cum_min": cum_min, "total_steps": total_steps,
            "m3_max": m3_max, "m8_max": m8_max,
            "m3_clamped": m3_clamped, "m8_clamped": m8_clamped,
            "m3_cos": round(m3_cos, 4), "m8_cos": round(m8_cos, 4),
            "frz": frz, "off": off,
            "lift_snr_db": lift_db, "lift_enob": lift_b,
            "w_m3": saved_m3, "w_m8": saved_m8,
        })
        try:
            tr_bins = read_t120_trend(c, n_trend_bins)
            bin_min = (total_run_sec / n_trend_bins) / 60.0
            log_data["t120_trend_curve"] = [
                {"t_min": round((b["bin"] + 0.5) * bin_min, 3), **b}
                for b in tr_bins if b["cnt"] > 0 and b["enob"] is not None
            ]
        except Exception as e:
            print(f"  [!] T120 trend readout warning: {e}")
        set_t120_trend(c, 1, last_trend_bin, 1)  # Re-enable trend accumulation for next CP
        with open(args.out_json, "w") as f:
            json.dump(log_data, f, indent=2)

        # 10-minute record rollback: if no new ON ENOB record for rollback_patience_min, restore best record weights
        if args.rollback_patience_min > 0.0:
            if frz["true_enob"] > best_rec_enob:
                best_rec_enob = float(frz["true_enob"])
                best_rec_m3 = [row[:] for row in saved_m3]
                best_rec_m8 = [row[:] for row in saved_m8]
                best_rec_time_min = cum_min
                print(f"  [*] NEW ON RECORD: {best_rec_enob:+.3f}b at t={cum_min:.1f}m (saved record weights)")
            elif (cum_min - best_rec_time_min) >= args.rollback_patience_min:
                saved_m3 = [row[:] for row in best_rec_m3]
                saved_m8 = [row[:] for row in best_rec_m8]
                best_rec_time_min = cum_min
                print(f"  [↩] ROLLBACK ({args.rollback_patience_min:.0f}m without record): restored record weights ({best_rec_enob:+.3f}b)")

        # Clamp guard: allow a few clamped weights, stop if >max_clamped_frac stay clamped 2 CPs in a row
        if args.max_clamped_frac > 0.0:
            if (m3_clamped / len(w3_vec) > args.max_clamped_frac) or (m8_clamped / len(w8_vec) > args.max_clamped_frac):
                clamp_streak += 1
                print(f"[!] CLAMP GUARD warning ({clamp_streak}/2): M3={m3_clamped}/{len(w3_vec)}, M8={m8_clamped}/{len(w8_vec)} >= ±{args.w_clamp}")
                if clamp_streak >= 2:
                    print(f"[!] CLAMP GUARD TRIGGERED: stopping training early at CP {cp} ({cum_min:.1f}m)!")
                    break
            else:
                clamp_streak = 0

    # Final evaluation of T120's local 10-sample best checkpoint (if recorded)
    if last_best_seq > 0:
        config_best_ckpt(c, 1, args.anchor_l2)
        time.sleep(0.05)
        best_frz = evaluate_fresh_vectors(c, W, alp, bet, args.delay_us, n_vecs=args.frz_vecs)
        log_data["best_10_frz_eval"] = best_frz
        with open(args.out_json, "w") as f:
            json.dump(log_data, f, indent=2)
        print(
            f"\n[*] BEST-10 RESTORED FRZ EVAL: sig={best_frz['sig_rms']} RMSE={best_frz['rmse']} "
            f"corr={best_frz['mean_corr']} SNR={best_frz['true_snr_db']:+.2f}dB ENOB={best_frz['true_enob']:+.3f}b"
        )

    # Leave board clean & heaters OFF
    c.set_heaters(False, [0, 0, 0, 0])
    print(f"\n[*] Done! Saved {len(log_data['checkpoints'])} checkpoints and {len(log_data['spot_checks_1in100'])} 1/100 truth spot-checks to {args.out_json}")


if __name__ == "__main__":
    main()
