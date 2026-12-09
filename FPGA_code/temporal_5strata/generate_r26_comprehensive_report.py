#!/usr/bin/env python3
"""Comprehensive Technical Report Generator for Card 2 80% Heat Bias-Cell Training Run (r26).

Generates the exact same comprehensive multi-page PDF + Markdown style as
INVERTED_MAML_CARD2_TEMPORAL_5TO6MS_TECHNICAL_REPORT.pdf, including:
  - 4-panel Temporal Integral Timeline with BOTH 50% Freeze (blue --) and 75% M3-Centered (magenta -.) lines
  - 2D Temporal Profile ENOB(t) & Loss(t) across [5.00..6.00 ms] (P4 vs P5, P10 vs P11)
  - All 5 color-coded 180-weight trajectory figures (All Weights Overview, W8 MSB/LSB by Col, W3 MSB/LSB by Col)
    with both 50% and 75% vertical break lines clearly marked!
  - Full 14-phase table showing TRN, FRZ (M3+M8), M3C (M8 Only), Δ(M3), Loss Area, and Bias/Clock excursions.
"""

import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image as PILImage
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY

JSON_PATH = "FPGA_code/logs/bit_slicing/card2_temporal_5strata_5to6ms_bias_train_80pct_r26.json"
OUT_FIG_DIR = "FPGA_code/temporal_5strata/reports_bias_train_80pct_r26"
OUT_MD = "FPGA_code/docs/INVERTED_MAML_CARD2_TEMPORAL_5TO6MS_BIAS_TRAIN_80PCT_R26_REPORT.md"
OUT_PDF = "FPGA_code/docs/INVERTED_MAML_CARD2_TEMPORAL_5TO6MS_BIAS_TRAIN_80PCT_R26_REPORT.pdf"

os.makedirs(OUT_FIG_DIR, exist_ok=True)


def rolling_mean(x: np.ndarray, w: int = 15) -> np.ndarray:
    if len(x) < w:
        return x
    cs = np.cumsum(np.insert(x, 0, 0.0))
    res = np.empty_like(x)
    half = w // 2
    for i in range(len(x)):
        lo, hi = max(0, i - half), min(len(x), i + half + 1)
        res[i] = (cs[hi] - cs[lo]) / (hi - lo)
    return res


def get_phase_bounds_and_lines(h):
    t_min = np.array([float(r["elapsed_s"]) / 60.0 for r in h])
    pidx = np.array([int(r["phase_idx"]) for r in h])
    bounds, last_p = [], -1
    for i, p in enumerate(pidx):
        if p != last_p:
            bounds.append(t_min[i])
            last_p = p
    bounds.append(t_min[-1])
    frz = [t_min[i] for i in range(1, len(h)) if h[i].get("weights_frozen_hold") and not h[i - 1].get("weights_frozen_hold")]
    m3c = [t_min[i] for i in range(1, len(h)) if h[i].get("m3_centered_hold") and not h[i - 1].get("m3_centered_hold")]
    return t_min, pidx, bounds, frz, m3c


