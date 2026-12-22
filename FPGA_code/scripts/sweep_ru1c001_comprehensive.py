#!/usr/bin/env python3
"""
Comprehensive Multi-Sweep Characterization on Card 1:
  NEW RU1C001UNTCL (M33[0,0], M33[1,0] - Col 0) vs OLD DOX3134A (M33[0,1], M33[1,1] - Col 1)

Tests:
  A) Fine unsaturated X-curve sweep (W = -45..+45) at TRIM_REF = 135 (symmetric gain)
  B) High-resolution Weight-Axis Linearity Sweep: Y(W) for W = -100..+100 (step 10)
     at X = -80 and X = +80 (TRIM_REF = 135) -> directly exposes triode width & knee!
  C) 2T1C Retention / Time-Decay sweep across t = [1.5, 3.5, 5.0, 7.5] ms.
"""
import json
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

from gui.udp_client import MAT_M33, MamlUdpClient
from FPGA_code.scripts.run_card1_extended_thermal_sweep import drain_udp, send_binary_reliable
from FPGA_code.scripts.compare_ru1c001_vs_dox3134a_xcross import set_trim_ref, read_xw, bilinear_r2, find_crossing


def main():
    cells = [
        (0, 0, "M33[0,0] NEW RU1C001UNTCL"),
        (1, 0, "M33[1,0] NEW RU1C001UNTCL"),
        (0, 1, "M33[0,1] OLD DOX3134A"),
        (1, 1, "M33[1,1] OLD DOX3134A"),
    ]
    dly_us = 3500
    tr_sym = 135

    c = MamlUdpClient(timeout=2.0)
    try:
        c.set_heaters(False, [0, 0, 0, 0])
        c.set_config(
            mode=0, jumper_mode=1, led_switches=3, max_meas_win_pct=100, hadamard_khz=500,
            inner_loop_n=100, seed_pct=28, seed_mode=1, w_hid_mag=0, trim_hid_mag=0,
            hadamard_delay_us=dly_us, lr_inner_q16=0,
        )
        set_trim_ref(c, tr_sym)

        # --- SWEEP A: Fine unsaturated W in [-45..+45] at TRIM_REF=135 ---
        print(f"=== SWEEP A: Unsaturated W=[-45..+45] X-curves at TRIM_REF={tr_sym}, t=3.5ms ===")
        xs_a = np.array([-120, -100, -80, -60, -40, -20, 0, 20, 40, 60, 80, 100, 120], dtype=float)
        ws_a = np.array([-45, -30, -20, -10, 0, 10, 20, 30, 45], dtype=float)
        res_a = {}
        for (r, col, label) in cells:
            Z = np.zeros((len(ws_a), len(xs_a)), dtype=float)
            for wi, w in enumerate(ws_a):
                for xi, x in enumerate(xs_a):
                    Z[wi, xi] = read_xw(c, r, col, x, w, dly_us)
            r2, a_sl, xc_fit, wn_fit = bilinear_r2(xs_a, ws_a, Z)
            xc_45 = find_crossing(xs_a, Z[-1], Z[0])
            res_a[(r, col)] = {
                "Z": Z, "r2": r2, "xc_45": xc_45, "xc_fit": xc_fit, "wn_fit": wn_fit,
                "d_neg": float(Z[-1, 0] - Z[0, 0]), "d_pos": float(Z[-1, -1] - Z[0, -1]),
            }
            xc_s = f"{xc_45:+6.1f}" if xc_45 is not None else "  NONE"
            print(
                f"  {label:28s} | Xc(±45)={xc_s} | R²={r2:.4f} | "
                f"dY(-120)={res_a[(r,col)]['d_neg']:+6.0f} dY(+120)={res_a[(r,col)]['d_pos']:+6.0f}"
            )

        # --- SWEEP B: High-res Weight-Axis Linearity Y(W) at X=-100, X=0, X=+100 ---
        print(f"\n=== SWEEP B: Weight-Axis Linearity Y(W) for W=-100..+100 (step 10) at TRIM_REF={tr_sym} ===")
        ws_b = np.arange(-100, 101, 10, dtype=float)
        x_pts_b = [-100, 0, +100]
        res_b = {}
        for (r, col, label) in cells:
            curves = {}
            for xv in x_pts_b:
                curves[xv] = np.array([read_xw(c, r, col, xv, w, dly_us) for w in ws_b], dtype=float)
            res_b[(r, col)] = curves
            # Measure active triode width: where |dY/dW| > 20% of peak slope on the X=+100 curve
            dy_p = np.gradient(curves[+100], ws_b)
            dy_m = np.gradient(curves[-100], ws_b)
            pk_p = float(np.max(np.abs(dy_p)))
            pk_m = float(np.max(np.abs(dy_m)))
            w_act_p = int(np.sum(np.abs(dy_p) > 0.20 * pk_p) * 10)
            w_act_m = int(np.sum(np.abs(dy_m) > 0.20 * pk_m) * 10)
            print(
                f"  {label:28s} | X=+100: swing={curves[+100].max()-curves[+100].min():5.0f} LSB, "
                f"peak_dY/dW={pk_p:5.1f}, active_W_width≈{w_act_p:3d} LSB | "
                f"X=-100: swing={curves[-100].max()-curves[-100].min():5.0f} LSB, active_W_width≈{w_act_m:3d} LSB"
            )

        # --- SWEEP C: 2T1C Retention across t = [1.5, 3.5, 5.0, 7.5] ms ---
        print(f"\n=== SWEEP C: 2T1C Time-Decay / Retention (t = 1.5..7.5 ms, W=±30, X=±100, TRIM_REF={tr_sym}) ===")
        t_list = [1500, 3500, 5000, 7500]
        res_c = {t: {} for t in t_list}
        for tus in t_list:
            line = f"  t={tus/1000:.1f}ms |"
            for (r, col, label) in cells:
                yp_p = read_xw(c, r, col, +100, +30, tus)
                ym_p = read_xw(c, r, col, +100, -30, tus)
                yp_m = read_xw(c, r, col, -100, +30, tus)
                ym_m = read_xw(c, r, col, -100, -30, tus)
                res_c[tus][(r, col)] = {"d_pos": yp_p - ym_p, "d_neg": yp_m - ym_m}
                line += f" [{r},{col}] d+={yp_p-ym_p:+5d} d-={yp_m-ym_m:+5d} |"
            print(line)

        # --- PLOT 1: Sweep A (Unsaturated W=-45..+45 at TRIM_REF=135) ---
        colors_a = plt.cm.coolwarm(np.linspace(0.05, 0.95, len(ws_a)))
        fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.5), facecolor="#0d1117")
        fig.suptitle(
            f"Sweep A — Unsaturated 4-Quadrant X-Curves (W = -45..+45 LSB) at TRIM_REF = {tr_sym}\n"
            f"NEW RU1C001UNTCL (Col 0) vs OLD DOX3134A (Col 1) | t = 3.5 ms",
            color="white", fontsize=13.5, fontweight="bold", y=0.98,
        )
        for (r, col, ax) in [(0, 0, axes[0, 0]), (0, 1, axes[0, 1]), (1, 0, axes[1, 0]), (1, 1, axes[1, 1])]:
            ax.set_facecolor("#161b22")
            info = res_a[(r, col)]
            Z = info["Z"]
            is_new = (col == 0)
            tag = "NEW RU1C001UNTCL" if is_new else "OLD DOX3134A"
            for wi, w in enumerate(ws_a):
                lw = 2.3 if abs(w) == 45 else (1.8 if w == 0 else 1.4)
                ls = "--" if w == 0 else "-"
                ax.plot(xs_a, Z[wi], color=colors_a[wi], linewidth=lw, linestyle=ls,
                        marker="o", markersize=3.2, label=f"W={int(w):+d}")
            if info["xc_45"] is not None:
                ax.axvline(info["xc_45"], color="#3fb950" if is_new else "#f0883e", linestyle=":", linewidth=1.8)
            ax.axvline(0, color="#8b949e", linestyle="--", linewidth=0.8, alpha=0.5)
            ax.grid(True, color="#30363d", linestyle="--", alpha=0.5)
            xc_txt = f"{info['xc_45']:+.1f}" if info["xc_45"] is not None else "NONE"
            ax.set_title(
                f"M(33)[{r},{col}] — {tag}\n"
                f"X_cross={xc_txt} | R²={info['r2']:.4f} | ΔY(-120)={info['d_neg']:+.0f}, ΔY(+120)={info['d_pos']:+.0f} LSB",
                color="#58a6ff" if is_new else "#ffa657", fontsize=10.5, fontweight="bold",
            )
            ax.set_xlabel("Input X on DAC_2 (LSB)", color="#c9d1d9", fontsize=9.5)
            ax.set_ylabel("ADC(49) Output (LSB)", color="#c9d1d9", fontsize=9.5)
            ax.set_ylim(-1150, 1350)
            ax.tick_params(colors="#c9d1d9", labelsize=8.5)
            for sp in ax.spines.values():
                sp.set_color("#30363d")
            if r == 0 and col == 1:
                ax.legend(loc="upper right", fontsize=7.5, facecolor="#0d1117", edgecolor="#30363d", labelcolor="white", ncol=3)
        plt.tight_layout(rect=[0, 0, 1, 0.93])
        p_a = REPO_ROOT / "FPGA_code/docs/figures/fig_ru1c001_vs_dox3134a_sweepA_w45_trim135.png"
        fig.savefig(p_a, dpi=150, facecolor=fig.get_facecolor())
        plt.close(fig)

        # --- PLOT 2: Sweep B (Weight-Axis Linearity Y(W) + dY/dW) & Sweep C (Retention) ---
        fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.5), facecolor="#0d1117")
        fig.suptitle(
            f"Sweep B & C — Weight-Axis Triode Linearity Y(W) & 2T1C Retention (TRIM_REF = {tr_sym})\n"
            f"NEW RU1C001UNTCL (Blue/Cyan) vs OLD DOX3134A (Orange/Red)",
            color="white", fontsize=13.5, fontweight="bold", y=0.98,
        )
        style_map = {
            (0, 0): ("#58a6ff", "-",  "o", "M33[0,0] NEW RU1C001"),
            (1, 0): ("#39d353", "--", "s", "M33[1,0] NEW RU1C001"),
            (0, 1): ("#ffa657", "-",  "^", "M33[0,1] OLD DOX3134A"),
            (1, 1): ("#f85149", "--", "v", "M33[1,1] OLD DOX3134A"),
        }
        for ax in axes.ravel():
            ax.set_facecolor("#161b22")
            ax.grid(True, color="#30363d", linestyle="--", alpha=0.5)
            ax.tick_params(colors="#c9d1d9", labelsize=8.5)
            for sp in ax.spines.values():
                sp.set_color("#30363d")

        # Top-left: Y(W) at X = +100
        ax = axes[0, 0]
        for key, (col_c, ls, mk, lbl) in style_map.items():
            ax.plot(ws_b, res_b[key][+100], color=col_c, linestyle=ls, marker=mk, markersize=4, linewidth=2.0, label=lbl)
        ax.set_title("Weight Transfer Curve Y(W) at X = +100", color="white", fontsize=11, fontweight="bold")
        ax.set_xlabel("Differential Weight W (LSB)", color="#c9d1d9")
        ax.set_ylabel("ADC(49) Output (LSB)", color="#c9d1d9")
        ax.set_ylim(-1150, 1150)
        ax.legend(facecolor="#0d1117", edgecolor="#30363d", labelcolor="white", fontsize=8.5)

        # Top-right: Y(W) at X = -100
        ax = axes[0, 1]
        for key, (col_c, ls, mk, lbl) in style_map.items():
            ax.plot(ws_b, res_b[key][-100], color=col_c, linestyle=ls, marker=mk, markersize=4, linewidth=2.0, label=lbl)
        ax.set_title("Weight Transfer Curve Y(W) at X = -100", color="white", fontsize=11, fontweight="bold")
        ax.set_xlabel("Differential Weight W (LSB)", color="#c9d1d9")
        ax.set_ylabel("ADC(49) Output (LSB)", color="#c9d1d9")
        ax.set_ylim(-1150, 1150)

        # Bottom-left: Local Gain Slope dY/dW at X = +100 (Triode Window Width!)
        ax = axes[1, 0]
        for key, (col_c, ls, mk, lbl) in style_map.items():
            dy = np.gradient(res_b[key][+100], ws_b)
            ax.plot(ws_b, dy, color=col_c, linestyle=ls, marker=mk, markersize=4, linewidth=2.0, label=lbl)
        ax.axhline(0, color="#8b949e", linestyle="--", linewidth=0.8)
        ax.set_title("Local Triode Slope dY/dW at X = +100 (Wider = Better Linear Window)", color="white", fontsize=10.5, fontweight="bold")
        ax.set_xlabel("Differential Weight W (LSB)", color="#c9d1d9")
        ax.set_ylabel("dY / dW (LSB / LSB)", color="#c9d1d9")

        # Bottom-right: 2T1C Retention across t = 1.5..7.5 ms (W=±30)
        ax = axes[1, 1]
        ts_ms = [t / 1000.0 for t in t_list]
        for key, (col_c, ls, mk, lbl) in style_map.items():
            vals_p = [res_c[t][key]["d_pos"] for t in t_list]
            ax.plot(ts_ms, vals_p, color=col_c, linestyle=ls, marker=mk, markersize=5, linewidth=2.0, label=f"{lbl} (X=+100)")
        ax.set_title("2T1C Retention: ΔY(W=+30 vs -30) across t = 1.5..7.5 ms", color="white", fontsize=10.5, fontweight="bold")
        ax.set_xlabel("Snapshot Delay After Refresh (ms)", color="#c9d1d9")
        ax.set_ylabel("Differential Swing ΔY (LSB)", color="#c9d1d9")
        ax.legend(facecolor="#0d1117", edgecolor="#30363d", labelcolor="white", fontsize=8.0)

        plt.tight_layout(rect=[0, 0, 1, 0.93])
        p_bc = REPO_ROOT / "FPGA_code/docs/figures/fig_ru1c001_vs_dox3134a_sweepBC_linearity_retention.png"
        fig.savefig(p_bc, dpi=150, facecolor=fig.get_facecolor())
        plt.close(fig)

        # --- PLOT 3: Combined Direct Overlay (SOLID = NEW RU1C001UNTCL, DASHED = OLD DOX3134A) ---
        sel_ws = [-45, -20, 0, +20, +45]
        sel_cols = ["#3b82f6", "#38bdf8", "#f8fafc", "#fb923c", "#ef4444"]
        fig, axes = plt.subplots(1, 2, figsize=(14.0, 6.2), facecolor="#0d1117", sharey=True)
        fig.suptitle(
            f"Direct Overlay Comparison (Shared Y-Scale): SOLID = NEW RU1C001UNTCL (Col 0)  vs  DASHED = OLD DOX3134A (Col 1)\n"
            f"TRIM_REF = {tr_sym} | t = 3.5 ms | W = -45, -20, 0, +20, +45 LSB",
            color="white", fontsize=13.0, fontweight="bold", y=0.98,
        )
        for idx_r, r in enumerate([0, 1]):
            ax = axes[idx_r]
            ax.set_facecolor("#161b22")
            ax.grid(True, color="#30363d", linestyle="--", alpha=0.5)
            Z_new = res_a[(r, 0)]["Z"]
            Z_old = res_a[(r, 1)]["Z"]
            for w_val, col_c in zip(sel_ws, sel_cols):
                wi = int(np.where(ws_a == w_val)[0][0])
                ax.plot(xs_a, Z_new[wi], color=col_c, linestyle="-", linewidth=2.5, marker="o", markersize=4.0,
                        label=f"W={w_val:+d} NEW")
                ax.plot(xs_a, Z_old[wi], color=col_c, linestyle="--", linewidth=1.8, marker="x", markersize=4.5, alpha=0.80,
                        label=f"W={w_val:+d} OLD")
            ax.axvline(-49.2, color="#3fb950", linestyle=":", linewidth=1.4, alpha=0.8)
            ax.axvline(0, color="#8b949e", linestyle="--", linewidth=0.8, alpha=0.5)
            ax.set_ylim(-1150, 1350)
            ax.set_title(
                f"Row {r}: M(33)[{r},0] NEW (R²={res_a[(r,0)]['r2']:.4f})  vs  M(33)[{r},1] OLD (R²={res_a[(r,1)]['r2']:.4f})",
                color="#58a6ff", fontsize=11.0, fontweight="bold",
            )
            ax.set_xlabel("Input X on DAC_2 (LSB)", color="#c9d1d9", fontsize=10.0)
            if idx_r == 0:
                ax.set_ylabel("ADC(49) Output (LSB)", color="#c9d1d9", fontsize=10.0)
            ax.tick_params(colors="#c9d1d9", labelsize=9.0)
            for sp in ax.spines.values():
                sp.set_color("#30363d")
            if idx_r == 1:
                ax.legend(loc="upper right", fontsize=7.8, facecolor="#0d1117", edgecolor="#30363d", labelcolor="white", ncol=2)

        plt.tight_layout(rect=[0, 0, 1, 0.91])
        p_ov = REPO_ROOT / "FPGA_code/docs/figures/fig_ru1c001_vs_dox3134a_overlay_solid_vs_dashed.png"
        fig.savefig(p_ov, dpi=150, facecolor=fig.get_facecolor())
        plt.close(fig)

        # Save full JSON data for reproducibility
        out_json = REPO_ROOT / "FPGA_code/docs/figures/ru1c001_vs_dox3134a_comprehensive_data.json"
        out_json.write_text(json.dumps({
            "trim_ref": tr_sym,
            "delay_us": dly_us,
            "xs_a": xs_a.tolist(),
            "ws_a": ws_a.tolist(),
            "sweep_a": {f"{r},{col}": {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in d.items()} for (r, col), d in res_a.items()},
            "ws_b": ws_b.tolist(),
            "sweep_b": {f"{r},{col}": {str(xk): xv.tolist() for xk, xv in d.items()} for (r, col), d in res_b.items()},
            "sweep_c": {str(t): {f"{r},{col}": v for (r, col), v in d.items()} for t, d in res_c.items()},
        }, indent=2))

        # Copy plots to artifact dir for direct inspection
        art_dir = Path("/home/olle/.gemini/antigravity/brain/78d21aeb-2adf-4b59-8e3e-9203f22336ed")
        (art_dir / "ru1c001_sweepA_w45_trim135.png").write_bytes(p_a.read_bytes())
        (art_dir / "ru1c001_sweepBC_linearity_retention.png").write_bytes(p_bc.read_bytes())
        (art_dir / "ru1c001_overlay_solid_vs_dashed.png").write_bytes(p_ov.read_bytes())
        print(f"\n[+] Saved plots:\n  {p_a}\n  {p_bc}\n  {p_ov}")

    finally:
        c.close()


if __name__ == "__main__":
    main()
