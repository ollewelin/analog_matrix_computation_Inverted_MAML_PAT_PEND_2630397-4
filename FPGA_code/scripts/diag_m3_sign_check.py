#!/usr/bin/env python3
"""
Fast (~60s) Finite-Difference Sign Check for Layer-1 M(3) on Card 1.

Tests R34's exact starting point (4x6 R4+R5 pedestal, jumper_mode=3, TRIM_REF=136,
DAC_2=-35+-40, t=3.5ms, ONE start-up 64-vector calibration, M3_diag=+20, rand_init=+-5):
  1. Measures TRUE finite-difference loss L(w0), L(w0 + 5), L(w0 - 5), L(w0)
     for M3[5,4], M3[4,4], and M3[6,4] (plus Col 0 check M3[5,0]).
     Computes true slope dL/dw = (L(w+5) - L(w-5)) / 10 (both global MSE and Col j MSE).
  2. Logs ADC(45) (SIG_OUT_Y), sigma2_slope[0..5], and ADC(49) error on Col 0..5.
  3. Freezes M(8) and runs FHP-only M(3) training steps (LR=0.025, Mom=0, L2=0,
     m3_shift=4) to read the actual FHP weight step dw = w_after - w_before.
  4. Compares sgn(dw) vs -sgn(dL/dw):
       - sgn(dw) == -sgn(dL/dw)  => GRADIENT DESCENT (CORRECT SIGN)
       - sgn(dw) == +sgn(dL/dw)  => GRADIENT ASCENT  (WRONG SIGN!)
"""
import json
import math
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
    MAML_CMD_BATCH_STEP,
    MAML_CMD_CONFIG_GAIN_EXP,
    COLOR_WHITE,
)
from FPGA_code.scripts.run_card1_extended_thermal_sweep import (
    drain_udp,
    send_binary_reliable,
    build_custom_weights_payload,
)
from FPGA_code.scripts.run_1stage_k1_true_enob import (
    load_weights_exact,
    read_spot,
    config_best_ckpt,
)


def measure_loss_and_signals(c: MamlUdpClient, W: np.ndarray, alp: np.ndarray, bet: np.ndarray,
                             dly_us: int, n_vecs: int = 80) -> dict:
    pkt = struct.pack("<BBHHHH", 1, 1, dly_us, dly_us, 0, 0)
    ys, tgts, a45s, slopes = [], [], [], []
    for _ in range(n_vecs):
        drain_udp(c)
        raw = c._send_binary(MAML_CMD_BATCH_STEP, pkt)
        if raw and len(raw) >= c.TELEM_SIZE:
            t = c._parse_hw_telemetry(raw)
            xv = np.array(t.x_ref, dtype=float)
            tgts.append((xv @ W.astype(float)) * alp + bet)
            ys.append(np.array(t.adc49_sig, dtype=float))
            a45s.append(np.array(t.adc45_sig, dtype=float))
            slopes.append(np.array(t.sigma2_slope, dtype=float))
    Y = np.array(ys)
    T = np.array(tgts)
    A45 = np.array(a45s)
    SL = np.array(slopes)
    E = Y - T
    col_mse = np.mean(E ** 2, axis=0)
    col_bias = np.mean(E, axis=0)
    return {
        "n": len(Y),
        "global_mse": float(np.mean(E ** 2)),
        "global_rmse": float(np.sqrt(np.mean(E ** 2))),
        "col_mse": col_mse,
        "col_rmse": np.sqrt(col_mse),
        "col_bias": col_bias,
        "a45_mean": np.mean(A45, axis=0),
        "a45_std": np.std(A45, axis=0),
        "slope_mean": np.mean(SL, axis=0),
        "slope_std": np.std(SL, axis=0),
        "w_m3": t.w_m3,
        "w_m8": t.w_m8,
    }


def clone_m3(m3):
    return [list(r) for r in m3]


