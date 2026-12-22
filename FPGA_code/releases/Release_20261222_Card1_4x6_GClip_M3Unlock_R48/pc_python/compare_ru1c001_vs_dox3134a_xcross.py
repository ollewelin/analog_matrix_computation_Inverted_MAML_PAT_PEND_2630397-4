#!/usr/bin/env python3
"""
Side-by-side 4-Quadrant X-Multiplier Characterization on Card 1:
  - Col 0: M(33)[0,0] & M(33)[1,0] = NEW RU1C001UNTCL small-signal MOSFETs
  - Col 1: M(33)[0,1] & M(33)[1,1] = OLD DOX3134A power MOSFETs
  (Col 0 & Col 1 compensation jumpers physically removed.)

Phase 1: Sweep TRIM_REF DAC (0x1E subcmd 15) to find the exact X zero-crossing
         for each cell.
Phase 2: High-resolution X x W sweep at the optimal TRIM_REF (and at TRIM_REF=136
         if different), generating side-by-side comparison plots and linearity metrics.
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


def set_trim_ref(c: MamlUdpClient, code: int) -> None:
    send_binary_reliable(c, 0x1E, struct.pack("<BB", 15, int(code) & 0xFF))
    time.sleep(0.05)


def read_xw(c: MamlUdpClient, row: int, col: int, x_val: int, w_val: int, delay_us: int = 3500) -> int:
    for attempt in range(4):
        drain_udp(c)
        res = c.probe_cell_xw(
            MAT_M33, row, col,
            x_amp=int(x_val), w_fixed=int(w_val),
            sweep_input=True, hold=False,
            snap_dly_us=delay_us,
        )
        if res is not None:
            return int(res.adc49_zero[col] if x_val == 0 else res.adc49_pos[col])
        time.sleep(0.05)
    raise RuntimeError(f"UDP timeout probing M33[{row},{col}] at x={x_val}, w={w_val}")


def find_crossing(xs: np.ndarray, yp: np.ndarray, ym: np.ndarray):
    """Find linear-interpolated X where yp(X) - ym(X) == 0."""
    diff = yp - ym
    for i in range(len(xs) - 1):
        if diff[i] == 0:
            return float(xs[i])
        if diff[i] * diff[i + 1] < 0:
            t = -diff[i] / (diff[i + 1] - diff[i])
            return float(xs[i] + t * (xs[i + 1] - xs[i]))
    # No sign change in range: return closest endpoint info
    idx = int(np.argmin(np.abs(diff)))
    return None


def bilinear_r2(xs: np.ndarray, ws: np.ndarray, Z: np.ndarray):
    """Fit Z(w, x) = a*x*w + b*x + c*w + d and return R^2, pure-product share, and slope a."""
    XX, WW = np.meshgrid(xs, ws)
    xv = XX.ravel()
    wv = WW.ravel()
    yv = Z.ravel()
    A = np.column_stack([xv * wv, xv, wv, np.ones_like(xv)])
    coef, _, _, _ = np.linalg.lstsq(A, yv, rcond=None)
    yhat = A @ coef
    ss_res = float(np.sum((yv - yhat) ** 2))
    ss_tot = float(np.sum((yv - np.mean(yv)) ** 2))
    r2 = 1.0 - ss_res / max(ss_tot, 1e-9)
    # Also compute pure centered bilinear fit: a*(x - x0)*(w - w0) + y0
    a, b, c_coef, d = coef
    x_cross = -c_coef / a if abs(a) > 1e-9 else float("nan")
    w_null = -b / a if abs(a) > 1e-9 else float("nan")
    return r2, float(a), float(x_cross), float(w_null)


def main():
    dly_us = 3500
    cells = [
        (0, 0, "M33[0,0] NEW RU1C001UNTCL (Col 0)"),
        (1, 0, "M33[1,0] NEW RU1C001UNTCL (Col 0)"),
        (0, 1, "M33[0,1] OLD DOX3134A (Col 1)"),
        (1, 1, "M33[1,1] OLD DOX3134A (Col 1)"),
    ]

    c = MamlUdpClient(timeout=2.0)
    try:
        ver = c.query_version()
        print(f"[*] Connected: {ver}")
        c.set_heaters(False, [0, 0, 0, 0])
        c.set_config(
            mode=0, jumper_mode=1, led_switches=3, max_meas_win_pct=100, hadamard_khz=500,
            inner_loop_n=100, seed_pct=28, seed_mode=1, w_hid_mag=0, trim_hid_mag=0,
            hadamard_delay_us=dly_us, lr_inner_q16=0,
        )

        # Phase 1: Coarse TRIM_REF sweep to find X zero-crossing for all 4 cells
        trim_list = [128, 132, 135, 136, 137, 138, 140, 144]
        xs_coarse = np.array([-120, -80, -40, 0, 40, 80, 120], dtype=float)
        print("\n=== PHASE 1: TRIM_REF Sweep (W = +80 vs -80) to find X Zero-Crossing ===")
        trim_summary = {tr: {} for tr in trim_list}
        for tr in trim_list:
            set_trim_ref(c, tr)
            row_str = f"TRIM_REF={tr:3d} |"
            for (r, col, label) in cells:
                yp = np.array([read_xw(c, r, col, x, +80, dly_us) for x in xs_coarse], dtype=float)
                ym = np.array([read_xw(c, r, col, x, -80, dly_us) for x in xs_coarse], dtype=float)
                xc = find_crossing(xs_coarse, yp, ym)
                d_neg = float(yp[0] - ym[0])
                d_pos = float(yp[-1] - ym[-1])
                trim_summary[tr][(r, col)] = {
                    "x_cross": xc, "d_neg": d_neg, "d_pos": d_pos,
                    "y_min": float(min(yp.min(), ym.min())), "y_max": float(max(yp.max(), ym.max())),
                }
                xc_s = f"{xc:+6.1f}" if xc is not None else "  NONE"
                row_str += f" [{r},{col}] Xc={xc_s} (d-={d_neg:+5.0f},d+={d_pos:+5.0f}) |"
            print(row_str)

        # Pick best TRIM_REF where RU1C001UNTCL ([0,0],[1,0]) X_cross is closest to 0
        best_tr_new = 136
        best_score = 1e9
        for tr in trim_list:
            xcs = [trim_summary[tr][(0, 0)]["x_cross"], trim_summary[tr][(1, 0)]["x_cross"]]
            if all(v is not None for v in xcs):
                sc = sum(abs(v) for v in xcs)
                if sc < best_score:
                    best_score = sc
                    best_tr_new = tr
        print(f"\n[*] Best TRIM_REF for NEW RU1C001UNTCL (Col 0): {best_tr_new} (score={best_score:.1f})")

        # Also check best TRIM_REF for OLD DOX3134A (Col 1)
        best_tr_old = 136
        best_score_old = 1e9
        for tr in trim_list:
            xcs = [trim_summary[tr][(0, 1)]["x_cross"], trim_summary[tr][(1, 1)]["x_cross"]]
            if all(v is not None for v in xcs):
                sc = sum(abs(v) for v in xcs)
                if sc < best_score_old:
                    best_score_old = sc
                    best_tr_old = tr
        print(f"[*] Best TRIM_REF for OLD DOX3134A   (Col 1): {best_tr_old} (score={best_score_old:.1f})")

        # Phase 2: Fine 2D X x W sweep at best_tr_new (and at best_tr_old if different!)
        xs_fine = np.array([-120, -100, -80, -60, -40, -20, 0, 20, 40, 60, 80, 100, 120], dtype=float)
        ws_fine = np.array([-90, -60, -30, 0, 30, 60, 90], dtype=float)

        trims_to_sweep = [best_tr_new]
        if best_tr_old != best_tr_new:
            trims_to_sweep.append(best_tr_old)

        fine_data = {}
        for tr in trims_to_sweep:
            print(f"\n=== PHASE 2: Fine X x W Sweep at TRIM_REF = {tr} (t = {dly_us/1000:.1f} ms) ===")
            set_trim_ref(c, tr)
            fine_data[tr] = {}
            for (r, col, label) in cells:
                Z = np.zeros((len(ws_fine), len(xs_fine)), dtype=float)
                for wi, w in enumerate(ws_fine):
                    for xi, x in enumerate(xs_fine):
                        Z[wi, xi] = read_xw(c, r, col, x, w, dly_us)
                r2, a_slope, xc_fit, wn_fit = bilinear_r2(xs_fine, ws_fine, Z)
                xc_90 = find_crossing(xs_fine, Z[-1], Z[0])
                d_neg90 = float(Z[-1, 0] - Z[0, 0])
                d_pos90 = float(Z[-1, -1] - Z[0, -1])
                fine_data[tr][(r, col)] = {
                    "Z": Z.tolist(),
                    "r2": r2,
                    "a_slope": a_slope,
                    "x_cross_90": xc_90,
                    "x_cross_fit": xc_fit,
                    "w_null_fit": wn_fit,
                    "d_neg90": d_neg90,
                    "d_pos90": d_pos90,
                    "y_min": float(Z.min()),
                    "y_max": float(Z.max()),
                }
                xc_s = f"{xc_90:+6.1f}" if xc_90 is not None else "  NONE"
                print(
                    f"  {label:35s} | X_cross(±90)={xc_s} (fit={xc_fit:+6.1f}) | W_null={wn_fit:+5.1f} | "
                    f"R²={r2:.4f} | dY(-120)={d_neg90:+6.0f} dY(+120)={d_pos90:+6.0f} | Y=[{Z.min():+.0f}..{Z.max():+.0f}]"
                )

        # Save JSON summary
        out_json = REPO_ROOT / "FPGA_code/docs/figures/ru1c001_vs_dox3134a_xcross_data.json"
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps({
            "delay_us": dly_us,
            "best_tr_new": best_tr_new,
            "best_tr_old": best_tr_old,
            "xs_fine": xs_fine.tolist(),
            "ws_fine": ws_fine.tolist(),
            "trim_summary": {str(k): {f"{r},{col}": v for (r, col), v in d.items()} for k, d in trim_summary.items()},
            "fine_data": {str(tr): {f"{r},{col}": v for (r, col), v in d.items()} for tr, d in fine_data.items()},
        }, indent=2))

        # Plot 2x2 comparison figure at best_tr_new (and second figure if best_tr_old != best_tr_new)
        colors = plt.cm.coolwarm(np.linspace(0.05, 0.95, len(ws_fine)))
        for tr in trims_to_sweep:
            fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.5), facecolor="#0d1117")
            fig.suptitle(
                f"Card 1 M(33) 4-Quadrant X-Multiplier: NEW RU1C001UNTCL (Col 0) vs OLD DOX3134A (Col 1)\n"
                f"TRIM_REF = {tr} | t = {dly_us/1000:.1f} ms | Col 0 & Col 1 Comp Jumpers REMOVED",
                color="white", fontsize=13.5, fontweight="bold", y=0.98,
            )
            order = [(0, 0, axes[0, 0]), (0, 1, axes[0, 1]), (1, 0, axes[1, 0]), (1, 1, axes[1, 1])]
            for (r, col, ax) in order:
                ax.set_facecolor("#161b22")
                info = fine_data[tr][(r, col)]
                Z = np.array(info["Z"])
                is_new = (col == 0)
                tag = "NEW RU1C001UNTCL" if is_new else "OLD DOX3134A"
                for wi, w in enumerate(ws_fine):
                    lw = 2.4 if abs(w) == 90 else (1.8 if w == 0 else 1.4)
                    ls = "--" if w == 0 else "-"
                    ax.plot(xs_fine, Z[wi], color=colors[wi], linewidth=lw, linestyle=ls,
                            marker="o", markersize=3.5, label=f"W={int(w):+d}")
                xc = info["x_cross_90"]
                if xc is not None:
                    ax.axvline(xc, color="#3fb950" if is_new else "#f0883e", linestyle=":", linewidth=1.8, alpha=0.9)
                ax.axvline(0, color="#8b949e", linestyle="--", linewidth=0.9, alpha=0.5)
                ax.grid(True, color="#30363d", linestyle="--", alpha=0.5)
                xc_txt = f"{xc:+.1f}" if xc is not None else "NONE"
                title_col = "#58a6ff" if is_new else "#ffa657"
                ax.set_title(
                    f"M(33)[{r},{col}] — {tag}\n"
                    f"X_cross={xc_txt} | R²={info['r2']:.4f} | ΔY(-120)={info['d_neg90']:+.0f}, ΔY(+120)={info['d_pos90']:+.0f} LSB",
                    color=title_col, fontsize=10.5, fontweight="bold",
                )
                ax.set_xlabel("Input X on DAC_2 (LSB, 0 = code 128)", color="#c9d1d9", fontsize=9.5)
                ax.set_ylabel("ADC(49) Output (LSB)", color="#c9d1d9", fontsize=9.5)
                ax.tick_params(colors="#c9d1d9", labelsize=8.5)
                for sp in ax.spines.values():
                    sp.set_color("#30363d")
                if r == 0 and col == 1:
                    ax.legend(loc="upper left", fontsize=7.8, facecolor="#0d1117", edgecolor="#30363d", labelcolor="white", ncol=2)

            plt.tight_layout(rect=[0, 0, 1, 0.93])
            fig_path = REPO_ROOT / f"FPGA_code/docs/figures/fig_ru1c001_vs_dox3134a_trim{tr}.png"
            fig.savefig(fig_path, dpi=150, facecolor=fig.get_facecolor())
            plt.close(fig)
            print(f"[+] Saved plot: {fig_path}")

            # Also copy primary plot to artifact dir for direct inline viewing
            if tr == best_tr_new:
                art_path = Path("/home/olle/.gemini/antigravity/brain/78d21aeb-2adf-4b59-8e3e-9203f22336ed/ru1c001_vs_dox3134a_xcross.png")
                art_path.write_bytes(fig_path.read_bytes())
                print(f"[+] Copied artifact plot: {art_path}")

    finally:
        c.close()


if __name__ == "__main__":
    main()
