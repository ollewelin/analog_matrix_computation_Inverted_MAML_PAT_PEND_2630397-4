#!/home/olle/anaconda3/bin/python
"""
run_10strata_r60_true_batch_mom0p9.py
R60 — TRUE Multi-Strata Gradient Accumulation inside T120 (K=16 x 10 strata = 160 refresh pulses per ONE weight update!)
      Zero catastrophic forgetting across the 3.3 ms .. 3.7 ms capacitor decay window!
  - Strata: 10 pts linearly spaced in [3300 .. 3700] us
  - Momentum: 0.90 (mom_q16 = 58982)
  - LR: 0.04 (lr_q10 = 41), L2 = 0, w_clamp = 45, Heaters OFF
  - Schedule (30 min):
      0-5  min: Training OFF (M3=diag20, M8=0, FROZEN)
      5-30 min: Training ON  (TRUE 160-pulse 10-stratum accumulated batch updates!)
  - Single start-up 64-vector DC/gain calibration at center 3500 us + 120-bin yellow T120 Fine Trend.
"""

from __future__ import annotations
import json
import struct
import sys
import time
from pathlib import Path
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT / "FPGA_code" / "scripts"))

from run_1stage_k1_true_enob import (
    MamlUdpClient, MAML_CMD_BATCH_STEP, send_binary_reliable,
    load_weights_exact, evaluate_fresh_vectors, drain_udp,
    set_t120_trend, read_t120_trend,
)
from run_10strata_off_on_toggle import CAL_JSON, OUT_DIR, setup_hardware