def main():
    dly_us = 3500
    cal_path = Path("FPGA_code/config/card1_4x6_4quad_r4r5_pedestal_3p5ms.json")
    cal = json.loads(cal_path.read_text())
    W_phys = np.array(cal["W_phys_direct"], dtype=int)

    c = MamlUdpClient(timeout=2.5)
    try:
        c.set_heaters(False, [0, 0, 0, 0])
        c.set_config(
            mode=0, jumper_mode=3, led_switches=3, max_meas_win_pct=100, hadamard_khz=500,
            inner_loop_n=100, seed_pct=28, seed_mode=1, w_hid_mag=0, trim_hid_mag=0,
            hadamard_delay_us=dly_us, lr_inner_q16=0,
        )
        send_binary_reliable(c, 0x1E, struct.pack("<BB", 15, 136))  # TRIM_REF = 136
        time.sleep(0.05)
        r5_en = int(cal.get("row5_pedestal_en", 2))
        r5_dac2 = int(cal.get("row5_pedestal_dac2", -120))
        send_binary_reliable(c, 0x1E, struct.pack("<BbBBb", 16, -35, 40, r5_en, r5_dac2))
        c._send_binary(0x13, struct.pack("<BB", 1, 1))
        c.set_data_color(COLOR_WHITE, 0.0)
        c._send_binary(MAML_CMD_CONFIG_GAIN_EXP, struct.pack("<BBHB", 1, 1, 256, 65))

        W_hid_cal = np.array(cal.get("W_hid_cal", [[0]*6 for _ in range(6)]), dtype=int)
        c.set_w33_matrix(W_phys.tolist())
        flat_hid = [int(W_hid_cal[r, j]) for r in range(6) for j in range(6)]
        send_binary_reliable(c, 0x1E, struct.pack("<B36b", 2, *flat_hid))
        time.sleep(0.15)

        # ONE start-up 64-vector calibration
        print("[*] Running single start-up 64-vector calibration at t=3.50 ms...")
        c._send_binary(0x1E, struct.pack("<BBHBH", 10, 64, dly_us, 0, 1024))
        time.sleep(0.15)
        # Set momentum=0, m3_shift=4, m3_l2_scale=32, r6 masks, anchor_l2=0
        c._send_binary(0x1E, struct.pack("<BH", 7, 0))
        c._send_binary(0x1E, struct.pack("<BBH", 9, 4, 32))
        c._send_binary(0x1E, struct.pack("<BBBB", 14, 0x15, 0x00, 0x3F))
        config_best_ckpt(c, 0, 0)

        # Read alpha/beta via 1 zero-LR step
        send_binary_reliable(c, MAML_CMD_BATCH_STEP, struct.pack("<BBHHHH", 1, 1, dly_us, dly_us, 0, 0))
        spot = read_spot(c)
        alp = np.array(spot["alpha"], dtype=float)
        bet = np.array(spot["beta"], dtype=float)
        print(f"[*] alpha = {[round(float(v),4) for v in alp]}")
        print(f"[*] beta  = {[int(v) for v in bet]}")

        # Initialize M(3) and M(8) exactly like R34
        rng = np.random.default_rng(42)
        m3_init = [[0] * 6 for _ in range(8)]
        m8_init = [[0] * 6 for _ in range(7)]
        for r in range(6):
            for j in range(6):
                m3_init[r][j] = (20 if r == j else 0) + int(rng.integers(-5, 6))
                m8_init[r][j] = int(rng.integers(-5, 6))
        # Exact clock pedestal rows from R34
        m3_init[6] = [-40, -24, -8, 8, 24, 40]
        m3_init[7] = [40, 24, 8, -8, -24, -40]
        for j in range(6):
            m8_init[6][j] = int(rng.integers(-5, 6))

        load_weights_exact(c, m3_init, m8_init)
        send_binary_reliable(c, 0x1E, struct.pack("<BBB", 17, 0, 0))  # Both unfrozen

        # Step 0: run 1 batch of M(8) only (freeze M(3)) to match R34 start
        send_binary_reliable(c, 0x1E, struct.pack("<BBB", 17, 1, 0))  # freeze M3, train M8
        lr_q10 = int(round(0.025 * 1024))
        train_pkt = struct.pack("<BBHHHH", 16, 20, dly_us, dly_us, lr_q10, 0)
        print("[*] Running 1 batch (K=16, fhp_avg=20) with M(3) frozen, M(8) active...")
        c.sock.settimeout(12.0)
        drain_udp(c)
        raw = c._send_binary(MAML_CMD_BATCH_STEP, train_pkt)
        t_after_m8 = c._parse_hw_telemetry(raw)
        c.sock.settimeout(2.5)

        w_m3_base = clone_m3(t_after_m8.w_m3)
        w_m8_base = [list(r) for r in t_after_m8.w_m8]
        print("[*] Base M3 row 4:", w_m3_base[4])
        print("[*] Base M3 row 5:", w_m3_base[5])
        print("[*] Base M3 row 6:", w_m3_base[6])
        print("[*] Base M8 row 0..6 max abs:", max(abs(v) for r in w_m8_base for v in r))

        # 2. Measure baseline signals (ADC45, sigma2_slope, ADC49 error)
        print("\n=== STEP 2: Baseline Signals & Eq. 6 Telemetry (80 eval vecs) ===")
        m0 = measure_loss_and_signals(c, W_phys, alp, bet, dly_us, n_vecs=80)
        print(f"Global RMSE = {m0['global_rmse']:.2f} LSB (MSE={m0['global_mse']:.1f})")
        print(f"Col RMSE    = {[round(float(v), 2) for v in m0['col_rmse']]}")
        print(f"Col Bias    = {[round(float(v), 1) for v in m0['col_bias']]}  (Y - T)")
        print(f"ADC45 mean  = {[round(float(v), 1) for v in m0['a45_mean']]}")
        print(f"ADC45 std   = {[round(float(v), 1) for v in m0['a45_std']]}")
        best_k_raw = int(np.argmax(np.abs(m0["a45_mean"])))
        print(f"sigma2_slope mean (Q1.14, 2048=0.125) = {[round(float(v), 0) for v in m0['slope_mean']]}")
        print(f"sigma2_slope std                      = {[round(float(v), 0) for v in m0['slope_std']]}")
        print(f"Strongest |ADC45| col (un-zeroed proxy): Col {best_k_raw} = {m0['a45_mean'][best_k_raw]:.1f} LSB")

        # 1. Finite-Difference Sign Check on M3[5,4], M3[4,4], M3[6,4], M3[5,0]
        print("\n=== STEP 1: Finite-Difference True Loss Slope (w0, w0+5, w0-5, w0) ===")
        targets = [(5, 4), (4, 4), (6, 4), (5, 0), (4, 0)]
        fd_results = {}
        delta = 5
        for (r, j) in targets:
            w0 = w_m3_base[r][j]
            m_a = measure_loss_and_signals(c, W_phys, alp, bet, dly_us, n_vecs=80)

            m3_p = clone_m3(w_m3_base)
            m3_p[r][j] = max(-120, min(120, w0 + delta))
            load_weights_exact(c, m3_p, w_m8_base)
            m_p = measure_loss_and_signals(c, W_phys, alp, bet, dly_us, n_vecs=80)

            m3_m = clone_m3(w_m3_base)
            m3_m[r][j] = max(-120, min(120, w0 - delta))
            load_weights_exact(c, m3_m, w_m8_base)
            m_m = measure_loss_and_signals(c, W_phys, alp, bet, dly_us, n_vecs=80)

            load_weights_exact(c, w_m3_base, w_m8_base)
            m_b = measure_loss_and_signals(c, W_phys, alp, bet, dly_us, n_vecs=80)

            d_glob = m_p["global_mse"] - m_m["global_mse"]
            d_col = m_p["col_mse"][j] - m_m["col_mse"][j]
            d_bias = m_p["col_bias"][j] - m_m["col_bias"][j]
            fd_results[(r, j)] = {
                "w0": w0,
                "mse_w0_pre": m_a["global_mse"],
                "mse_p": m_p["global_mse"],
                "mse_m": m_m["global_mse"],
                "mse_w0_post": m_b["global_mse"],
                "col_mse_p": float(m_p["col_mse"][j]),
                "col_mse_m": float(m_m["col_mse"][j]),
                "d_glob": d_glob,
                "d_col": d_col,
                "d_bias": d_bias,
                "slope_col": d_col / (2 * delta),
                "a45_p": float(m_p["a45_mean"][j]),
                "a45_m": float(m_m["a45_mean"][j]),
                "d_a45": float(m_p["a45_mean"][j] - m_m["a45_mean"][j]),
            }
            print(
                f"M3[{r},{j}] w0={w0:+3d} | "
                f"Col{j} MSE: w-5={m_m['col_mse'][j]:6.1f} w0={0.5*(m_a['col_mse'][j]+m_b['col_mse'][j]):6.1f} w+5={m_p['col_mse'][j]:6.1f} | "
                f"dL_col={d_col:+7.1f} (dL/dw={d_col/(2*delta):+6.2f}) | "
                f"dBias={d_bias:+5.1f} | dADC45={fd_results[(r,j)]['d_a45']:+5.1f} LSB"
            )

        # 3. Run FHP-only M(3) training (freeze M8) to measure actual FHP step dw
        print("\n=== STEP 3: Actual FHP M(3) Update Direction (M8 frozen, m3_shift=4, LR=0.025, Mom=0, L2=0) ===")
        load_weights_exact(c, w_m3_base, w_m8_base)
        send_binary_reliable(c, 0x1E, struct.pack("<BBB", 17, 0, 1))  # train M3, freeze M8
        send_binary_reliable(c, 0x1E, struct.pack("<BBH", 9, 4, 32))  # m3_shift=4

        c.sock.settimeout(12.0)
        n_batches = 6
        w_cur_m3 = clone_m3(w_m3_base)
        print(f"[*] Running {n_batches} FHP batches (K=16, fhp_avg=20) on M(3) ONLY...")
        for bi in range(1, n_batches + 1):
            drain_udp(c)
            raw = c._send_binary(MAML_CMD_BATCH_STEP, train_pkt)
            if raw and len(raw) >= c.TELEM_SIZE:
                tb = c._parse_hw_telemetry(raw)
                w_cur_m3 = clone_m3(tb.w_m3)
                diffs = [(r, j, w_cur_m3[r][j] - w_m3_base[r][j])
                         for r in range(8) for j in range(6) if w_cur_m3[r][j] != w_m3_base[r][j]]
                print(f"  Batch {bi}: changed={len(diffs)} | M3[4,4]={w_cur_m3[4][4]:+3d} M3[5,4]={w_cur_m3[5][4]:+3d} M3[6,4]={w_cur_m3[6][4]:+3d} | M3[4,0]={w_cur_m3[4][0]:+3d} M3[5,0]={w_cur_m3[5][0]:+3d} M3[6,0]={w_cur_m3[6][0]:+3d}")
        c.sock.settimeout(2.5)

        m_after = measure_loss_and_signals(c, W_phys, alp, bet, dly_us, n_vecs=80)
        print(f"\n[*] Global RMSE: BEFORE={m0['global_rmse']:.2f} LSB -> AFTER={m_after['global_rmse']:.2f} LSB (delta={m_after['global_rmse']-m0['global_rmse']:+.2f} LSB)")
        print(f"[*] Col RMSE BEFORE: {[round(float(v), 2) for v in m0['col_rmse']]}")
        print(f"[*] Col RMSE AFTER : {[round(float(v), 2) for v in m_after['col_rmse']]}")

        print("\n=== VERDICT: FHP dw vs TRUE Finite-Difference Slope dL/dw ===")
        for (r, j) in targets:
            res = fd_results[(r, j)]
            dw = w_cur_m3[r][j] - w_m3_base[r][j]
            dL = res["d_col"]
            if dw == 0:
                verdict = "NO MOVE (dw=0)"
            elif (dw > 0 and dL < 0) or (dw < 0 and dL > 0):
                verdict = "DESCENT (OK - moves toward lower loss)"
            else:
                verdict = "ASCENT  (WRONG SIGN! moves toward HIGHER loss)"
            print(f"  M3[{r},{j}]: dL_col={dL:+7.1f} (true_slope={res['slope_col']:+6.2f}) | FHP dw={dw:+3d} | => {verdict}")

    finally:
        # Leave card in safe COMP OFF / LR=0 state
        try:
            send_binary_reliable(c, 0x1E, struct.pack("<BBB", 17, 0, 0))
            send_binary_reliable(c, MAML_CMD_BATCH_STEP, struct.pack("<BBHHHH", 1, 1, dly_us, dly_us, 0, 0))
        except Exception:
            pass
        c.close()


if __name__ == "__main__":
    main()
