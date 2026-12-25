#!/home/olle/anaconda3/bin/python
"""
run_10strata_off_on_toggle.py
Runs two 20-minute 10-strata temporal decay sweeps on Card 1 (2x6 mode, Heaters OFF during runs):
  - Pre-warm (before Run 1 ONLY): 30 s @ 100% heaters -> 120 s cool-down (Heaters OFF).
  - Run 1 (R56, 20 min): 10 narrow strata around 3.5 ms:
      [3000, 3125, 3250, 3375, 3500, 3625, 3750, 3875, 4000, 4125] us
  - Run 2 (R57, 20 min, NO pre-warm): 10 evenly-spaced strata from 2.5 ms to 4.5 ms:
      [2500, 2722, 2944, 3167, 3389, 3611, 3833, 4056, 4278, 4500] us

Schedule inside each 20-minute run (toggling every 5 minutes):
  - 0-5  min: Training OFF (M3=diag20, M8=0, FROZEN)
  - 5-10 min: Training ON  (M3+M8 active across all 10 strata round-robin)
  - 10-15 min: Training OFF (reset M3=diag20, M8=0, FROZEN)
  - 15-20 min: Training ON  (M3+M8 active across all 10 strata round-robin)

Single start-up calibration per run at center 3500 us (NO per-stratum or runtime recalibration).
"""

from __future__ import annotations
import json
import math
import os
import struct
import sys
import time
from pathlib import Path
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT / "FPGA_code" / "scripts"))

from run_1stage_k1_true_enob import (
    MamlUdpClient, COLOR_WHITE, MAML_CMD_CONFIG_GAIN_EXP, MAML_CMD_CENTER_WEIGHTS,
    MAML_CMD_BATCH_STEP, send_binary_reliable, build_custom_weights_payload,
    read_spot, load_weights_exact, evaluate_fresh_vectors, drain_udp,
)

CAL_JSON = REPO_ROOT / "FPGA_code/config/card1_2x6_4quad_r4r5_pedestal_3p5ms.json"
W3_STAIR_JSON = REPO_ROOT / "FPGA_code/config/w3_staircase_pattern.json"
OUT_DIR = REPO_ROOT / "FPGA_code/logs/allday_1stage_k1"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def setup_hardware(c: MamlUdpClient, W: np.ndarray, W_phys: np.ndarray,
                   m3_diag_init: int = 20, lr: float = 0.04, mom: float = 0.6,
                   m3_shift: int = 4, m3_l2_scale: int = 32, w_clamp: int = 45):
    lr_q10 = max(1, int(round(lr * 1024.0)))
    mom_q16 = max(0, min(64500, int(round(mom * 65536.0))))
    W_hid_cal = np.clip(W_phys - W, -120, 120).astype(np.int32)

    c.set_heaters(False, [0, 0, 0, 0])
    c.set_config(
        mode=0, jumper_mode=3, led_switches=3, max_meas_win_pct=100, hadamard_khz=500,
        inner_loop_n=100, seed_pct=28, seed_mode=1, w_hid_mag=0, trim_hid_mag=0,
        hadamard_delay_us=3500, lr_inner_q16=lr_q10,
    )
    send_binary_reliable(c, 0x1E, struct.pack("<BB", 15, 136))
    time.sleep(0.05)
    send_binary_reliable(c, 0x1E, struct.pack("<BbBBb", 16, -35, 40, 3, -120))
    c._send_binary(0x13, struct.pack("<BB", 1, 1))
    c.set_data_color(COLOR_WHITE, 0.0)
    c._send_binary(MAML_CMD_CONFIG_GAIN_EXP, struct.pack("<BBHB", 1, 1, 256, w_clamp))

    cfg = json.loads(W3_STAIR_JSON.read_text())
    init_m3 = [row[:] for row in cfg["w_m3_lsb"]]
    for i in range(6):
        for j in range(6):
            init_m3[i][j] = m3_diag_init if i == j else 0
    zero_m8 = [[0] * 6 for _ in range(7)]
    send_binary_reliable(c, MAML_CMD_CENTER_WEIGHTS, build_custom_weights_payload(init_m3, zero_m8, 1))

    c.set_w33_matrix(W.tolist())
    flat_hid = [int(W_hid_cal[r, j]) for r in range(6) for j in range(6)]
    send_binary_reliable(c, 0x1E, struct.pack("<B36b", 2, *flat_hid))
    time.sleep(0.15)

    # Single start-up 64-vector calibration at center 3500 us
    c._send_binary(0x1E, struct.pack("<BBHBH", 10, 64, 3500, 0, 1024))
    time.sleep(0.15)
    c._send_binary(0x1E, struct.pack("<BH", 7, mom_q16))
    c._send_binary(0x1E, struct.pack("<BBH", 9, m3_shift, m3_l2_scale))
    c._send_binary(0x1E, struct.pack("<BBB", 11, 0x00, 0x3F))  # lock R6 on M3

    sp0 = read_spot(c)
    alp = np.array(sp0["alpha"], dtype=float)
    bet = np.array(sp0["beta"], dtype=float)
    return init_m3, zero_m8, alp, bet, lr_q10


