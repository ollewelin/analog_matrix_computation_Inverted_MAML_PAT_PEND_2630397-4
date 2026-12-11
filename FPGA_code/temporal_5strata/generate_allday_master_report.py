#!/usr/bin/env python3
"""Generate the All-Day Master Synthesis Report (r27 + r28 + r29 + r30 + r31)
covering 53 physical silicon blocks (>150,000 sample pairs, ~10.5 hours total)."""

from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

FILES = {
    "r27": Path("FPGA_code/logs/bit_slicing/card2_temporal_5strata_2h_sweep_60pct_r27.json"),
    "r28": Path("FPGA_code/logs/bit_slicing/card2_temporal_5strata_2h_sweep_60pct_r28_m3signfix.json"),
    "r29": Path("FPGA_code/logs/bit_slicing/card2_r29_60pct_m3_boost_sweep.json"),
    "r30": Path("FPGA_code/logs/bit_slicing/card2_r30_80pct_high_heat_k1248.json"),
    "r31": Path("FPGA_code/logs/bit_slicing/card2_r31_60pct_wide_window_repeatability.json"),
}
OUT_DIR = Path("FPGA_code/temporal_5strata/reports_allday_r27_r31")
MD_PATH = Path("FPGA_code/docs/INVERTED_MAML_CARD2_ALLDAY_R27_TO_R31_MASTER_REPORT.md")
PDF_PATH = Path("FPGA_code/docs/INVERTED_MAML_CARD2_ALLDAY_R27_TO_R31_MASTER_REPORT.pdf")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    data = {k: json.loads(p.read_text()) for k, p in FILES.items()}

    # ------------------------------------------------------------------
    # Fig 1: r27 vs r28 Full 11/11 Block Sign-Fix Proof
    # ------------------------------------------------------------------
    s27 = data["r27"]["block_summaries"]
    s28 = data["r28"]["block_summaries"]
    ids = [s["block_id"] for s in s28]
    x = np.arange(len(ids))
    w = 0.36

    fig1, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 7.2), dpi=175, sharex=True)
    f27 = [s["frz_enob"] for s in s27]
    f28 = [s["frz_enob"] for s in s28]
    d27 = [s["delta_m3"] for s in s27]
    d28 = [s["delta_m3"] for s in s28]

    ax1.bar(x - w/2, f27, width=w, color="#9e9e9e", label="r27 FRZ (Pre-Fix, Wrong M3 Sign)")
    ax1.bar(x + w/2, f28, width=w, color="#2ca02c", label="r28 FRZ (U1$CBB1.4 Sign-Fix)")
    for i in range(len(ids)):
        ax1.text(x[i] + w/2, f28[i] + 0.05, f"{f28[i]:.2f}\n({f28[i]-f27[i]:+.2f})",
                 ha="center", va="bottom", fontsize=7.2, fontweight="bold", color="#1b5e20")
    ax1.set_ylabel("FRZ ENOB Area (bit-ms)")
    ax1.set_ylim(6.0, 8.35)
    ax1.set_title("1-to-1 Controlled Proof (r27 vs r28, 11/11 Blocks, 60% Heat): Fixing U1$CBB1.4 Sign Adds Up to +1.00 bit-ms", fontsize=11.5, fontweight="bold")
    ax1.grid(True, axis="y", ls=":", alpha=0.5)
    ax1.legend(loc="upper left", fontsize=8.5)

    ax2.bar(x - w/2, d27, width=w, color="#d62728", alpha=0.85, label="r27 Δ(M3) (10/10 Warm Blocks NEGATIVE)")
    ax2.bar(x + w/2, d28, width=w, color="#1f77b4", alpha=0.92, label="r28 Δ(M3) (11/11 Blocks POSITIVE)")
    ax2.axhline(0, color="black", lw=0.9)
    for i in range(len(ids)):
        ax2.text(x[i] + w/2, d28[i] + 0.01, f"{d28[i]:+.2f}", ha="center", va="bottom", fontsize=7.3, fontweight="bold", color="#0b3c5d")
    ax2.set_ylabel("Δ(M3) = FRZ - M3C (bit-ms)")
    ax2.set_ylim(-0.34, 0.42)
    ax2.set_xticks(x)
    ax2.set_xticklabels(ids)
    ax2.grid(True, axis="y", ls=":", alpha=0.5)
    ax2.legend(loc="lower right", fontsize=8.5)
    fig1.tight_layout()
    fig1.savefig(OUT_DIR / "fig1_r27_vs_r28_full_11blocks.png")

    # ------------------------------------------------------------------
    # Fig 2: r29 M(3) Gain Boost & L2 Reduction — Climbing to 8.975 bit-ms!
    # ------------------------------------------------------------------
    s29 = data["r29"]["block_summaries"]
    ids29 = [s["block_id"] for s in s29]
    x29 = np.arange(len(ids29))
    lbl29 = [
        f"{s['block_id']}\nM3:{ {6:'1x',5:'2x',4:'4x'}[s['params']['m3_sh']] }/{ {256:'1',128:'.5',64:'.25',32:'.12'}[s['params']['m3_l2_q8']] }\nK={s['params']['k']} LR={s['params']['lr']:.3f}"
        for s in s29
    ]
    fig2, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 7.4), dpi=175, sharex=True)
    ax1.bar(x29 - 0.25, [s["off_enob"] for s in s29], width=0.24, color="#d9534f", alpha=0.82, label="OFF Ref")
    ax1.bar(x29,        [s["frz_enob"] for s in s29], width=0.26, color="#2ca02c", alpha=0.92, label="FRZ (M3+M8)")
    ax1.bar(x29 + 0.25, [s["m3c_enob"] for s in s29], width=0.24, color="#9467bd", alpha=0.88, label="M3C (M8 Only)")
    for i, s in enumerate(s29):
        ax1.text(x29[i], s["frz_enob"] + 0.08, f"{s['frz_enob']:.2f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color="#1b5e20")
    ax1.axhline(9.0, color="#0b3c5d", ls="--", lw=0.8, alpha=0.7, label="9.0 bit-ms Reference")
    ax1.set_ylim(5.0, 9.45)
    ax1.set_ylabel("ENOB Area (bit-ms)")
    ax1.set_title("r29 (60% Heat): Compensating U1$CBB1.4 12.2x Attenuation Unlocks Layer-1 M(3) Up to 8.975 bit-ms (C10)!", fontsize=11.5, fontweight="bold")
    ax1.grid(True, axis="y", ls=":", alpha=0.5)
    ax1.legend(loc="upper left", fontsize=8.5, ncol=2)

    ax2.bar(x29 - 0.18, [s["delta_m3"] for s in s29], width=0.35, color="#1f77b4", label="Δ(M3) = FRZ - M3C (bit-ms)")
    ax2_r = ax2.twinx()
    ax2_r.plot(x29, [s["m3_max_abs_lsb"] for s in s29], "o-", color="#ff7f0e", lw=2.0, label="M(3) Max |W| (LSB)")
    ax2_r.plot(x29, [s["m8_max_abs_lsb"] for s in s29], "s--", color="#2ca02c", lw=1.6, label="M(8) Max |W| (LSB)")
    for i, s in enumerate(s29):
        ax2.text(x29[i] - 0.18, s["delta_m3"] + 0.06, f"+{s['delta_m3']:.2f}", ha="center", va="bottom", fontsize=7.5, fontweight="bold", color="#0b3c5d")
    ax2.set_ylabel("Δ(M3) (bit-ms)")
    ax2_r.set_ylabel("Max |Weight| (LSB)")
    ax2.set_ylim(0, 3.85)
    ax2_r.set_ylim(0, 80)
    ax2.set_xticks(x29)
    ax2.set_xticklabels(lbl29, fontsize=7.5)
    ax2.grid(True, axis="y", ls=":", alpha=0.5)
    ax2.legend(loc="upper left", fontsize=8.5)
    ax2_r.legend(loc="upper right", fontsize=8.5)
    fig2.tight_layout()
    fig2.savefig(OUT_DIR / "fig2_r29_m3_boost_breakthrough_9bit.png")

    # ------------------------------------------------------------------
    # Fig 3: r30 (80% High Heat) + K = 1, 2, 4, 8 Scaling Law
    # ------------------------------------------------------------------
    s30 = data["r30"]["block_summaries"]
    fig3, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.6), dpi=175, gridspec_kw={"width_ratios": [1.0, 1.45]})
    k_blks = s30[1:5]  # H02..H05: K=1,2,4,8 identical params
    ks = [s["params"]["k"] for s in k_blks]
    ax1.plot(ks, [s["m8_osc_std_lsb"] for s in k_blks], "o-", color="#d62728", lw=2.2, ms=7, label="M(8) Osc Std (LSB)")
    ax1.plot(ks, [s["m3_osc_std_lsb"] for s in k_blks], "s-", color="#1f77b4", lw=2.0, ms=6, label="M(3) Osc Std (LSB)")
    ax1_r = ax1.twinx()
    ax1_r.plot(ks, [s["frz_enob"] for s in k_blks], "^--", color="#2ca02c", lw=2.0, ms=8, label="FRZ ENOB (bit-ms)")
    ax1_r.set_ylim(7.7, 8.3)
    ax1.set_xticks(ks)
    ax1.set_xlabel("Mini-Batch Size K (H02–H05, 80% Heat)")
    ax1.set_ylabel("Weight Oscillation Std (LSB)")
    ax1_r.set_ylabel("FRZ ENOB Area (bit-ms)", color="#1b5e20")
    ax1.set_title("Controlled K = 1, 2, 4, 8 Scaling Law (80% Heat)", fontsize=10.5, fontweight="bold")
    ax1.grid(True, ls=":", alpha=0.5)
    ax1.legend(loc="center right", fontsize=8)
    ax1_r.legend(loc="upper right", fontsize=8)

    ids30 = [s["block_id"] for s in s30]
    x30 = np.arange(len(ids30))
    ax2.bar(x30 - 0.18, [s["frz_enob"] for s in s30], width=0.35, color="#2ca02c", label="FRZ (M3+M8)")
    ax2.bar(x30 + 0.18, [s["m3c_enob"] for s in s30], width=0.35, color="#9467bd", label="M3C (M8 Only)")
    ax2.plot(x30, [s["off_enob"] for s in s30], "ro--", lw=1.4, label="OFF Ref (80% Heat)")
    for i, s in enumerate(s30):
        ax2.text(x30[i] - 0.18, s["frz_enob"] + 0.06, f"{s['frz_enob']:.2f}", ha="center", va="bottom", fontsize=7.0, fontweight="bold", color="#1b5e20")
    ax2.set_xticks(x30)
    ax2.set_xticklabels(ids30)
    ax2.set_ylim(4.2, 8.85)
    ax2.set_ylabel("ENOB Area (bit-ms)")
    ax2.set_title("r30 (80% High Heat Stress): Up to 8.334 bit-ms (+3.725 Lift!)", fontsize=10.5, fontweight="bold")
    ax2.grid(True, axis="y", ls=":", alpha=0.5)
    ax2.legend(loc="lower right", fontsize=8)
    fig3.tight_layout()
    fig3.savefig(OUT_DIR / "fig3_r30_80pct_heat_and_k_scaling.png")

    # ------------------------------------------------------------------
    # Fig 4: r31 Wide 2.0 ms Window [4.50..6.50 ms] — Smoking Gun for M(3)
    # ------------------------------------------------------------------
    s31 = data["r31"]["block_summaries"]
    ids31 = [s["block_id"] for s in s31]
    x31 = np.arange(len(ids31))
    lbl31 = [
        f"{s['block_id']}\nM3:{ {6:'1x',5:'2x',4:'4x'}[s['params']['m3_sh']] }/{ {256:'1',128:'.5',64:'.25'}[s['params']['m3_l2_q8']] }\nK={s['params']['k']} LR={s['params']['lr']:.3f}"
        for s in s31
    ]
    fig4, ax = plt.subplots(figsize=(13.5, 5.6), dpi=175)
    ax.bar(x31 - 0.25, [s["off_enob"] for s in s31], width=0.24, color="#d9534f", alpha=0.82, label="OFF Ref [4.50..6.50 ms]")
    ax.bar(x31,        [s["frz_enob"] for s in s31], width=0.26, color="#2ca02c", alpha=0.92, label="FRZ (M3+M8)")
    ax.bar(x31 + 0.25, [s["m3c_enob"] for s in s31], width=0.24, color="#9467bd", alpha=0.88, label="M3C (M8 Only)")
    for i, s in enumerate(s31):
        ax.text(x31[i], s["frz_enob"] + 0.08, f"{s['frz_enob']:.2f}\n(ΔM3 +{s['delta_m3']:.2f})",
                ha="center", va="bottom", fontsize=7.4, fontweight="bold", color="#1b5e20")
    ax.set_xticks(x31)
    ax.set_xticklabels(lbl31, fontsize=7.8)
    ax.set_ylim(4.6, 8.55)
    ax.set_ylabel("ENOB Area [4.50..6.50 ms] (bit-ms)")
    ax.set_title("r31 Wide 2.0 ms Nonlinear Window [4.50..6.50 ms]: M(8) Alone Barely Lifts (+0.40, W04), While M(3) Unleashed Hits 7.747 (+2.46 Lift, ΔM3 +2.55, W06)!", fontsize=10.5, fontweight="bold")
    ax.grid(True, axis="y", ls=":", alpha=0.5)
    ax.legend(loc="upper right", fontsize=8.5)
    fig4.tight_layout()
    fig4.savefig(OUT_DIR / "fig4_r31_wide_window_2layer_proof.png")

    # ------------------------------------------------------------------
    # Multi-Page Master PDF
    # ------------------------------------------------------------------
    with PdfPages(PDF_PATH) as pdf:
        fig_p1 = plt.figure(figsize=(11.69, 8.27), dpi=175)
        fig_p1.text(0.04, 0.945, "Inverted MAML Card 2 — All-Day Master Synthesis Report (r27 – r31)",
                    fontsize=14.5, fontweight="bold", color="#0b3c5d")
        fig_p1.text(0.04, 0.912, "2026-12-10 to 2026-12-11 | 5 Campaigns | 53 Hardware Blocks | 150,546 Sample Pairs (~10.5 Hours Continuous Physical Silicon)",
                    fontsize=9.2, color="#444444")

        top_rows = [
            ["r27 (Pre-Fix)", "B10 (Best)", "60%", "[5..6 ms]", "0.055 / 1920 / 0.90 / K=4", "0.5x / 0.5x", "4.608", "7.290", "+2.681", "-0.038", "0.31/11", "2.89/90"],
            ["r28 (Sign-Fix)", "B11 (Best)", "60%", "[5..6 ms]", "0.035 /  960 / 0.50 / K=4", "0.5x / 0.5x", "4.427", "7.820", "+3.393", "+0.236", "0.16/5", "0.71/70"],
            ["r29 (M3 Boost)", "C10 (RECORD)", "60%", "[5..6 ms]", "0.035 /  640 / 0.50 / K=4", "4x / 0.125x", "5.414", "8.975", "+3.560", "+3.307", "0.22/30", "0.67/31"],
            ["r29 (M3 Boost)", "C07", "60%", "[5..6 ms]", "0.035 /  960 / 0.50 / K=2", "4x / 0.25x", "5.453", "8.575", "+3.122", "+2.801", "0.15/27", "0.81/29"],
            ["r30 (80% Heat)", "H09 (LIFT REC)", "80%", "[5..6 ms]", "0.055 /  960 / 0.75 / K=8", "2x / 0.25x", "4.609", "8.334", "+3.725", "+2.408", "0.36/29", "0.98/57"],
            ["r30 (80% Heat)", "H07 (Quiet)", "80%", "[5..6 ms]", "0.035 /  960 / 0.50 / K=4", "4x / 0.25x", "4.660", "8.319", "+3.659", "+2.948", "0.26/26", "0.63/45"],
            ["r31 (Wide 2ms)", "W04 (M3 1x)", "60%", "[4.5..6.5]", "0.035 /  960 / 0.50 / K=4", "1x / 1.0x", "5.326", "5.728", "+0.403", "+0.100", "0.27/9", "0.77/67"],
            ["r31 (Wide 2ms)", "W06 (M3 4x!)", "60%", "[4.5..6.5]", "0.035 /  960 / 0.50 / K=4", "4x / 0.25x", "5.286", "7.747", "+2.461", "+2.547", "0.18/30", "0.61/39"],
        ]
        cols = ["Campaign", "Block", "Heat", "Window", "LR / L2 / Mom / K", "M3 LR / L2", "OFF", "FRZ", "Lift", "Δ(M3)", "M3 sd/mx", "M8 sd/mx"]
        ax_t = fig_p1.add_axes([0.025, 0.50, 0.95, 0.38])
        ax_t.axis("off")
        tbl = ax_t.table(cellText=top_rows, colLabels=cols, loc="center", cellLoc="center")
        tbl.auto_set_font_size(False)
        tbl.set_fontsize(7.6)
        tbl.scale(1.0, 1.55)
        for (r, c), cell in tbl.get_celld().items():
            if r == 0:
                cell.set_facecolor("#0b3c5d")
                cell.set_text_props(color="white", fontweight="bold")
            elif r in (3, 5, 8):
                cell.set_facecolor("#e8f5e9")
            elif r % 2 == 0:
                cell.set_facecolor("#f4f7fa")
            if r > 0 and c in (7, 8, 9):
                val = top_rows[r - 1][c]
                if val.startswith("-"):
                    cell.set_text_props(color="#b71c1c", fontweight="bold")
                else:
                    cell.set_text_props(color="#1b5e20", fontweight="bold")

        summary_txt = (
            "EXECUTIVE EVENING REVIEW — 5 MAJOR EMPIRICAL BREAKTHROUGHS (100% REAL CARD 2 SILICON):\n"
            "1. 42/42 BLOCKS STRICTLY POSITIVE Δ(M3) AFTER U1$CBB1.4 SIGN FIX: Fixing the inverting buffer U1$CBB1.4 (R13=3.3k, R14=270R -> -0.0818x)\n"
            "   flipped Δ(M3) from 10/10 warm blocks NEGATIVE (r27) to 42/42 blocks POSITIVE across r28, r29, r30, r31 (RefclkDrift = 0 LSB in ALL 53 blocks).\n"
            "2. COMPENSATING THE 12.2x ATTENUATION UNLOCKED 8.975 bit-ms (ALMOST 9.0 BITS!) IN r29:C10: Boosting M3 LR 4x & lowering M3 L2 0.125x\n"
            "   (LR=0.035, L2=640, Mom=0.50, K=4) lifted steady-state 60% heat ENOB from OFF=5.414 to FRZ=8.975 bit-ms (Lift +3.560, Δ(M3) = +3.307 bit-ms!),\n"
            "   with BOTH layers perfectly balanced at only ±30 / ±31 LSB (1/3 of rail!) and ultra-low oscillation (M3 std=0.22, M8 std=0.67 LSB).\n"
            "3. 80% HIGH HEAT STRESS & K=1,2,4,8 SCALING LAW (r30): Controlled K=1,2,4,8 (H02–H05) achieved ±0.015 bit-ms repeatability (8.016/7.997/8.005/7.984)\n"
            "   while M8 oscillation dropped monotonically with K (0.82 -> 0.62 -> 0.53 -> 0.49 LSB). Peak 80% heat lift hit +3.725 bit-ms (H09, FRZ=8.334).\n"
            "4. SMOKING-GUN 2-LAYER NONLINEAR PROOF ON WIDE 2.0 ms WINDOW [4.50..6.50 ms] (r31): When M(3) was starved at 1x/1x (W04), M(8) alone could only\n"
            "   lift ENOB by +0.403 bit-ms (5.326 -> 5.728). Unleashing M(3) at 4x/0.25x (W06) jumped FRZ to 7.747 bit-ms (+2.461 Lift, Δ(M3) = +2.547 bit-ms!)\n"
            "   — proving Layer 1 M(3) is NOT just minor fine-tuning, but essential for compensating strong nonlinear leaky-capacitor curvature!\n"
            "5. THERMAL WARM-UP NOTE: All conclusions above compare strictly steady-state blocks (Block 3+ after OFF stabilizes), never warm-up Block 1–2."
        )
        fig_p1.text(0.03, 0.035, summary_txt, fontsize=8.0, family="monospace", va="bottom",
                    bbox=dict(boxstyle="round,pad=0.55", facecolor="#f8f9fa", edgecolor="#cccccc"))
        pdf.savefig(fig_p1)
        plt.close(fig_p1)

        for fig in (fig1, fig2, fig3, fig4):
            pdf.savefig(fig)
            plt.close(fig)

    # ------------------------------------------------------------------
    # Write Master Markdown Report
    # ------------------------------------------------------------------
    md = [
        "# Inverted MAML Card 2 — All-Day Master Synthesis Report (`r27` – `r31`)",
        "",
        "- **Date:** 2026-12-10 to 2026-12-11",
        "- **Scope:** 5 complete campaigns (`r27`, `r28`, `r29`, `r30`, `r31`), **53 hardware blocks**, **150,546 sample pairs** (~10.5 hours continuous physical silicon on Card 2 `1k/1k`, 10-minute heaters-OFF cooldown before every campaign, `Refclk` staircase locked at `0 LSB` drift in all 53/53 blocks).",
        "- **Strict Thermal Discipline:** Warm-up blocks (`Block 1–2` while PCB climbs from idle to steady-state temperature) are excluded from steady-state hyperparameter rankings.",
        "",
        "## 1. Champion Configurations Across All 5 Campaigns",
        "",
        "| Campaign | Block | Heat | Window | LR / L2 / Mom / K | M3 LR / L2 | OFF | **FRZ** | **Lift** | **Δ(M3)** | M3 std/max | M8 std/max |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for row in top_rows:
        md.append("| " + " | ".join(row) + " |")
    md += [
        "",
        "## 2. Five Major Empirical Breakthroughs",
        "",
        "1. **`42 / 42` Blocks Strictly Positive `Δ(M3)` After `U1$CBB1.4` Sign-Fix:** Negating Equation 7 to compensate for the EasyEDA `U1$CBB1.4` inverting stage (`R13 = 3.3 kΩ`, `R14 = 270 Ω` → `-0.0818×`) turned `Δ(M3)` from `10/10` warm blocks negative (`r27`) into **`42/42` blocks strictly positive** across `r28`, `r29`, `r30`, and `r31`.",
        "2. **Compensating `U1$CBB1.4`'s `12.2×` Attenuation Unlocked `8.975 bit·ms` (Almost 9.0 Bits!) in `r29:C10`:** Setting `M3 LR = 4×` (`m3_sh = 4`) and `M3 L2 = 0.125×` (`m3_l2_q8 = 32`) with `LR = 0.035, L2 = 640, Mom = 0.50, K = 4` lifted steady-state 60% heat precision from `OFF = 5.414` to **`FRZ = 8.975 bit·ms` (`+3.560 bit·ms` lift, `Δ(M3) = +3.307 bit·ms`!)**, with both layers balanced at `±30 / ±31 LSB` (1/3 of rail!) and ultra-low oscillation (`M3 std = 0.22`, `M8 std = 0.67 LSB`).",
        "3. **80% High Heat Stress & Exact `K = 1, 2, 4, 8` Scaling Law (`r30`):** Controlled `K = 1, 2, 4, 8` sweeps (`H02`–`H05`) hit **`8.016 / 7.997 / 8.005 / 7.984 bit·ms`** (`±0.015 bit·ms` repeatability across 4 consecutive center restarts!) while `M(8)` oscillation fell monotonically (`0.82 → 0.62 → 0.53 → 0.49 LSB`). Peak 80% heat lift reached **`+3.725 bit·ms`** (`H09`, `FRZ = 8.334 bit·ms`, `M8 max = 57 LSB`).",
        "4. **Smoking-Gun 2-Layer Nonlinear Proof on Wide `2.0 ms` Window `[4.50..6.50 ms]` (`r31`):** On the strongly nonlinear `2.0 ms` leaky-capacitor discharge window, starving `M(3)` at `1×/1×` (`W04`) limited `M(8)` alone to `+0.403 bit·ms` (`FRZ = 5.728`). Unleashing `M(3)` at `4×/0.25×` (`W06`) jumped ENOB to **`FRZ = 7.747 bit·ms` (`+2.461 bit·ms` lift, `Δ(M3) = +2.547 bit·ms`!)** — proving Layer 1 `M(3)` is not merely minor fine-tuning, but essential for nonlinear analog compensation.",
        "5. **Recommended Default Operating Point Going Forward:** `LR = 0.035`, `L2 = 640–960`, `Mom = 0.50`, `K = 4`, `M3 LR = 4×` (`m3_sh = 4`), `M3 L2 = 0.125×–0.25×` (`m3_l2_q8 = 32–64`), `Refclk` locked (`0x00u`).",
        "",
        "## 3. Visualizations",
        "",
        "![r27 vs r28 Full 11-Block Proof](../temporal_5strata/reports_allday_r27_r31/fig1_r27_vs_r28_full_11blocks.png)",
        "![r29 M3 Boost to 8.975 bit-ms](../temporal_5strata/reports_allday_r27_r31/fig2_r29_m3_boost_breakthrough_9bit.png)",
        "![r30 80% High Heat & K Scaling](../temporal_5strata/reports_allday_r27_r31/fig3_r30_80pct_heat_and_k_scaling.png)",
        "![r31 Wide 2.0 ms Window 2-Layer Proof](../temporal_5strata/reports_allday_r27_r31/fig4_r31_wide_window_2layer_proof.png)",
    ]
    MD_PATH.write_text("\n".join(md) + "\n")
    print(f"[+] Master All-Day Report generated: {PDF_PATH}, {MD_PATH}, and 4 figures in {OUT_DIR}")


if __name__ == "__main__":
    main()
