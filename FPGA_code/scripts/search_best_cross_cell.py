#!/usr/bin/env python3
"""
Single-Startup-Calibration Cross-Function Search Script for Dual-2T1C Cells.

Strict single-startup-calibration-guard compliance:
  - Searches (t_ms in [4.0..6.0], TRIM_DAC, X_offset, X_gain, W_offset, W_gain)
    held 100% FIXED ONCE for all 8 lines in the cross test!
  - Uses ONLY ONE fixed DC_REF per test (never per-row Y(0) subtraction!).
  - Scores pure bilinear crossing: Y ≈ a * (X - X_mid)*(W - W_mid) + DC_const
    (no linear W term allowed -> directly rewards true X-crossing and penalizes DC stacking!).
"""
import argparse
import math
import struct
import sys
import time
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from gui.udp_client import MamlUdpClient, MAML_CMD_CONFIG_GAIN_EXP


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix", type=int, default=2, help="0=M(3), 1=M(8), 2=M(33)")
    ap.add_argument("--row", type=int, default=0)
    ap.add_argument("--col", type=int, default=0)
    ap.add_argument("--out-png", default="/home/olle/.gemini/antigravity/brain/78d21aeb-2adf-4b59-8e3e-9203f22336ed/m33_cell00_optimal_cross_8lines.png")
    args = ap.parse_args()

    mat_name = {0: "M(3)", 1: "M(8)", 2: "M(33)"}.get(args.matrix, f"M({args.matrix})")
    use_adc45 = (args.matrix == 0)

    c = MamlUdpClient("192.168.1.50", 5000, timeout=2.5)
    c.set_heaters(False, [0, 0, 0, 0])
    c._send_binary(MAML_CMD_CONFIG_GAIN_EXP, struct.pack("<BBHB", 0, 1, 256, 90))
    c.clear_w33_hidden_offset()
    time.sleep(0.05)

    def probe_cell(x_amp, w_fixed, dly_us):
        for _ in range(5):
            r = c.probe_cell_xw(
                matrix_id=args.matrix, row=args.row, col=args.col,
                x_amp=int(x_amp), w_fixed=int(w_fixed),
                sweep_input=True, hold=False, snap_dly_us=int(dly_us),
            )
            if r is not None:
                return r
            time.sleep(0.02)
        raise RuntimeError("probe failed")

    def get_pos(r): return r.adc45_pos[args.col] if use_adc45 else r.adc49_pos[args.col]
    def get_neg(r): return r.adc45_neg[args.col] if use_adc45 else r.adc49_neg[args.col]
    def get_zero(r): return r.adc45_zero[args.col] if use_adc45 else r.adc49_zero[args.col]

    times_ms = [4.0, 4.5, 5.0, 5.5, 6.0]
    trims = [-120, -60, 0, 60, 120]
    x_full = np.array([-120, -80, -40, 0, 40, 80, 120])
    w_full = np.array([-100, -65, -30, 0, 30, 65, 100])

    print(f"=== Search Best Cross-Function for {mat_name} ({args.row},{args.col}) over t=4.0..6.0 ms, TRIM=-120..+120 ===")
    best_score = -1e9
    best_cfg = None

    for tm in times_ms:
        dly = int(round(tm * 1000))
        for trim in trims:
            c.set_config(
                mode=0, jumper_mode=3, led_switches=3, max_meas_win_pct=100, hadamard_khz=500,
                inner_loop_n=100, seed_pct=28, seed_mode=1, w_hid_mag=0, trim_hid_mag=trim,
                hadamard_delay_us=dly, lr_inner_q16=0,
            )
            time.sleep(0.02)
            Y = np.zeros((len(w_full), len(x_full)))
            for wi, w in enumerate(w_full):
                acc = {xv: [] for xv in x_full}
                for _ in range(2):
                    for xa in [40, 80, 120]:
                        r = probe_cell(xa, w, dly)
                        acc[-xa].append(get_neg(r))
                        acc[+xa].append(get_pos(r))
                        if xa == 120:
                            acc[0].append(get_zero(r))
                for xi, xv in enumerate(x_full):
                    Y[wi, xi] = float(np.mean(acc[xv]))

            local_best = (-1e9, None)
            for xi0 in range(0, len(x_full) - 2):
                for xi1 in range(xi0 + 2, len(x_full)):
                    xs = x_full[xi0:xi1 + 1]
                    x_mid = 0.5 * (xs[0] + xs[-1])
                    x_amp = 0.5 * (xs[-1] - xs[0])
                    if x_amp < 40:
                        continue
                    for wi0 in range(0, len(w_full) - 2):
                        for wi1 in range(wi0 + 2, len(w_full)):
                            ws = w_full[wi0:wi1 + 1]
                            w_mid = 0.5 * (ws[0] + ws[-1])
                            w_amp = 0.5 * (ws[-1] - ws[0])
                            if w_amp < 30:
                                continue
                            subY = Y[wi0:wi1 + 1, xi0:xi1 + 1]
                            XX, WW = np.meshgrid((xs - x_mid) / x_amp, (ws - w_mid) / w_amp)
                            A = np.column_stack([(XX * WW).ravel(), np.ones(subY.size)])
                            coef, _, _, _ = np.linalg.lstsq(A, subY.ravel(), rcond=None)
                            yhat = A @ coef
                            sig = float(np.std(yhat))
                            rmse = float(np.sqrt(np.mean((subY.ravel() - yhat) ** 2)))
                            enob = math.log2(max(sig / max(rmse, 1e-6), 1e-6))
                            score = enob if sig >= 20.0 else enob - 5.0
                            if score > local_best[0]:
                                local_best = (score, (tm, trim, x_mid, x_amp, w_mid, w_amp, sig, rmse, enob))
            sc, info = local_best
            print(f"t={tm:3.1f}ms TRIM={trim:+4d} | Best: X={info[2]:+.0f}±{info[3]:.0f}, W={info[4]:+.0f}±{info[5]:.0f} | sig={info[6]:5.1f} RMSE={info[7]:5.1f} | Pure X*W ENOB={info[8]:+.2f}b")
            if sc > best_score:
                best_score = sc
                best_cfg = info

    tm, trim, x_mid, x_amp, w_mid, w_amp, _, _, _ = best_cfg
    print(f"\n[*] GLOBAL WINNER for {mat_name}({args.row},{args.col}): t={tm:.1f}ms, TRIM={trim:+d}, X={x_mid:+.0f}±{x_amp:.0f}, W={w_mid:+.0f}±{w_amp:.0f}")

    # Dedicated 8-line x 5-X verification with ONE fixed DC_REF at (X_mid, W_mid)!
    dly = int(round(tm * 1000))
    c.set_config(
        mode=0, jumper_mode=3, led_switches=3, max_meas_win_pct=100, hadamard_khz=500,
        inner_loop_n=100, seed_pct=28, seed_mode=1, w_hid_mag=0, trim_hid_mag=int(trim),
        hadamard_delay_us=dly, lr_inner_q16=0,
    )
    time.sleep(0.05)

    x_verify = [int(round(v)) for v in np.linspace(x_mid - x_amp, x_mid + x_amp, 5)]
    w_verify = [int(round(v)) for v in np.linspace(w_mid - w_amp, w_mid + w_amp, 8)]

    def read_at_xw(xv, wv):
        if xv == 0:
            return get_zero(probe_cell(0, wv, dly))
        r = probe_cell(abs(xv), wv, dly)
        return get_pos(r) if xv > 0 else get_neg(r)

    dc_ref = float(np.mean([read_at_xw(int(round(x_mid)), int(round(w_mid))) for _ in range(10)]))
    print(f"\n=== 8-LINJERS VERIFIERING {mat_name}({args.row},{args.col}) (EN fast DC_REF={dc_ref:+.1f}, 8 skott/pkt) ===")
    hdr = "   W | " + " | ".join(f"X={xv:+4d}" for xv in x_verify)
    print(hdr)
    print("-" * len(hdr))
    Y_v = np.zeros((len(w_verify), len(x_verify)))
    for wi, wv in enumerate(w_verify):
        for xi, xv in enumerate(x_verify):
            vals = [read_at_xw(xv, wv) - dc_ref for _ in range(8)]
            Y_v[wi, xi] = float(np.mean(vals))
        print(f"{wv:+4d} | " + " | ".join(f"{Y_v[wi, xi]:+6.1f}" for xi in range(len(x_verify))))

    XX, WW = np.meshgrid((np.array(x_verify) - x_mid) / x_amp, (np.array(w_verify) - w_mid) / w_amp)
    A = np.column_stack([(XX * WW).ravel(), np.ones(Y_v.size)])
    coef, _, _, _ = np.linalg.lstsq(A, Y_v.ravel(), rcond=None)
    yhat = A @ coef
    sig = float(np.std(yhat))
    rmse = float(np.sqrt(np.mean((Y_v.ravel() - yhat) ** 2)))
    enob = math.log2(max(sig / max(rmse, 1e-6), 1e-6))
    print(f"\n[*] Verified 8x5 Pure (X-X_mid)*(W-W_mid) ENOB = {enob:+.2f} b (sig={sig:.1f} LSB, RMSE={rmse:.1f} LSB)")

    fig, ax = plt.subplots(figsize=(10, 6.2), facecolor="#0d1117")
    ax.set_facecolor("#161b22"); ax.grid(True, alpha=0.25, color="#8b949e"); ax.tick_params(colors="#c9d1d9")
    for sp in ax.spines.values():
        sp.set_color("#30363d")
    cols = ["#ff4b4b", "#ff8c42", "#ffd166", "#a8e6cf", "#39c5cf", "#4ea8de", "#9b5de5", "#f15bb5"]
    for wi, (wv, col) in enumerate(zip(w_verify, cols)):
        ax.plot(x_verify, Y_v[wi], marker="o", lw=2.3, ms=6.5, color=col, label=f"W = {wv:+d}")
    ax.axhline(0, color="#8b949e", ls="--", lw=1, alpha=0.7)
    ax.axvline(x_mid, color="#3fb950", ls=":", lw=1.5, label=f"X_mid = {x_mid:+.0f}")
    ax.set_title(
        f"Bästa 8-linjers kryss {mat_name}({args.row},{args.col}): t={tm:.1f}ms, TRIM={trim:+d}, "
        f"X={x_mid:+.0f}±{x_amp:.0f}, W={w_mid:+.0f}±{w_amp:.0f} (ENOB={enob:+.2f}b)",
        color="#f0f6fc", fontsize=10.5,
    )
    ax.set_xlabel("In-data X (DAC LSB)", color="#c9d1d9")
    ax.set_ylabel(f"{'ADC(45)' if use_adc45 else 'ADC(49)'} - DC_REF (LSB)", color="#c9d1d9")
    ax.set_xticks(x_verify)
    ax.legend(facecolor="#0d1117", edgecolor="#30363d", labelcolor="#c9d1d9", fontsize=9, ncol=2)
    plt.tight_layout()
    plt.savefig(args.out_png, dpi=150)
    print(f"Saved {args.out_png}")

    c.set_config(
        mode=0, jumper_mode=3, led_switches=3, max_meas_win_pct=100, hadamard_khz=500,
        inner_loop_n=100, seed_pct=28, seed_mode=1, w_hid_mag=0, trim_hid_mag=0,
        hadamard_delay_us=5500, lr_inner_q16=0,
    )


if __name__ == "__main__":
    main()