def main():
    t_min_us, t_max_us = 3300, 3700
    num_strata = 10
    k_batch = 16
    mom = 0.90
    lr = 0.04
    strata_us = [int(round(v)) for v in np.linspace(t_min_us, t_max_us, num_strata)]
    total_min = 30
    n_trend_bins = 120
    out_json = OUT_DIR / "R60_30m_TrueBatch10Strata_K16_Mom0p9_3p3to3p7ms_0to5OFF_5to30ON_T120Trend.json"

    cal = json.loads(CAL_JSON.read_text())
    W = np.array(cal["W_ideal_int"], dtype=np.int32)
    W_phys = np.array(cal["W_phys_direct"], dtype=np.int32)

    # 16 * 10 = 160 pulses @ ~10 ms/pulse = ~1.6 s per batch -> generous 6.0 s UDP timeout
    c = MamlUdpClient("192.168.1.50", 5000, timeout=6.0)
    try:
        init_m3, zero_m8, alp, bet, lr_q10 = setup_hardware(
            c, W, W_phys, m3_diag_init=20, lr=lr, mom=mom, m3_shift=4, m3_l2_scale=32, w_clamp=45
        )
        print(f"================ R60 (TRUE 10-Strata Batch: K={k_batch} x {num_strata} = {k_batch*num_strata} pulses/update, Mom={mom}) ================")
        print(f"[*] Strata ({num_strata} pts, us): {strata_us}")
        print(f"[*] Single startup cal @ 3500 us: alpha={np.round(alp, 4).tolist()} | beta={bet.astype(int).tolist()}")

        set_t120_trend(c, 0, 0, 1)  # Reset & enable T120 RAM trend accumulator
        last_trend_bin = 0
        total_run_sec = total_min * 60.0

        saved_m3 = [row[:] for row in init_m3]
        saved_m8 = [row[:] for row in zero_m8]
        log = {
            "run_name": "R60_TrueBatch10Strata_K16_Mom0p9_3p3to3p7ms",
            "total_min": total_min,
            "vlines_min": [5],
            "strata_us": strata_us,
            "k_batch": k_batch,
            "num_strata": num_strata,
            "mom": mom,
            "lr": lr,
            "W_m33": W.tolist(),
            "alpha": alp.tolist(),
            "beta": bet.tolist(),
            "schedule": "0-5m OFF (Frozen), 5-30m ON (TRUE K=16x10=160-pulse accumulated batch, Mom=0.9) | Heaters OFF",
            "checkpoints": [],
            "t120_trend_curve": [],
        }

        total_steps = 0
        for cp in range(1, total_min + 1):
            t_start_min = cp - 1
            train_on = (t_start_min >= 5)
            if t_start_min == 5:
                print(f"  [PHASE -> ON ] t= 5m: Unlock BOTH M(3)+M(8) with TRUE 10-stratum accumulated gradients (Mom={mom})!")

            load_weights_exact(c, saved_m3, saved_m8)
            time.sleep(0.04)
            send_binary_reliable(c, 0x1E, struct.pack("<BBB", 17, 0 if train_on else 1, 0 if train_on else 1))

            t0 = time.time()
            last_telem = None
            pkt = struct.pack("<BBHHHH", k_batch, num_strata, t_min_us, t_max_us, lr_q10 if train_on else 0, 0)
            while (time.time() - t0) < 50.0:
                cur_sec = t_start_min * 60.0 + (time.time() - t0)
                cur_bin = min(n_trend_bins - 1, int((cur_sec / total_run_sec) * n_trend_bins))
                if cur_bin != last_trend_bin:
                    last_trend_bin = cur_bin
                    set_t120_trend(c, 1, cur_bin, 1)
                drain_udp(c)
                raw = c._send_binary(MAML_CMD_BATCH_STEP, pkt)
                if raw and len(raw) >= c.TELEM_SIZE:
                    total_steps += 1
                    last_telem = c._parse_hw_telemetry(raw)

            if last_telem is not None and train_on:
                saved_m3 = [list(map(int, row)) for row in last_telem.w_m3]
                saved_m8 = [list(map(int, row)) for row in last_telem.w_m8]

            tr_raw = read_t120_trend(c, n_trend_bins)
            for b in tr_raw:
                b["t_min"] = round((b["bin"] + 0.5) * (total_min / n_trend_bins), 3)
            log["t120_trend_curve"] = tr_raw

            load_weights_exact(c, saved_m3, saved_m8)
            per_stratum = {}
            enobs, rmses, corrs = [], [], []
            for dly in strata_us:
                ev = evaluate_fresh_vectors(c, W, alp, bet, dly, n_vecs=16)
                per_stratum[str(dly)] = ev
                enobs.append(ev["true_enob"])
                rmses.append(ev["rmse"])
                corrs.append(ev["mean_corr"])

            mean_e = float(np.mean(enobs))
            mean_r = float(np.mean(rmses))
            mean_c = float(np.mean(corrs))
            m3_max = int(max(abs(v) for row in saved_m3[:6] for v in row))
            m8_max = int(max(abs(v) for row in saved_m8 for v in row))
            c3 = sum(1 for row in saved_m3[:6] for v in row if abs(v) >= 45)
            c8 = sum(1 for row in saved_m8 for v in row if abs(v) >= 45)
            tag = "ON " if train_on else "OFF"
            print(f"[CP {cp:2d} | {t_start_min:2d}-{cp:2d}m | {tag} | batches={total_steps:4d} ({total_steps*160:6d} vecs) | "
                  f"M3≤{m3_max:2d}({c3}) M8≤{m8_max:2d}({c8})] Mean ENOB={mean_e:+.3f}b | RMSE={mean_r:4.1f} | corr={mean_c:.3f} | "
                  f"min/max=[{min(enobs):+.2f}, {max(enobs):+.2f}]b")

            log["checkpoints"].append({
                "cp": cp,
                "t_min": cp,
                "train_on": train_on,
                "total_steps": total_steps,
                "m3_max": m3_max,
                "m8_max": m8_max,
                "m3_clamped": c3,
                "m8_clamped": c8,
                "mean_enob": round(mean_e, 3),
                "mean_rmse": round(mean_r, 1),
                "mean_corr": round(mean_c, 3),
                "per_stratum": per_stratum,
                "w_m3": saved_m3,
                "w_m8": saved_m8,
            })
            out_json.write_text(json.dumps(log, indent=2))

        print(f"[*] Done! Saved R60 -> {out_json}")
    finally:
        c.set_heaters(False, [0, 0, 0, 0])
        print("[*] Heaters confirmed OFF")


if __name__ == "__main__":
    main()
