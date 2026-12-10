#!/usr/bin/env python3
"""Generate comprehensive figures, Markdown, and PDF report for the 2-hour 60% Heat Parameter Sweep (r27)."""

from __future__ import annotations
import os
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

JSON_PATH = Path("FPGA_code/logs/bit_slicing/card2_temporal_5strata_2h_sweep_60pct_r27.json")
OUT_DIR = Path("FPGA_code/temporal_5strata/reports_2h_sweep_60pct_r27")
MD_PATH = Path("FPGA_code/docs/INVERTED_MAML_CARD2_2H_SWEEP_60PCT_R27_REPORT.md")
PDF_PATH = Path("FPGA_code/docs/INVERTED_MAML_CARD2_2H_SWEEP_60PCT_R27_REPORT.pdf")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(JSON_PATH) as f:
        data = json.load(f)

    hist = data["history"]
    summaries = data["block_summaries"]
    t_min = np.array([r["elapsed_s"] / 60.0 for r in hist])
    enob = np.array([r["combined_enob_raw"] for r in hist])
    phases = data["metadata"]["phases"]

    # ------------------------------------------------------------------
    # Fig 1: Full 116-minute ENOB Timeline across all 11 blocks
    # ------------------------------------------------------------------
    fig1, ax = plt.subplots(figsize=(14, 5.2), dpi=180)
    ax.plot(t_min, enob, color="#1f77b4", lw=0.7, alpha=0.85, label="Combined ENOB Area [5.00..6.00 ms]")
    # Rolling 25-pt smooth
    if len(enob) > 25:
        kern = np.ones(25) / 25.0
        sm = np.convolve(enob, kern, mode="same")
        ax.plot(t_min, sm, color="#0b3c5d", lw=1.2, alpha=0.95, label="25-pt Moving Avg")

    # Shade OFF / TRN / FRZ / M3C and annotate block IDs
    acc_s = 0.0
    for p in phases:
        t0 = acc_s / 60.0
        t1 = (acc_s + p["dur_s"]) / 60.0
        if not p["regler"]:
            ax.axvspan(t0, t1, color="#ffcccc", alpha=0.35)
        else:
            t_frz = t0 + 5.0
            t_m3c = t0 + 7.5
            ax.axvspan(t0, t_frz, color="#e6f5e6", alpha=0.28)
            ax.axvspan(t_frz, t_m3c, color="#fff7cc", alpha=0.30)
            ax.axvspan(t_m3c, t1, color="#f2e6ff", alpha=0.30)
            ax.axvline(t_frz, color="#1f77b4", ls="--", lw=0.7, alpha=0.7)
            ax.axvline(t_m3c, color="#b300b3", ls="-.", lw=0.7, alpha=0.7)
            ax.text(0.5 * (t0 + t1), 8.65, p["block_id"], ha="center", va="top",
                    fontsize=8.5, fontweight="bold", color="#222222")
        acc_s += p["dur_s"]

    ax.set_title("Card 2 (60% Heat, Fixed Refclk): 2-Hour 11-Block Parameter Sweep ENOB Timeline (r27)", fontsize=12, fontweight="bold")
    ax.set_xlabel("Elapsed Time (minutes)")
    ax.set_ylabel("Combined ENOB Area [5.00..6.00 ms] (bit-ms)")
    ax.set_ylim(4.2, 8.9)
    ax.set_xlim(0, t_min[-1])
    ax.grid(True, ls=":", alpha=0.5)
    ax.legend(loc="upper right", fontsize=8.5)
    fig1.tight_layout()
    f1_path = OUT_DIR / "fig1_2h_enob_timeline.png"
    fig1.savefig(f1_path)

    # ------------------------------------------------------------------
    # Fig 2: Per-Block ENOB Comparison (OFF, FRZ, M3C) + Delta(M3)
    # ------------------------------------------------------------------
    ids = [s["block_id"] for s in summaries]
    x = np.arange(len(ids))
    off_v = [s["off_enob"] for s in summaries]
    frz_v = [s["frz_enob"] for s in summaries]
    m3c_v = [s["m3c_enob"] for s in summaries]
    dm3_v = [s["delta_m3"] for s in summaries]
    short_lbl = [
        f"{s['block_id']}\nLR={s['params']['lr']:.3f}\nL2={s['params']['l2']}\nM={s['params']['mom']:.1f} K={s['params']['k']}\nM3={ {6:'1x',7:'.5x',8:'.25x'}[s['params']['m3_sh']] }"
        for s in summaries
    ]

    fig2, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 7.2), dpi=180, gridspec_kw={"height_ratios": [2.2, 1.0]}, sharex=True)
    w = 0.26
    ax1.bar(x - w, off_v, width=w, color="#d9534f", alpha=0.85, label="OFF Center Ref (30s)")
    ax1.bar(x,     frz_v, width=w, color="#2ca02c", alpha=0.90, label="FRZ M3+M8 Hold (2.5m, LR=0)")
    ax1.bar(x + w, m3c_v, width=w, color="#9467bd", alpha=0.90, label="M3C M8-Only Hold (2.5m, LR=0)")
    for i in range(len(ids)):
        ax1.text(x[i], frz_v[i] + 0.08, f"{frz_v[i]:.2f}", ha="center", va="bottom", fontsize=7.5, fontweight="bold", color="#1b5e20")
    ax1.set_ylabel("ENOB Area (bit-ms)")
    ax1.set_ylim(4.0, 8.8)
    ax1.set_title("2-Hour Parameter Sweep Results: OFF vs Frozen (M3+M8) vs M3-Centered (M8-Only)", fontsize=12, fontweight="bold")
    ax1.grid(True, axis="y", ls=":", alpha=0.5)
    ax1.legend(loc="upper right", fontsize=8.5)

    colors_dm3 = ["#2ca02c" if v >= 0 else "#d62728" for v in dm3_v]
    ax2.bar(x, dm3_v, width=0.5, color=colors_dm3, alpha=0.88)
    ax2.axhline(0, color="black", lw=0.9)
    for i, v in enumerate(dm3_v):
        va = "bottom" if v >= 0 else "top"
        off_y = 0.012 if v >= 0 else -0.012
        ax2.text(x[i], v + off_y, f"{v:+.3f}", ha="center", va=va, fontsize=7.5, fontweight="bold")
    ax2.set_ylabel("Δ(M3) = FRZ - M3C\n(bit-ms)")
    ax2.set_ylim(-0.34, 0.14)
    ax2.set_xticks(x)
    ax2.set_xticklabels(short_lbl, fontsize=7.5)
    ax2.grid(True, axis="y", ls=":", alpha=0.5)
    fig2.tight_layout()
    f2_path = OUT_DIR / "fig2_block_enob_and_delta_m3.png"
    fig2.savefig(f2_path)

    # ------------------------------------------------------------------
    # Fig 3: Oscillation Damping (M3 & M8 std / p2p) across all 11 blocks
    # ------------------------------------------------------------------
    m3_std = [s["m3_osc_std_lsb"] for s in summaries]
    m3_p2p = [s["m3_osc_p2p_lsb"] for s in summaries]
    m8_std = [s["m8_osc_std_lsb"] for s in summaries]
    m8_p2p = [s["m8_osc_p2p_lsb"] for s in summaries]

    fig3, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 6.8), dpi=180, sharex=True)
    ax1.bar(x - 0.18, m3_std, width=0.35, color="#1f77b4", label="M(3) Mean Temporal Std (LSB)")
    ax1.bar(x + 0.18, m3_p2p, width=0.35, color="#ff7f0e", label="M(3) Mean Peak-to-Peak (LSB)")
    for i in range(len(ids)):
        ax1.text(x[i] - 0.18, m3_std[i] + 0.02, f"{m3_std[i]:.2f}", ha="center", va="bottom", fontsize=7.5)
        ax1.text(x[i] + 0.18, m3_p2p[i] + 0.02, f"{m3_p2p[i]:.2f}", ha="center", va="bottom", fontsize=7.5)
    ax1.set_ylabel("M(3) Oscillation (LSB)")
    ax1.set_title("Active Training Weight Oscillation (Last 120s of 5-Min TRN) Across All 11 Parameter Sets", fontsize=12, fontweight="bold")
    ax1.grid(True, axis="y", ls=":", alpha=0.5)
    ax1.legend(loc="upper left", fontsize=8.5)

    ax2.bar(x - 0.18, m8_std, width=0.35, color="#2ca02c", label="M(8) Mean Temporal Std (LSB)")
    ax2.bar(x + 0.18, m8_p2p, width=0.35, color="#d62728", label="M(8) Mean Peak-to-Peak (LSB)")
    for i in range(len(ids)):
        ax2.text(x[i] - 0.18, m8_std[i] + 0.3, f"{m8_std[i]:.2f}", ha="center", va="bottom", fontsize=7.5)
        ax2.text(x[i] + 0.18, m8_p2p[i] + 0.3, f"{m8_p2p[i]:.1f}", ha="center", va="bottom", fontsize=7.5)
    ax2.set_ylabel("M(8) Oscillation (LSB)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(short_lbl, fontsize=7.5)
    ax2.grid(True, axis="y", ls=":", alpha=0.5)
    ax2.legend(loc="upper left", fontsize=8.5)
    fig3.tight_layout()
    f3_path = OUT_DIR / "fig3_oscillation_comparison.png"
    fig3.savefig(f3_path)

    # ------------------------------------------------------------------
    # Fig 4: M(3) & M(8) Weight Envelopes (Min/Max Range) Over Full 2 Hours
    # ------------------------------------------------------------------
    w3_min = np.array([r["w3_msb_range"][0] for r in hist])
    w3_max = np.array([r["w3_msb_range"][1] for r in hist])
    w8_min = np.array([r["w8_msb_range"][0] for r in hist])
    w8_max = np.array([r["w8_msb_range"][1] for r in hist])

    fig4, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 6.4), dpi=180, sharex=True)
    ax1.fill_between(t_min, w3_min, w3_max, color="#1f77b4", alpha=0.45, label="M(3) Data Rows R0..R5 Envelope (MSB)")
    ax1.plot(t_min, w3_max, color="#1f77b4", lw=0.6)
    ax1.plot(t_min, w3_min, color="#1f77b4", lw=0.6)
    ax1.axhline(0, color="black", lw=0.6)
    ax1.set_ylabel("M(3) Weight (LSB)")
    ax1.set_title("2-Hour Compensation Weight Excursions: M(3) R0..R5 (Top) and M(8) R0..R6 (Bottom) — Refclk R6/R7 Drift = 0 LSB", fontsize=11.5, fontweight="bold")
    ax1.grid(True, ls=":", alpha=0.5)
    ax1.legend(loc="upper left", fontsize=8.5)

    ax2.fill_between(t_min, w8_min, w8_max, color="#2ca02c", alpha=0.40, label="M(8) Envelope (MSB)")
    ax2.plot(t_min, w8_max, color="#2ca02c", lw=0.6)
    ax2.plot(t_min, w8_min, color="#2ca02c", lw=0.6)
    ax2.axhline(90, color="#d62728", ls="--", lw=0.8, label="±90 LSB Clamp Rail")
    ax2.axhline(-90, color="#d62728", ls="--", lw=0.8)
    ax2.axhline(0, color="black", lw=0.6)
    ax2.set_ylabel("M(8) Weight (LSB)")
    ax2.set_xlabel("Elapsed Time (minutes)")
    ax2.set_xlim(0, t_min[-1])
    ax2.grid(True, ls=":", alpha=0.5)
    ax2.legend(loc="upper left", fontsize=8.5)
    fig4.tight_layout()
    f4_path = OUT_DIR / "fig4_weight_envelopes_2h.png"
    fig4.savefig(f4_path)

    # ------------------------------------------------------------------
    # Save Multi-Page PDF Report
    # ------------------------------------------------------------------
    with PdfPages(PDF_PATH) as pdf:
        # Page 1: Title + Executive Summary Table
        fig_p1 = plt.figure(figsize=(11.69, 8.27), dpi=180)
        fig_p1.text(0.04, 0.94, "Inverted MAML Card 2 — 2-Hour 60% Heat Parameter Sweep & Oscillation Study (r27)",
                    fontsize=14, fontweight="bold", color="#0b3c5d")
        fig_p1.text(0.04, 0.905, "Physical Silicon | 5-Strata [5.00..6.00 ms] | 11 Blocks x 10.5 min (33,538 pairs, 1h 56m) | Refclk Staircase Locked (0 LSB Drift)",
                    fontsize=9.5, color="#444444")

        col_labels = ["Block", "LR", "L2", "Mom", "K", "M3x", "OFF", "TRN(60s)", "FRZ", "Lift", "M3C", "Δ(M3)", "M3 std/p2p", "M8 std/p2p", "M8max"]
        table_rows = []
        for s in summaries:
            p = s["params"]
            m3x = {6: "1.0x", 7: "0.5x", 8: "0.25x"}[p["m3_sh"]]
            table_rows.append([
                s["block_id"], f"{p['lr']:.3f}", str(p["l2"]), f"{p['mom']:.2f}", str(p["k"]), m3x,
                f"{s['off_enob']:.3f}", f"{s['trn_last60s_enob']:.3f}", f"{s['frz_enob']:.3f}",
                f"{s['lift_frz_vs_off']:+.3f}", f"{s['m3c_enob']:.3f}", f"{s['delta_m3']:+.3f}",
                f"{s['m3_osc_std_lsb']:.2f}/{s['m3_osc_p2p_lsb']:.2f}",
                f"{s['m8_osc_std_lsb']:.2f}/{s['m8_osc_p2p_lsb']:.2f}",
                f"{s['m8_max_abs_lsb']:.0f}",
            ])
        ax_t = fig_p1.add_axes([0.03, 0.37, 0.94, 0.50])
        ax_t.axis("off")
        tbl = ax_t.table(cellText=table_rows, colLabels=col_labels, loc="center", cellLoc="center")
        tbl.auto_set_font_size(False)
        tbl.set_fontsize(8.0)
        tbl.scale(1.0, 1.45)
        for (r, c), cell in tbl.get_celld().items():
            if r == 0:
                cell.set_facecolor("#0b3c5d")
                cell.set_text_props(color="white", fontweight="bold")
            elif r % 2 == 0:
                cell.set_facecolor("#f4f7fa")
            if r > 0 and c == 11:
                val = summaries[r - 1]["delta_m3"]
                cell.set_text_props(color="#1b5e20" if val >= 0 else "#b71c1c", fontweight="bold")

        findings = (
            "KEY EMPIRICAL FINDINGS (CARD 2 PHYSICAL SILICON, 2026-12-10):\n"
            "1. Firmware Derivative Sync & Refclk Lock Verified: Zero cross-cycle gradient mixing in Verilog 10.000 ms frame; Refclk R6/R7 drift = 0 LSB across all 11 blocks.\n"
            "2. Oscillation Damping Solved: Lowering Momentum (0.90 -> 0.50) and using K=2/4 mini-batching crushed sawtooth oscillation by 4-6x\n"
            "   (M3 std: 0.18 -> 0.04 LSB, M8 std: 1.89 -> 0.46 LSB in B05/B09; B11 achieved Lift +2.243 bit-ms with M8 std = 0.66 LSB and max 61 LSB, zero rail clamping).\n"
            "3. Best Overall ENOB Lift: B10 (LR=0.055, L2=1920, Mom=0.90, K=4, M3=0.5x) reached FRZ = 7.290 bit-ms (Lift +2.681 bit-ms over OFF = 4.608),\n"
            "   beating B08 (K=2) on BOTH ENOB (+0.110 bit-ms) and oscillation (-25% M8 std). Best quiet/no-clamp point: B11 (LR=0.035, L2=960, Mom=0.50, K=4 -> +2.243 bit-ms).\n"
            "4. CRITICAL LAYER-1 (M3) FINDING: In 10/10 thermally warm blocks (B02..B11), Δ(M3) = FRZ - M3C is strictly NEGATIVE (-0.038 to -0.271 bit-ms),\n"
            "   even when M3 oscillation is virtually zero (0.04 LSB) and Refclk is locked. Larger M3 movement (B03, L2=960) yields larger penalty (-0.271 bit-ms).\n"
            "   DIAGNOSIS: Strongly indicates a polarity/sign inversion in the Layer-1 M(3) chain-rule backpropagation term (dx8 -> grad_m3) through inverting Sigmoid 4!\n"
            "   Next step: Direct hardware sign-check test on grad_m3 (compare +grad_m3 vs -grad_m3 in controlled 60% heat A/B test)."
        )
        fig_p1.text(0.04, 0.05, findings, fontsize=8.5, family="monospace", va="bottom",
                    bbox=dict(boxstyle="round,pad=0.6", facecolor="#f8f9fa", edgecolor="#cccccc"))
        pdf.savefig(fig_p1)
        plt.close(fig_p1)

        for fig in (fig1, fig2, fig3, fig4):
            pdf.savefig(fig)
            plt.close(fig)

    # ------------------------------------------------------------------
    # Write Markdown Report
    # ------------------------------------------------------------------
    md_lines = [
        "# Inverted MAML Card 2 — 2-Hour 60% Heat Parameter Sweep & Oscillation Study (`r27`)",
        "",
        f"- **Date:** 2026-12-10",
        f"- **Hardware:** Card 2 (`1k/1k` attenuator, Trion T120F324 + T20F256, `HW_LOGIC: 0x20261128`, `v2.2-MAML`)",
        f"- **Window & Heat:** 5-Strata `[5.00 .. 6.00 ms]`, continuous **60% heater duty**, **11 blocks × 10.5 min** (`33,538` pairs, `1h 56m`)",
        f"- **Refclk Staircase (`M3` R6 & R7):** Strictly locked (`0x00u` train masks) — **0 LSB drift** verified across all 11 blocks",
        f"- **Raw Data:** `{JSON_PATH}`",
        "",
        "## 1. Summary Table (All 11 Parameter Sets)",
        "",
        "| Block | LR | L2 | Mom | K | M3 Scale | OFF | TRN (last 60s) | FRZ (M3+M8) | Lift (FRZ-OFF) | M3C (M8 Only) | Δ(M3) | M3 std / p2p (LSB) | M8 std / p2p (LSB) | M8 max | Refclk Drift |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for s in summaries:
        p = s["params"]
        m3x = {6: "1.0x", 7: "0.5x", 8: "0.25x"}[p["m3_sh"]]
        md_lines.append(
            f"| **{s['block_id']}** | {p['lr']:.3f} | {p['l2']} | {p['mom']:.2f} | {p['k']} | {m3x} | "
            f"{s['off_enob']:.3f} | {s['trn_last60s_enob']:.3f} | **{s['frz_enob']:.3f}** | "
            f"**{s['lift_frz_vs_off']:+.3f}** | {s['m3c_enob']:.3f} | **{s['delta_m3']:+.3f}** | "
            f"{s['m3_osc_std_lsb']:.2f} / {s['m3_osc_p2p_lsb']:.2f} | "
            f"{s['m8_osc_std_lsb']:.2f} / {s['m8_osc_p2p_lsb']:.2f} | "
            f"{s['m8_max_abs_lsb']:.0f} | {s['refclk_max_drift_lsb']} |"
        )
    md_lines += [
        "",
        "## 2. Key Conclusions",
        "",
        "1. **Oscillation Damping Confirmed:** Switching from `Mom=0.90, K=1` to `Mom=0.50` and `K=2, 4` cut `M(3)` oscillation from `0.18 / 0.83 LSB` down to `0.04 / 0.12 LSB` (`B09`) and `M(8)` oscillation from `1.89 / 11.15 LSB` down to `0.46 / 2.56 LSB` (`B05`).",
        "2. **Best Peak ENOB (`B10`):** `LR=0.055, L2=1920, Mom=0.90, K=4, M3=0.5x` achieved **`FRZ = 7.290 bit-ms` (`+2.681 bit-ms` lift over `OFF = 4.608`)**, outperforming `K=2` (`B08`) in both ENOB (`+0.110 bit-ms`) and stability (`-25%` lower `M8` oscillation).",
        "3. **Best Quiet / Unclamped Operating Point (`B11`):** `LR=0.035, L2=960, Mom=0.50, K=4, M3=0.5x` achieved **`FRZ = 6.817 bit-ms` (`+2.243 bit-ms` lift)** with ultra-low oscillation (`M3 std = 0.13`, `M8 std = 0.66 LSB`) and `M8 max = 61 LSB` (never touching the `±90 LSB` rail).",
        "4. **Critical Layer-1 `M(3)` Polarity Clue (`10/10` Warm Blocks Have `Δ(M3) < 0`):** Every single thermally equilibrated block (`B02..B11`) improved when `M(3)` was reset to Center (`M3C > FRZ`, `Δ(M3) = -0.038` to `-0.271 bit-ms`), even with `0.04 LSB` oscillation and `0 LSB` Refclk drift. Furthermore, allowing `M(3)` to move more (`B03`, `L2=960`) produced the largest degradation (`-0.271 bit-ms`). This strongly points to a **sign inversion in the Layer-1 `dx8 -> grad_m3` chain rule** (e.g., inverting polarity of Sigmoid 4 / `W8` path into `ADC_49`), causing `M(3)` to step *uphill* instead of downhill.",
        "",
        "## 3. Figures",
        "",
        f"![2-Hour ENOB Timeline](../temporal_5strata/reports_2h_sweep_60pct_r27/fig1_2h_enob_timeline.png)",
        f"![Block ENOB and Delta M3](../temporal_5strata/reports_2h_sweep_60pct_r27/fig2_block_enob_and_delta_m3.png)",
        f"![Oscillation Comparison](../temporal_5strata/reports_2h_sweep_60pct_r27/fig3_oscillation_comparison.png)",
        f"![Weight Envelopes](../temporal_5strata/reports_2h_sweep_60pct_r27/fig4_weight_envelopes_2h.png)",
    ]
    MD_PATH.write_text("\n".join(md_lines) + "\n")
    print(f"[+] Generated 4 figures in {OUT_DIR}, Markdown {MD_PATH}, and PDF {PDF_PATH}")


if __name__ == "__main__":
    main()