def plot_timeline(d, out_png):
    h, meta = d["history"], d["metadata"]
    t_min, pidx, bounds, frz, m3c = get_phase_bounds_and_lines(h)
    comb = np.array([float(r["combined_enob_raw"]) for r in h])
    msb = np.array([float(r["enob_msb"]) for r in h])
    lsb = np.array([float(r["enob_lsb"]) for r in h])
    loss = np.array([float(r["loss_msb"]) + float(r["loss_lsb"]) for r in h])
    w8m_lo = np.array([r["w8_msb_range"][0] for r in h])
    w8m_hi = np.array([r["w8_msb_range"][1] for r in h])
    w3_lo = np.array([min(r["w3_msb_range"][0], r["w3_lsb_range"][0]) for r in h])
    w3_hi = np.array([max(r["w3_msb_range"][1], r["w3_lsb_range"][1]) for r in h])

    dt_ms = max(0.001, (meta["t_max_us"] - meta["t_min_us"]) / 1000.0)
    enob_area = comb * dt_ms
    loss_area = loss * dt_ms

    fig, axes = plt.subplots(4, 1, figsize=(14, 13.0), sharex=True, gridspec_kw={"height_ratios": [2.4, 2.0, 1.7, 1.8]})
    ax0, ax1, ax2, ax3 = axes
    ax0.set_title(
        f"Card 2 (1k/1k, r26): 80% Heat + Active Bias/Ref Cell Training — 5-Strata [5.0..6.0 ms] + 50% Freeze & 75% M3-Center Split\n"
        f"LR={meta['lr']}, L2={meta['l2_reg']} (Bias 5×), Mom={meta['momentum']}, Clamp=±{meta['clamp_lsb']} LSB | Smooth Eq. 6 (No abs)",
        fontsize=11.6, fontweight="bold", pad=10,
    )
    y_top = max(9.8 * dt_ms, float(np.max(enob_area)) + 0.6 * dt_ms)
    y_bot = max(0.0, float(np.min(enob_area)) - 0.5 * dt_ms)
    for pi in range(len(bounds) - 1):
        reg = meta["phases"][pi]["regler"]
        heat = meta["phases"][pi]["duty"] if meta["phases"][pi]["heater"] else 0.0
        for ax in axes:
            ax.axvspan(bounds[pi], bounds[pi + 1], color="#e8f5e9" if reg else "#ffebee", alpha=0.5, zorder=0)
        ax0.text(0.5 * (bounds[pi] + bounds[pi + 1]), y_top - 0.1 * dt_ms, f"P{pi+1} ({heat:.0f}%)\n{'ON' if reg else 'OFF'}",
                 ha="center", va="top", fontsize=7.5, fontweight="bold", color="#1b5e20" if reg else "#b71c1c")

    ax0.plot(t_min, enob_area, color="#1565c0", alpha=0.25, linewidth=0.8)
    ax0.plot(t_min, rolling_mean(enob_area, 15), color="#0d47a1", linewidth=2.2, label="ENOB Area ∫[5.0..6.0 ms] dt (bit·ms)")
    for fi, tf in enumerate(frz):
        for ai, ax in enumerate(axes):
            ax.axvline(tf, color="#0066ff", linestyle="--", linewidth=1.5, label="50% Weight Freeze M3+M8 (LR=0)" if (fi == 0 and ai == 0) else None)
    for mi, tm in enumerate(m3c):
        for ai, ax in enumerate(axes):
            ax.axvline(tm, color="#d500f9", linestyle="-.", linewidth=1.5, label="75% M3 Centered / M8 Only (LR=0)" if (mi == 0 and ai == 0) else None)
    ax0.set_ylim(y_bot, y_top)
    ax0.set_ylabel("ENOB Area (bit·ms)", fontweight="bold")
    ax0.grid(True, linestyle=":", alpha=0.6)
    ax0.legend(loc="lower left", fontsize=8.4)

    ax1.semilogy(t_min, loss_area, color="#d84315", alpha=0.25, linewidth=0.8)
    ax1.semilogy(t_min, rolling_mean(loss_area, 15), color="#bf360c", linewidth=2.1, label="Loss Area ∫[5.0..6.0 ms] dt (LSB²·ms)")
    ax1.set_ylim(max(500 * dt_ms, float(np.min(loss_area)) * 0.7), float(np.max(loss_area)) * 1.4)
    ax1.set_ylabel("Loss Area (LSB²·ms, Log)", fontweight="bold")
    ax1.grid(True, which="both", linestyle=":", alpha=0.6)
    ax1.legend(loc="upper left", fontsize=8.8)

    ax2.plot(t_min, rolling_mean(msb, 15), color="#1976d2", linewidth=1.8, label="MSB Slice ENOB")
    ax2.plot(t_min, rolling_mean(lsb, 15), color="#7b1fa2", linewidth=1.8, label="LSB Slice ENOB")
    ax2.set_ylim(max(0.0, float(min(np.min(msb), np.min(lsb))) - 0.4), float(max(np.max(msb), np.max(lsb))) + 0.5)
    ax2.set_ylabel("Slice ENOB (b)", fontweight="bold")
    ax2.grid(True, linestyle=":", alpha=0.6)
    ax2.legend(loc="lower left", fontsize=8.8)

    ax3.fill_between(t_min, w8m_lo, w8m_hi, color="#00897b", alpha=0.35, label="W8 MSB Envelope")
    ax3.plot(t_min, w3_hi, color="#f57c00", linewidth=1.2, label="W3[0..5] Max/Min")
    ax3.plot(t_min, w3_lo, color="#f57c00", linewidth=1.2)
    ax3.axhline(+meta["clamp_lsb"], color="#b71c1c", linestyle="--", linewidth=1.0)
    ax3.axhline(-meta["clamp_lsb"], color="#b71c1c", linestyle="--", linewidth=1.0)
    ax3.set_ylim(-100, 100)
    ax3.set_ylabel("Weights (LSB)", fontweight="bold")
    ax3.set_xlabel("Elapsed Experiment Time (Minutes)", fontweight="bold")
    ax3.grid(True, linestyle=":", alpha=0.6)
    ax3.legend(loc="lower left", ncol=2, fontsize=8.5)

    plt.tight_layout()
    plt.savefig(out_png, dpi=220)
    plt.close()