def run_single_sweep(c: MamlUdpClient, run_name: str, strata_us: list[int],
                     out_json: Path, total_min: int = 20, eval_vecs_per_stratum: int = 16):
    cal = json.loads(CAL_JSON.read_text())
    W = np.array(cal["W_ideal_int"], dtype=np.int32)
    W_phys = np.array(cal["W_phys_direct"], dtype=np.int32)

    init_m3, zero_m8, alp, bet, lr_q10 = setup_hardware(c, W, W_phys)
    print(f"\n================ {run_name} ================")
    print(f"[*] Strata ({len(strata_us)} pts, us): {strata_us}")
    print(f"[*] Single startup cal @ 3500 us: alpha={np.round(alp, 4).tolist()} | beta={bet.astype(int).tolist()}")

    saved_m3 = [row[:] for row in init_m3]
    saved_m8 = [row[:] for row in zero_m8]
    log = {
        "run_name": run_name,
        "strata_us": strata_us,
        "W_m33": W.tolist(),
        "alpha": alp.tolist(),
        "beta": bet.tolist(),
        "schedule": "0-5m OFF, 5-10m ON, 10-15m OFF (reset), 15-20m ON | Heaters OFF",
        "checkpoints": [],
    }

    total_steps = 0
    for cp in range(1, total_min + 1):
        t_start_min = cp - 1
        # Toggle every 5 min: 0-5 OFF, 5-10 ON, 10-15 OFF, 15-20 ON
        train_on = ((t_start_min // 5) % 2 == 1)
        if not train_on and (t_start_min in (0, 10)):
            saved_m3 = [row[:] for row in init_m3]
            saved_m8 = [row[:] for row in zero_m8]
            print(f"  [PHASE -> OFF] t={t_start_min:2d}m: Reset M3=diag20, M8=0 (FROZEN)")
        elif train_on and (t_start_min in (5, 15)):
            print(f"  [PHASE -> ON ] t={t_start_min:2d}m: Unlock BOTH M(3)+M(8) across {len(strata_us)} strata!")

        load_weights_exact(c, saved_m3, saved_m8)
        time.sleep(0.04)
        send_binary_reliable(c, 0x1E, struct.pack("<BBB", 17, 0 if train_on else 1, 0 if train_on else 1))

        t0 = time.time()
        last_telem = None
        s_idx = 0
        # Leave ~8s for 10-stratum eval at end of each 1-min CP
        train_budget = 50.0
        while (time.time() - t0) < train_budget:
            dly = strata_us[s_idx % len(strata_us)]
            s_idx += 1
            lr_use = lr_q10 if train_on else 0
            pkt = struct.pack("<BBHHHH", 16, 1, dly, dly, lr_use, 0)
            drain_udp(c)
            raw = c._send_binary(MAML_CMD_BATCH_STEP, pkt)
            if raw and len(raw) >= c.TELEM_SIZE:
                total_steps += 1
                last_telem = c._parse_hw_telemetry(raw)

        if last_telem is not None and train_on:
            saved_m3 = [list(map(int, row)) for row in last_telem.w_m3]
            saved_m8 = [list(map(int, row)) for row in last_telem.w_m8]

        # Evaluate ALL 10 strata with current weights (active state)
        load_weights_exact(c, saved_m3, saved_m8)
        per_stratum = {}
        enobs, rmses, corrs = [], [], []
        for dly in strata_us:
            ev = evaluate_fresh_vectors(c, W, alp, bet, dly, n_vecs=eval_vecs_per_stratum)
            per_stratum[str(dly)] = ev
            enobs.append(ev["true_enob"])
            rmses.append(ev["rmse"])
            corrs.append(ev["mean_corr"])

        mean_e = float(np.mean(enobs))
        mean_r = float(np.mean(rmses))
        mean_c = float(np.mean(corrs))
        m3_max = int(max(abs(v) for row in saved_m3[:6] for v in row))
        m8_max = int(max(abs(v) for row in saved_m8 for v in row))
        tag = "ON " if train_on else "OFF"
        print(f"[CP {cp:2d} | {t_start_min:2d}-{cp:2d}m | {tag} | steps={total_steps:5d} | M3≤{m3_max:2d} M8≤{m8_max:2d}] "
              f"Mean ENOB={mean_e:+.3f}b | RMSE={mean_r:4.1f} | corr={mean_c:.3f} | "
              f"min/max=[{min(enobs):+.2f}, {max(enobs):+.2f}]b")

        log["checkpoints"].append({
            "cp": cp,
            "t_min": cp,
            "train_on": train_on,
            "total_steps": total_steps,
            "m3_max": m3_max,
            "m8_max": m8_max,
            "mean_enob": round(mean_e, 3),
            "mean_rmse": round(mean_r, 1),
            "mean_corr": round(mean_c, 3),
            "per_stratum": per_stratum,
            "w_m3": saved_m3,
            "w_m8": saved_m8,
        })
        out_json.write_text(json.dumps(log, indent=2))

    print(f"[*] Saved {run_name} -> {out_json}")


def main():
    c = MamlUdpClient("192.168.1.50", 5000, timeout=3.0)
    try:
        # Pre-warm ONLY before Run 1: 30s @ 100% -> 2 min cool-down
        print("[*] Pre-warm: Heaters ON at 100% for 30 seconds...")
        c.set_heaters(True, [100, 100, 100, 100])
        time.sleep(30.0)
        c.set_heaters(False, [0, 0, 0, 0])
        print("[*] Pre-warm done. Heaters OFF — cooling down for 120 seconds...")
        time.sleep(120.0)

        # Run 1 (R56): Narrow 10 strata around 3.5 ms (125 us steps)
        strata_narrow = [3000, 3125, 3250, 3375, 3500, 3625, 3750, 3875, 4000, 4125]
        run_single_sweep(
            c, "R56_20m_10Strata_Narrow_3p0to4p125ms",
            strata_narrow,
            OUT_DIR / "R56_20m_10strata_3p0to4p125ms_toggle5m.json",
        )

        # Run 2 (R57): Wide 10 evenly-spaced strata from 2.5 ms to 4.5 ms (NO pre-warm!)
        strata_wide = [int(round(v)) for v in np.linspace(2500, 4500, 10)]
        run_single_sweep(
            c, "R57_20m_10Strata_Wide_2p5to4p5ms",
            strata_wide,
            OUT_DIR / "R57_20m_10strata_2p5to4p5ms_toggle5m.json",
        )
    finally:
        c.set_heaters(False, [0, 0, 0, 0])
        print("[*] Heaters confirmed OFF")


if __name__ == "__main__":
    main()
