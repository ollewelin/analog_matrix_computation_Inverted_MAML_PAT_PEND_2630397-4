#!/home/olle/anaconda3/bin/python
"""
run_10strata_r61_3h_wclamp60.py
R63 — 3-Hour (180 min) TRUE Multi-Strata Gradient Accumulation with w_clamp = +/-60 LSB:
  - Strata: 10 pts linearly spaced in [3300 .. 3700] us
  - Batch: K = 16 x 10 strata = 160 refresh pulses per ONE weight update inside T120
  - Hyperparams: Mom = 0.50, LR = 0.03, L2 = 0, w_clamp = 60, Heaters OFF
  - Schedule (180 min, 90 checkpoints x 2 min):
      0-10   min (CP 1..5):  Training OFF (M3=diag20, M8=0, FROZEN)
      10-180 min (CP 6..90): Training ON  (M3+M8 active across all 10 strata!)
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
    mom = 0.50
    lr = 0.03
    w_clamp = 60
    strata_us = [int(round(v)) for v in np.linspace(t_min_us, t_max_us, num_strata)]
    n_cps = 90
    cp_sec = 120.0
    total_min = int(round(n_cps * cp_sec / 60.0))  # 180 min
    n_trend_bins = 120
    out_json = OUT_DIR / "R63_180m_TrueBatch10Strata_K16_LR0p03_Mom0p5_Wclamp60_3p3to3p7ms_6of6ADC45_T120Trend.json"

    cal = json.loads(CAL_JSON.read_text())
    W = np.array(cal["W_ideal_int"], dtype=np.int32)
    W_phys = np.array(cal["W_phys_direct"], dtype=np.int32)

    c = MamlUdpClient("192.168.1.50", 5000, timeout=6.0)
    try:
        init_m3, zero_m8, alp, bet, lr_q10 = setup_hardware(
            c, W, W_phys, m3_diag_init=20, lr=lr, mom=mom, m3_shift=4, m3_l2_scale=32, w_clamp=w_clamp
        )
        print(f"================ R63 (3H / 180m, w_clamp=±{w_clamp}, K={k_batch}x{num_strata}=160 pulses/update, Mom={mom}) ================")
        print(f"[*] Strata ({num_strata} pts, us): {strata_us}")
        print(f"[*] Single startup cal @ 3500 us: alpha={np.round(alp, 4).tolist()} | beta={bet.astype(int).tolist()}")

        set_t120_trend(c, 0, 0, 1)
        last_trend_bin = 0
        total_run_sec = total_min * 60.0

        saved_m3 = [row[:] for row in init_m3]
        saved_m8 = [row[:] for row in zero_m8]
        log = {
            "run_name": f"R63_180m_TrueBatch10Strata_Wclamp{w_clamp}_Mom0p9",
            "total_min": total_min,
            "vlines_min": [10],
            "strata_us": strata_us,
            "k_batch": k_batch,
            "num_strata": num_strata,
            "mom": mom,
            "lr": lr,
            "w_clamp": w_clamp,
            "W_m33": W.tolist(),
            "alpha": alp.tolist(),
            "beta": bet.tolist(),
            "schedule": f"0-10m OFF (Frozen), 10-180m ON (TRUE K=16x10=160-pulse batch, Mom={mom}, w_clamp=±{w_clamp}) | Heaters OFF",
            "checkpoints": [],
            "t120_trend_curve": [],
        }

        total_steps = 0
        for cp in range(1, n_cps + 1):
            t_start_min = (cp - 1) * (cp_sec / 60.0)
            t_end_min = cp * (cp_sec / 60.0)
            train_on = (t_start_min >= 10.0)
            if abs(t_start_min - 10.0) < 0.05:
                print(f"  [PHASE -> ON ] t=10m: Unlock BOTH M(3)+M(8) for 170 min (w_clamp=±{w_clamp})!")

            load_weights_exact(c, saved_m3, saved_m8)
            time.sleep(0.04)
            send_binary_reliable(c, 0x1E, struct.pack("<BBB", 17, 0 if train_on else 1, 0 if train_on else 1))

            t0 = time.time()
            last_telem = None
            pkt = struct.pack("<BBHHHH", k_batch, num_strata, t_min_us, t_max_us, lr_q10 if train_on else 0, 0)
            while (time.time() - t0) < (cp_sec - 10.0):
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
            c3 = sum(1 for row in saved_m3[:6] for v in row if abs(v) >= w_clamp)
            c8 = sum(1 for row in saved_m8 for v in row if abs(v) >= w_clamp)
            tag = "ON " if train_on else "OFF"
            print(f"[CP {cp:2d}/{n_cps} | {t_end_min:5.1f}m | {tag} | batches={total_steps:4d} ({total_steps*160:7d} vecs) | "
                  f"M3≤{m3_max:2d}({c3}) M8≤{m8_max:2d}({c8})] Mean ENOB={mean_e:+.3f}b | RMSE={mean_r:4.1f} | corr={mean_c:.3f} | "
                  f"min/max=[{min(enobs):+.2f}, {max(enobs):+.2f}]b")

            log["checkpoints"].append({
                "cp": cp,
                "t_min": round(t_end_min, 1),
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

        print(f"[*] Done! Saved R63 -> {out_json}")
    finally:
        c.set_heaters(False, [0, 0, 0, 0])
        print("[*] Heaters confirmed OFF")


if __name__ == "__main__":
    main()