def plot_2d_enob(d, out_png):
    tp = d.get("temporal_profiles", {})
    fig, axes = plt.subplots(2, 2, figsize=(13.8, 8.8), sharex=True)
    pairs = [("P4", "P5", "Cycle 2 (80% Heat): P4 (OFF) vs P5 (End-of-Phase M8+Bias Frozen)"),
             ("P10", "P11", "Hot Cycle 5 (80% Heat): P10 (OFF) vs P11 (End-of-Phase M8+Bias Frozen)")]
    for col, (k_off, k_on, title) in enumerate(pairs):
        ax_e, ax_l = axes[0, col], axes[1, col]
        if k_off in tp and k_on in tp:
            keys = sorted(tp[k_off], key=lambda s: int(s))
            xs = [tp[k_off][k]["delay_ms"] for k in keys]
            yo_e = [tp[k_off][k]["comb_mean"] for k in keys]
            yn_e = [tp[k_on][k]["comb_mean"] for k in keys]
            yo_l = [tp[k_off][k]["loss_mean"] for k in keys]
            yn_l = [tp[k_on][k]["loss_mean"] for k in keys]

            area_e = float(np.trapz(np.array(yn_e) - np.array(yo_e), x=np.array(xs)))
            area_l_off = float(np.trapz(np.array(yo_l), x=np.array(xs)))
            area_l_on = float(np.trapz(np.array(yn_l), x=np.array(xs)))
            l_ratio = area_l_off / max(area_l_on, 1.0)

            ax_e.plot(xs, yn_e, "o-", color="#0d47a1", linewidth=2.4, markersize=7, label=f"{k_on}: Frozen Hold (LR=0)")
            ax_e.plot(xs, yo_e, "s--", color="#d32f2f", linewidth=2.1, markersize=6, label=f"{k_off}: Uncompensated (OFF)")
            ax_e.fill_between(xs, yo_e, yn_e, color="#4caf50", alpha=0.24, label=f"ENOB Area Lift = {area_e:+.2f} bit·ms")

            ax_l.semilogy(xs, yn_l, "o-", color="#0d47a1", linewidth=2.4, markersize=7, label=f"{k_on} Loss Area = {area_l_on:,.0f} LSB²·ms")
            ax_l.semilogy(xs, yo_l, "s--", color="#d32f2f", linewidth=2.1, markersize=6, label=f"{k_off} Loss Area = {area_l_off:,.0f} LSB²·ms")
            ax_l.fill_between(xs, yn_l, yo_l, color="#ff9800", alpha=0.22, label=f"Loss Area Reduction = {l_ratio:.2f}×")

        ax_e.set_title(title, fontsize=10.5, fontweight="bold")
        ax_e.grid(True, linestyle=":", alpha=0.6)
        ax_e.legend(loc="best", fontsize=8.3)
        ax_l.set_xlabel("Snapshot Delay After Refresh (ms)", fontweight="bold")
        ax_l.grid(True, which="both", linestyle=":", alpha=0.6)
        ax_l.legend(loc="best", fontsize=8.3)
    axes[0, 0].set_ylabel("Combined ENOB (bits)", fontweight="bold")
    axes[1, 0].set_ylabel("Total Squared Loss (LSB², Log)", fontweight="bold")
    fig.suptitle("Card 2 (r26, 80% Heat + Bias Training): 2D Temporal ENOB Area & Loss Area [5.00 .. 6.00 ms]", fontsize=12.0, fontweight="bold")
    plt.tight_layout()
    plt.savefig(out_png, dpi=220)
    plt.close()


def plot_all_180_weights(d, out_png):
    h, meta = d["history"], d["metadata"]
    t_min, _, bounds, frz, m3c = get_phase_bounds_and_lines(h)
    w8m = np.array([r["w8_msb"] for r in h])  # (N, 7, 6)
    w8l = np.array([r["w8_lsb"] for r in h])
    w3m = np.array([r["w3_msb"] for r in h])  # (N, 8, 6)
    w3l = np.array([r["w3_lsb"] for r in h])

    fig, axes = plt.subplots(4, 1, figsize=(14, 11.5), sharex=True)
    panels = [
        (axes[0], w8m, "Matrix 8 MSB (42 Weights: R0–R5 Data + R6 Bias)", 96),
        (axes[1], w8l, "Matrix 8 LSB (42 Weights: R0–R5 Data + R6 Bias)", 96),
        (axes[2], w3m, "Matrix 3 MSB (48 Weights: R0–R5 Data + R6 ClkB1 + R7 ClkRef)", 60),
        (axes[3], w3l, "Matrix 3 LSB (48 Weights: R0–R5 Data + R6 ClkB1 + R7 ClkRef)", 60),
    ]
    row_cols = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#e377c2", "#17becf"]
    for ax, arr, title, ylim in panels:
        for pi in range(len(bounds) - 1):
            reg = meta["phases"][pi]["regler"]
            ax.axvspan(bounds[pi], bounds[pi + 1], color="#e8f5e9" if reg else "#ffebee", alpha=0.45, zorder=0)
        for tf in frz:
            ax.axvline(tf, color="#0066ff", linestyle="--", linewidth=1.2, alpha=0.8)
        for tm in m3c:
            ax.axvline(tm, color="#d500f9", linestyle="-.", linewidth=1.2, alpha=0.8)
        nrows, ncols = arr.shape[1], arr.shape[2]
        for r in range(nrows):
            ls = "--" if r >= 6 else "-"
            lw = 1.1 if r >= 6 else 0.75
            for c in range(ncols):
                ax.plot(t_min, arr[:, r, c], color=row_cols[r % len(row_cols)], linestyle=ls, linewidth=lw, alpha=0.75)
        ax.axhline(0, color="#666666", linewidth=0.7)
        ax.set_ylim(-ylim, ylim)
        ax.set_ylabel("LSB", fontweight="bold")
        ax.set_title(title, fontsize=10.2, fontweight="bold")
        ax.grid(True, linestyle=":", alpha=0.5)
    axes[-1].set_xlabel("Elapsed Time (min)  |  Blue -- : 50% Freeze (M3+M8)  |  Magenta -· : 75% M3 Centered (M8 Only)", fontweight="bold")
    fig.suptitle("Card 2 (r26, 80% Heat + Bias Training): All 180 Compensation Weights Overview", fontsize=12.5, fontweight="bold")
    plt.tight_layout()
    plt.savefig(out_png, dpi=200)
    plt.close()


def plot_by_col(d, key, title_prefix, out_png, ylim=96):
    h, meta = d["history"], d["metadata"]
    t_min, _, bounds, frz, m3c = get_phase_bounds_and_lines(h)
    arr = np.array([r[key] for r in h])  # (N, nrows, 6)
    nrows = arr.shape[1]
    row_cols = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#e377c2", "#17becf"]
    row_names = ["R0", "R1", "R2", "R3", "R4", "R5", "R6 (Bias/Clk)" if nrows == 8 else "R6 (Bias)", "R7 (ClkRef)"]

    fig, axes = plt.subplots(2, 3, figsize=(14.5, 8.2), sharex=True, sharey=True)
    for c in range(6):
        ax = axes[c // 3, c % 3]
        for pi in range(len(bounds) - 1):
            reg = meta["phases"][pi]["regler"]
            ax.axvspan(bounds[pi], bounds[pi + 1], color="#e8f5e9" if reg else "#ffebee", alpha=0.45, zorder=0)
        for tf in frz:
            ax.axvline(tf, color="#0066ff", linestyle="--", linewidth=1.1, alpha=0.8)
        for tm in m3c:
            ax.axvline(tm, color="#d500f9", linestyle="-.", linewidth=1.1, alpha=0.8)
        for r in range(nrows):
            ls = "--" if r >= 6 else "-"
            lw = 1.4 if r >= 6 else 1.0
            ax.plot(t_min, arr[:, r, c], color=row_cols[r], linestyle=ls, linewidth=lw, label=row_names[r] if c == 0 else None)
        ax.axhline(0, color="#666666", linewidth=0.7)
        if ylim >= 90:
            ax.axhline(90, color="#d32f2f", linestyle=":", linewidth=0.9)
            ax.axhline(-90, color="#d32f2f", linestyle=":", linewidth=0.9)
        ax.set_title(f"Column {c} (Rows 0–{nrows-1})", fontsize=10, fontweight="bold")
        ax.set_ylim(-ylim, ylim)
        ax.grid(True, linestyle=":", alpha=0.5)
        if c == 0:
            ax.legend(loc="upper left", fontsize=7.2, ncol=2, framealpha=0.85)
        if c % 3 == 0:
            ax.set_ylabel("Weight (LSB)", fontweight="bold")
        if c >= 3:
            ax.set_xlabel("Elapsed Time (min)", fontweight="bold")
    fig.suptitle(f"{title_prefix}  |  Blue -- : 50% Freeze  |  Magenta -· : 75% M3 Centered", fontsize=12, fontweight="bold")
    plt.tight_layout()
    plt.savefig(out_png, dpi=200)
    plt.close()


def compute_stats(d):
    h, meta = d["history"], d["metadata"]
    dt_ms = max(0.001, (meta["t_max_us"] - meta["t_min_us"]) / 1000.0)
    prows = []
    for pi, p in enumerate(meta["phases"]):
        rows = [r for r in h if r["phase_idx"] == pi]
        if not rows:
            continue
        reg = p["regler"]
        trn = [r for r in rows if not r.get("weights_frozen_hold")]
        frz = [r for r in rows if r.get("weights_frozen_hold") and not r.get("m3_centered_hold")]
        m3c = [r for r in rows if r.get("m3_centered_hold")]

        w8m_all = np.array([r["w8_msb"] for r in (frz if frz else rows)])
        w3m_all = np.array([r["w3_msb"] for r in (frz if frz else rows)])
        w8_r6_pk = int(np.max(np.abs(w8m_all[:, 6, :])))
        w3_d_pk = int(np.max(np.abs(w3m_all[:, :6, :])))
        # Deviation of M3 R6/R7 from initial ±40 staircase
        stair6 = np.array([-40, -24, -8, 8, 24, 40])
        stair7 = np.array([40, 24, 8, -8, -24, -40])
        w3_bias_dev = int(max(np.max(np.abs(w3m_all[:, 6, :] - stair6)), np.max(np.abs(w3m_all[:, 7, :] - stair7))))

        prows.append({
            "pnum": pi + 1, "name": p["name"], "regler": reg, "n": len(rows),
            "trn_e": float(np.mean([r["combined_enob_raw"] * dt_ms for r in trn])) if trn else None,
            "frz_e": float(np.mean([r["combined_enob_raw"] * dt_ms for r in frz])) if frz else None,
            "m3c_e": float(np.mean([r["combined_enob_raw"] * dt_ms for r in m3c])) if m3c else None,
            "mean_e": float(np.mean([r["combined_enob_raw"] * dt_ms for r in rows])),
            "mean_l": float(np.mean([(r["loss_msb"] + r["loss_lsb"]) * dt_ms for r in rows])),
            "frz_l": float(np.mean([(r["loss_msb"] + r["loss_lsb"]) * dt_ms for r in frz])) if frz else None,
            "m3c_l": float(np.mean([(r["loss_msb"] + r["loss_lsb"]) * dt_ms for r in m3c])) if m3c else None,
            "w8_rng": f"[{int(w8m_all.min()):+d}, {int(w8m_all.max()):+d}]",
            "w8_r6_pk": w8_r6_pk,
            "w3_d_pk": w3_d_pk,
            "w3_b_dev": w3_bias_dev,
        })
    return dt_ms, prows


def main():
    with open(JSON_PATH) as f:
        d = json.load(f)

    p_tl = os.path.join(OUT_FIG_DIR, "fig_r26_timeline.png")
    p_2d = os.path.join(OUT_FIG_DIR, "fig_r26_2d_enob.png")
    p_all = os.path.join(OUT_FIG_DIR, "fig_r26_w8_w3_all_weights.png")
    p_w8m = os.path.join(OUT_FIG_DIR, "fig_r26_w8_msb_by_col.png")
    p_w8l = os.path.join(OUT_FIG_DIR, "fig_r26_w8_lsb_by_col.png")
    p_w3m = os.path.join(OUT_FIG_DIR, "fig_r26_w3_msb_by_col.png")
    p_w3l = os.path.join(OUT_FIG_DIR, "fig_r26_w3_lsb_by_col.png")

    plot_timeline(d, p_tl)
    plot_2d_enob(d, p_2d)
    plot_all_180_weights(d, p_all)
    plot_by_col(d, "w8_msb", "Card 2 (r26, 80% Heat + Bias Train): Matrix 8 MSB by Column (R0–R5 + R6 Bias)", p_w8m, ylim=96)
    plot_by_col(d, "w8_lsb", "Card 2 (r26, 80% Heat + Bias Train): Matrix 8 LSB by Column (R0–R5 + R6 Bias)", p_w8l, ylim=96)
    plot_by_col(d, "w3_msb", "Card 2 (r26, 80% Heat + Bias Train): Matrix 3 MSB by Column (R0–R5 + R6/R7 Clk)", p_w3m, ylim=65)
    plot_by_col(d, "w3_lsb", "Card 2 (r26, 80% Heat + Bias Train): Matrix 3 LSB by Column (R0–R5 + R6/R7 Clk)", p_w3l, ylim=65)

    dt_ms, prows = compute_stats(d)
    n_pairs = len(d["history"])

    # Print console summary
    print(f"=== r26 (80% HEAT + BIAS/REF CELL TRAINING) SUMMARY ({n_pairs} pairs) ===")
    for r in prows:
        if not r["regler"]:
            print(f"P{r['pnum']:2d} OFF: ENOB={r['mean_e']:.2f} bit·ms | Loss={r['mean_l']:8,.0f}")
        else:
            dm3 = r["frz_e"] - r["m3c_e"]
            print(f"P{r['pnum']:2d} ON : TRN={r['trn_e']:.2f} | FRZ(M3+M8)={r['frz_e']:.2f} | M3C(M8 only)={r['m3c_e']:.2f} | Δ(M3)={dm3:+.3f} | W8={r['w8_rng']} W8_R6=±{r['w8_r6_pk']} | W3_d=±{r['w3_d_pk']} W3_clk_dev=±{r['w3_b_dev']}")

    # Write Markdown report
    p10, p11, p13, p14 = prows[9], prows[10], prows[12], prows[13]
    md = [
        "# Inverted MAML Analog Matrix (Card 2, r26): 80% Heat + Active Bias/Ref Cell Training & 75% M3-Ablation Split",
        "",
        f"**Hardware:** Card 2 (`1k / 1k` 50/50 Passive Summing Attenuator, Dual-2T1C Crossbar, T120F324 + T20F256)  ",
        f"**Firmware:** `HW_LOGIC: 0x20261128` | `T120_SOC_ETH_FW v2.2-MAML` (Smooth Eq. 6 + Bias/Ref Training ON: `M3 R6/R7 = 0x3F`, `M8 R6 = 0x3F`, `5×` Bias L2 Anchor)  ",
        f"**Dataset:** `{os.path.basename(JSON_PATH)}` (`{n_pairs:,}` pairs, `[5.00..6.00 ms]`, `80%` Heat, `50%` FRZ M3+M8 → `75%` M3C M8 Only)  ",
        "**Notice:** *INVERTED MAML ANALOG MATRIX — PATENT PENDING SE 2630397-4*",
        "",
        "---",
        "",
        "## Executive Summary",
        f"- **Hot Cycle 5 (`P10 OFF` vs `P11 ON`):** `P11 FRZ (M3+M8) = {p11['frz_e']:.2f} bit·ms` and `P11 M3C (M8+Bias Only) = {p11['m3c_e']:.2f} bit·ms` vs `P10 OFF = {p10['mean_e']:.2f} bit·ms` (**`+{p11['frz_e']-p10['mean_e']:.2f} bit·ms`** lift; Loss Area reduced **`{p10['mean_l']/p11['frz_l']:.2f}×`** from `{p10['mean_l']:,.0f}` to `{p11['frz_l']:,.0f} LSB²·ms`).",
        f"- **Late-Stage Hold (`P13 ON` vs `P14 OFF`):** `P13 FRZ (M3+M8) = {p13['frz_e']:.2f} bit·ms` vs `P13 M3C (M8 Only) = {p13['m3c_e']:.2f} bit·ms` (`Δ(M3) = {p13['frz_e']-p13['m3c_e']:+.3f} bit·ms`) vs `P14 OFF = {p14['mean_e']:.2f} bit·ms` (**`+{p13['frz_e']-p14['mean_e']:.2f} bit·ms`** lift).",
        f"- **Bias/Ref Cell Excursions:** With bias training enabled (`5×` L2 anchor), `M(8) R6 (Bias)` moved up to **`±{max(r['w8_r6_pk'] for r in prows)} LSB`** and `M(3) R6/R7` adapted by **`±{max(r['w3_b_dev'] for r in prows)} LSB`** around the `±40 LSB` staircase.",
        "",
        "## Complete 14-Phase Evaluation (`FRZ` vs `M3C` Ablation Split)",
        "",
        "| Phase | Condition | Pairs | `TRN` (`0–50%`) | `FRZ M3+M8` (`50–75%`) | `M3C M8 Only` (`75–100%`) | `Δ(M3)` | `W8` Range (`R6 Bias`) | `W3` Data (`Clk Δ`) |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for r in prows:
        if not r["regler"]:
            md.append(f"| `P{r['pnum']}` | {r['name'].split(': ')[1]} | `{r['n']}` | `{r['mean_e']:.2f}` | — | — | — | `[+0, +0]` | `±0` |")
        else:
            dm3 = r["frz_e"] - r["m3c_e"]
            md.append(f"| `P{r['pnum']}` | {r['name'].split(': ')[1]} | `{r['n']}` | `{r['trn_e']:.2f}` | **`{r['frz_e']:.2f}`** | **`{r['m3c_e']:.2f}`** | `{dm3:+.3f}` | `{r['w8_rng']}` (`±{r['w8_r6_pk']}`) | `±{r['w3_d_pk']}` (`±{r['w3_b_dev']}`) |")
    md.extend([
        "",
        "## Complete Visual Telemetry (All 180 Weights + 50% & 75% Vertical Break Lines)",
        f"![2D Temporal ENOB Area & Loss Area](../temporal_5strata/reports_bias_train_80pct_r26/{os.path.basename(p_2d)})",
        f"![16-Minute Timeline with 50% Freeze & 75% M3-Center Lines](../temporal_5strata/reports_bias_train_80pct_r26/{os.path.basename(p_tl)})",
        f"![All 180 Compensation Weights Overview](../temporal_5strata/reports_bias_train_80pct_r26/{os.path.basename(p_all)})",
        f"![Matrix 8 MSB by Column](../temporal_5strata/reports_bias_train_80pct_r26/{os.path.basename(p_w8m)})",
        f"![Matrix 8 LSB by Column](../temporal_5strata/reports_bias_train_80pct_r26/{os.path.basename(p_w8l)})",
        f"![Matrix 3 MSB by Column](../temporal_5strata/reports_bias_train_80pct_r26/{os.path.basename(p_w3m)})",
        f"![Matrix 3 LSB by Column](../temporal_5strata/reports_bias_train_80pct_r26/{os.path.basename(p_w3l)})",
    ])
    with open(OUT_MD, "w") as f:
        f.write("\n".join(md) + "\n")

    # Build Multi-Page Comprehensive PDF
    styles = getSampleStyleSheet()
    t_st = ParagraphStyle("T", parent=styles["Heading1"], fontSize=13.5, leading=16.5, textColor=colors.HexColor("#0F2C59"))
    h_st = ParagraphStyle("H", parent=styles["Heading2"], fontSize=11, leading=14, textColor=colors.HexColor("#0F2C59"), spaceBefore=6, spaceAfter=4)
    b_st = ParagraphStyle("B", parent=styles["Normal"], fontSize=8.5, leading=11.5, alignment=TA_JUSTIFY)
    c_st = ParagraphStyle("C", parent=styles["Normal"], fontSize=7.5, alignment=TA_CENTER, textColor=colors.HexColor("#444444"), spaceAfter=6)

    def add_img(story_list, path, w_mm, h_mm, cap):
        with PILImage.open(path) as im:
            iw, ih = im.size
        sc = min((w_mm * mm) / iw, (h_mm * mm) / ih)
        story_list.extend([Image(path, width=iw * sc, height=ih * sc), Paragraph(cap, c_st)])

    doc = SimpleDocTemplate(OUT_PDF, pagesize=A4, leftMargin=13 * mm, rightMargin=13 * mm, topMargin=12 * mm, bottomMargin=12 * mm)
    story = [
        Paragraph("Inverted MAML Analog Matrix (Card 2, r26): 80% Heat + Bias/Ref Training & 75% M3-Ablation Comprehensive Report", t_st),
        Spacer(1, 3),
        Paragraph(
            f"<b>Hardware:</b> Card 2 (1k/1k, Dual-2T1C) | <b>Firmware:</b> v2.2-MAML (Smooth Eq. 6, Bias/Ref Train Masks = 0x3F, 5× Bias L2) | "
            f"<b>Dataset:</b> {n_pairs:,} pairs, [5.00..6.00 ms], 80% Heat, 50% Freeze (M3+M8) → 75% M3 Centered (M8 Only).",
            b_st,
        ),
        Spacer(1, 4),
        Paragraph(
            f"<b>Key Results:</b> In Hot Cycle 5 (<b>P11 vs P10 OFF</b>), frozen ENOB Area reaches <b>{p11['frz_e']:.2f} bit·ms</b> (M3+M8) and "
            f"<b>{p11['m3c_e']:.2f} bit·ms</b> (M8+Bias Only) vs <b>{p10['mean_e']:.2f} bit·ms</b> uncompensated — a <b>+{p11['frz_e']-p10['mean_e']:.2f} bit·ms</b> lift "
            f"(<b>{p10['mean_l']/p11['frz_l']:.2f}×</b> Loss Area reduction). In late-stage <b>P13 vs P14 OFF</b>, ENOB reaches <b>{p13['frz_e']:.2f} bit·ms</b> (M3+M8) "
            f"vs <b>{p13['m3c_e']:.2f} bit·ms</b> (M8 Only, Δ(M3) = {p13['frz_e']-p13['m3c_e']:+.3f} bit·ms) vs <b>{p14['mean_e']:.2f} bit·ms</b> OFF.",
            b_st,
        ),
        Spacer(1, 6),
        Paragraph("Complete 14-Phase Evaluation Table (TRN / 50% FRZ M3+M8 / 75% M3C M8-Only)", h_st),
    ]

    tdata = [["Phase", "Condition", "Pairs", "TRN", "FRZ M3+M8", "M3C M8", "Δ(M3)", "W8 (R6 Bias)", "W3 (Clk Δ)"]]
    for r in prows:
        if not r["regler"]:
            tdata.append([f"P{r['pnum']}", r["name"].split(": ")[1], str(r["n"]), f"{r['mean_e']:.2f}", "—", "—", "—", "[0, 0]", "±0"])
        else:
            dm3 = r["frz_e"] - r["m3c_e"]
            tdata.append([f"P{r['pnum']}", r["name"].split(": ")[1], str(r["n"]), f"{r['trn_e']:.2f}", f"{r['frz_e']:.2f}", f"{r['m3c_e']:.2f}", f"{dm3:+.3f}", f"{r['w8_rng']} (±{r['w8_r6_pk']})", f"±{r['w3_d_pk']} (±{r['w3_b_dev']})"])
    tbl = Table(tdata, colWidths=[12*mm, 34*mm, 12*mm, 14*mm, 19*mm, 17*mm, 15*mm, 33*mm, 24*mm])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F2C59")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 7.2),
        ("ALIGN", (2, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CCCCCC")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F7FA")]),
    ]))
    story.extend([tbl, Spacer(1, 6)])
    add_img(story, p_2d, 182, 105, "Figure 1: 2D Temporal ENOB Area & Loss Area across [5.00..6.00 ms] (P4 vs P5 and P10 vs P11).")

    story.append(PageBreak())
    add_img(story, p_tl, 182, 245, "Figure 2: Complete 16-Minute 4-Panel Timeline with 50% Weight Freeze (Blue --) and 75% M3-Centered (Magenta -·) Break Lines.")

    story.append(PageBreak())
    add_img(story, p_all, 182, 245, "Figure 3: Complete 180-Weight Overview (W8 MSB/LSB + W3 MSB/LSB) showing active Bias/Clock trajectories and 50%/75% break lines.")

    story.append(PageBreak())
    add_img(story, p_w8m, 182, 118, "Figure 4: Matrix 8 MSB by Column (Col 0–5, R0–R5 Data + R6 Bias dashed) with 50% Freeze and 75% M3-Center vertical lines.")
    add_img(story, p_w8l, 182, 118, "Figure 5: Matrix 8 LSB by Column (Col 0–5, R0–R5 Data + R6 Bias dashed) with 50% Freeze and 75% M3-Center vertical lines.")

    story.append(PageBreak())
    add_img(story, p_w3m, 182, 118, "Figure 6: Matrix 3 MSB by Column (Col 0–5, R0–R5 Data + R6 ClkB1 & R7 ClkRef dashed) showing live bias/clock movement and 75% reset.")
    add_img(story, p_w3l, 182, 118, "Figure 7: Matrix 3 LSB by Column (Col 0–5, R0–R5 Data + R6 ClkB1 & R7 ClkRef dashed) showing live bias/clock movement and 75% reset.")

    doc.build(story)
    print("Wrote MD :", OUT_MD)
    print("Wrote PDF:", OUT_PDF)


if __name__ == "__main__":
    main()
