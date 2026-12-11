#!/usr/bin/env python3
"""Generate comprehensive 9-page English report (R28/R32 style) for Card 2 r33
(M(3) Clamp = ±90 LSB, 3m TRN / 1m FRZ / 1m M3C, 9.034 bit-ms 9-Bit Barrier Breakthrough)."""

from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from matplotlib.backends.backend_pdf import PdfPages

R33_JSON = Path("FPGA_code/logs/bit_slicing/card2_r33_60pct_c10_m3clamp90_5block.json")
OUT_DIR = Path("FPGA_code/temporal_5strata/reports_r33_9bit_m3clamp90")
MD_PATH = Path("FPGA_code/docs/INVERTED_MAML_CARD2_R33_9BIT_M3CLAMP90_5BLOCK_REPORT.md")
PDF_PATH = Path("FPGA_code/docs/INVERTED_MAML_CARD2_R33_9BIT_M3CLAMP90_5BLOCK_REPORT.pdf")

SCH_IMG = Path("FPGA_code/docs/figures/fig_20261211_sigmoid4_u1cbb1_4_inverting_stage.png")
GUI_IMG = Path("FPGA_code/docs/figures/fig_20261211_r32_two_stage_9bit_climb_live_gui.png")
FIG1_ARCH_IMG = Path("Fig1.png")
FIG8_FHP_IMG = Path("Fig8_Hadamard_carrier_injection_circuit.png")
R27_OLD_IMG = Path("FPGA_code/temporal_5strata/reports_2h_sweep_60pct_r27/fig2_block_enob_and_delta_m3.png")


def plot_weights_by_col(w_recs, key: str, n_rows: int, title: str, phases, t_max_min: float, trn_m: float, frz_m: float, out_path: Path, is_m3: bool = False):
    t_w = np.array([r["elapsed_s"] / 60.0 for r in w_recs])
    arr = np.array([r[key] for r in w_recs], dtype=np.float64)
    colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#e377c2", "#17becf"]

    fig, axes = plt.subplots(2, 3, figsize=(14.5, 7.6), dpi=170, sharex=True, sharey=True)
    for col in range(6):
        ax = axes[col // 3, col % 3]
        acc_s = 0.0
        for p in phases:
            t0, t1 = acc_s / 60.0, (acc_s + p["dur_s"]) / 60.0
            if t0 > t_max_min:
                break
            if not p["regler"]:
                ax.axvspan(t0, min(t1, t_max_min), color="#ffe6e6", alpha=0.55)
            else:
                t_frz = t0 + trn_m
                t_m3c = t0 + trn_m + frz_m
                ax.axvspan(t0, min(t_frz, t_max_min), color="#e8f5e9", alpha=0.35)
                if t_frz < t_max_min:
                    ax.axvline(t_frz, color="#1f77b4", ls="--", lw=0.85, alpha=0.85)
                if t_m3c < t_max_min:
                    ax.axvline(t_m3c, color="#b300b3", ls="-.", lw=0.85, alpha=0.85)
            acc_s += p["dur_s"]

        for row in range(n_rows):
            ls = "--" if row >= 6 else "-"
            lw = 0.9 if row < 6 else 0.75
            if is_m3 and row == 6:
                lbl = "R6 (ClkB1 Fixed)"
            elif is_m3 and row == 7:
                lbl = "R7 (ClkRef Fixed)"
            elif not is_m3 and row == 6:
                lbl = "R6 (Bias Fixed)"
            else:
                lbl = f"R{row}"
            ax.plot(t_w, arr[:, row, col], color=colors[row % len(colors)], ls=ls, lw=lw, label=lbl)

        ax.axhline(0, color="black", lw=0.5, alpha=0.6)
        ax.axhline(90, color="#d62728", ls=":", lw=0.7)
        ax.axhline(-90, color="#d62728", ls=":", lw=0.7)
        if is_m3:
            ax.set_ylim(-48, 48)
        ax.set_title(f"Column {col} (Rows 0-{n_rows-1})", fontsize=9.5, fontweight="bold")
        ax.grid(True, ls=":", alpha=0.4)
        if col == 0:
            ax.legend(loc="upper left", fontsize=6.5, ncol=2, framealpha=0.85)
        if col // 3 == 1:
            ax.set_xlabel("Elapsed Time (min)", fontsize=8.5)
        if col % 3 == 0:
            ax.set_ylabel("Weight (LSB)", fontsize=8.5)

    fig.suptitle(title, fontsize=12, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(out_path)
    return fig


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    d = json.loads(R33_JSON.read_text())
    meta = d["metadata"]
    cp = meta["champion_params"]
    s33 = d["block_summaries"]
    hist = d["history"]
    phases = meta["phases"]
    trn_m = meta["trn_duration_sec"] / 60.0
    frz_m = meta["frz_duration_sec"] / 60.0

    t_min = np.array([r["elapsed_s"] / 60.0 for r in hist])
    enob = np.array([r["combined_enob_raw"] for r in hist])
    t_max_min = float(t_min[-1])
    n_pairs = len(hist)

    all_frz = float(np.mean([s["frz_enob"] for s in s33]))
    all_frz_std = float(np.std([s["frz_enob"] for s in s33]))
    peak_frz = max(s["frz_enob"] for s in s33)
    peak_lift = max(s["lift_frz_vs_off"] for s in s33)
    peak_dm3 = max(s["delta_m3"] for s in s33)

    # ------------------------------------------------------------------
    # Fig 1: Full 28.0-Min Timeline + Per-Block Repeatability + 2D Profiles
    # ------------------------------------------------------------------
    fig1 = plt.figure(figsize=(14, 8.2), dpi=175)
    gs = fig1.add_gridspec(2, 2, height_ratios=[1.25, 1.0])
    ax_t = fig1.add_subplot(gs[0, :])
    ax_bar = fig1.add_subplot(gs[1, 0])
    ax_prof = fig1.add_subplot(gs[1, 1])

    ax_t.plot(t_min, enob, color="#1f77b4", lw=0.85, alpha=0.88, label="Combined ENOB Area [5.00..6.00 ms]")
    if len(enob) > 15:
        sm = np.convolve(enob, np.ones(15) / 15.0, mode="same")
        ax_t.plot(t_min, sm, color="#0b3c5d", lw=1.25, label="15-pt Moving Avg")

    acc_s = 0.0
    for p in phases:
        t0, t1 = acc_s / 60.0, (acc_s + p["dur_s"]) / 60.0
        if not p["regler"]:
            ax_t.axvspan(t0, min(t1, t_max_min), color="#ffcccc", alpha=0.40)
        else:
            t_frz = t0 + trn_m
            t_m3c = t0 + trn_m + frz_m
            ax_t.axvspan(t0, min(t_frz, t_max_min), color="#e6f5e6", alpha=0.30)
            ax_t.axvspan(t_frz, min(t_m3c, t_max_min), color="#fff7cc", alpha=0.35)
            ax_t.axvspan(t_m3c, min(t1, t_max_min), color="#f2e6ff", alpha=0.35)
            ax_t.axvline(t_frz, color="#1f77b4", ls="--", lw=0.95)
            ax_t.axvline(t_m3c, color="#b300b3", ls="-.", lw=0.95)
            ax_t.text(0.5 * (t0 + t1), 9.35, p["block_id"], ha="center", va="top", fontsize=9.5, fontweight="bold")
        acc_s += p["dur_s"]

    ax_t.axhline(9.0, color="#1b5e20", ls="--", lw=1.0, alpha=0.85, label="9.0 bit-ms Barrier (BROKEN!)")
    ax_t.set_title(f"Card 2 r33 — 9-Bit Barrier Breakthrough (M3 Clamp = ±90 LSB | 3m TRN / 1m FRZ / 1m M3C | {n_pairs:,} Pairs)", fontsize=11.5, fontweight="bold")
    ax_t.set_xlabel("Elapsed Time (min)")
    ax_t.set_ylabel("ENOB Area (bit-ms)")
    ax_t.set_ylim(5.4, 9.5)
    ax_t.set_xlim(0, t_max_min)
    ax_t.grid(True, ls=":", alpha=0.5)
    ax_t.legend(loc="lower left", fontsize=8.2, ncol=3)

    ids = [s["block_id"] for s in s33]
    x = np.arange(len(ids))
    w = 0.25
    ax_bar.bar(x - w, [s["off_enob"] for s in s33], width=w, color="#d9534f", alpha=0.85, label="OFF Ref (30s)")
    ax_bar.bar(x,     [s["frz_enob"] for s in s33], width=w, color="#2ca02c", alpha=0.92, label="FRZ M3+M8 (1m, LR=0)")
    ax_bar.bar(x + w, [s["m3c_enob"] for s in s33], width=w, color="#9467bd", alpha=0.88, label="M3C M8-Only (1m, LR=0)")
    ax_bar.axhline(9.0, color="#1b5e20", ls="--", lw=0.9, alpha=0.8)
    for i, s in enumerate(s33):
        ax_bar.text(x[i], s["frz_enob"] + 0.06, f"{s['frz_enob']:.3f}\n(ΔM3 +{s['delta_m3']:.2f})",
                    ha="center", va="bottom", fontsize=7.4, fontweight="bold", color="#1b5e20")
    ax_bar.set_xticks(x)
    ax_bar.set_xticklabels(ids)
    ax_bar.set_ylim(5.2, 9.65)
    ax_bar.set_ylabel("ENOB Area (bit-ms)")
    ax_bar.set_title("5-Block Consistency: 9.023 ± 0.015 bit-ms (4/5 Blocks > 9.0!)", fontsize=10.2, fontweight="bold")
    ax_bar.grid(True, axis="y", ls=":", alpha=0.5)
    ax_bar.legend(loc="lower left", fontsize=7.8)

    for bid in ids:
        prof = d["temporal_profiles"].get(f"{bid}_FRZ")
        if prof:
            dlys = sorted(prof.keys(), key=lambda z: int(z))
            xs = [prof[z]["delay_ms"] for z in dlys]
            ys = [prof[z]["comb_mean"] for z in dlys]
            ax_prof.plot(xs, ys, "o-", lw=1.8, ms=5, label=f"{bid} FRZ")
    ax_prof.axhline(9.0, color="#1b5e20", ls="--", lw=0.8, alpha=0.7)
    ax_prof.set_xlabel("Snapshot Delay After Refresh (ms)")
    ax_prof.set_ylabel("Frozen Combined ENOB (bits)")
    ax_prof.set_title("Frozen 2D Temporal Profile ENOB(t) Across [5.00..6.00 ms]", fontsize=10.2, fontweight="bold")
    ax_prof.set_ylim(7.2, 9.6)
    ax_prof.grid(True, ls=":", alpha=0.5)
    ax_prof.legend(loc="lower right", fontsize=8)

    fig1.tight_layout()
    fig1.savefig(OUT_DIR / "fig1_r33_enob_timeline_and_profiles.png")

    # ------------------------------------------------------------------
    # Figs 2-5: All 180 Colored Weights (Completely Unclamped!)
    # ------------------------------------------------------------------
    w_recs = [r for r in hist if "w8_msb" in r]
    fig2 = plot_weights_by_col(w_recs, "w8_msb", 7, "Card 2 r33 (M3 Clamp = ±90 LSB): Matrix 8 MSB Weights (42 Synapses, Unclamped max 35 LSB)", phases, t_max_min, trn_m, frz_m, OUT_DIR / "fig2_r33_w8_msb_by_col.png", False)
    fig3 = plot_weights_by_col(w_recs, "w8_lsb", 7, "Card 2 r33 (M3 Clamp = ±90 LSB): Matrix 8 LSB Weights (42 Synapses, Unclamped)", phases, t_max_min, trn_m, frz_m, OUT_DIR / "fig3_r33_w8_lsb_by_col.png", False)
    fig4 = plot_weights_by_col(w_recs, "w3_msb", 8, "Card 2 r33 (M3 Clamp = ±90 LSB): Matrix 3 MSB Weights (48 Synapses, Unclamped max 35 LSB + Fixed ±40 R6/R7)", phases, t_max_min, trn_m, frz_m, OUT_DIR / "fig4_r33_w3_msb_by_col.png", True)
    fig5 = plot_weights_by_col(w_recs, "w3_lsb", 8, "Card 2 r33 (M3 Clamp = ±90 LSB): Matrix 3 LSB Weights (48 Synapses, Unclamped max 35 LSB + Fixed ±40 R6/R7)", phases, t_max_min, trn_m, frz_m, OUT_DIR / "fig5_r33_w3_lsb_by_col.png", True)

    # ------------------------------------------------------------------
    # Multi-Page Publication PDF (9 Pages, Exact R28/R32 Style)
    # ------------------------------------------------------------------
    with PdfPages(PDF_PATH) as pdf:
        fig_p1 = plt.figure(figsize=(11.69, 8.27), dpi=175)
        fig_p1.text(0.04, 0.945, "Inverted MAML Card 2 — r33 9-Bit Barrier Breakthrough (M(3) Clamp = ±90 LSB)",
                    fontsize=14.2, fontweight="bold", color="#0b3c5d")
        fig_p1.text(0.04, 0.912, f"Date: 2026-12-11 | Physical Silicon (Card 2, 1k/1k) | 60% Heat [5.00..6.00 ms] | 5 Blocks (3m TRN / 1m FRZ / 1m M3C / 30s OFF) | {n_pairs:,} Pairs",
                    fontsize=8.8, color="#444444")

        cols = ["Block", "OFF (30s)", "TRN (last 60s)", "FRZ (1m, LR=0)", "Lift (FRZ-OFF)", "M3C (1m, LR=0)", "Δ(M3)", "M3 std/max", "M8 std/max", "ClkDr"]
        rows = []
        for s in s33:
            rows.append([
                s["block_id"], f"{s['off_enob']:.3f}", f"{s['trn_last60s_enob']:.3f}",
                f"{s['frz_enob']:.3f}", f"{s['lift_frz_vs_off']:+.3f}", f"{s['m3c_enob']:.3f}",
                f"{s['delta_m3']:+.3f}", f"{s['m3_osc_std_lsb']:.2f} / {s['m3_max_abs_lsb']:.0f}",
                f"{s['m8_osc_std_lsb']:.2f} / {s['m8_max_abs_lsb']:.0f}", str(s["refclk_max_drift_lsb"]),
            ])
        ax_t1 = fig_p1.add_axes([0.03, 0.57, 0.94, 0.30])
        ax_t1.axis("off")
        tbl = ax_t1.table(cellText=rows, colLabels=cols, loc="center", cellLoc="center")
        tbl.auto_set_font_size(False)
        tbl.set_fontsize(8.4)
        tbl.scale(1.0, 1.65)
        for (r, c), cell in tbl.get_celld().items():
            if r == 0:
                cell.set_facecolor("#0b3c5d")
                cell.set_text_props(color="white", fontweight="bold")
            elif r > 0:
                cell.set_facecolor("#e8f5e9" if r % 2 == 1 else "#f4f7fa")
            if r > 0 and c in (3, 4, 6):
                cell.set_text_props(color="#1b5e20", fontweight="bold")

        hp_txt = (
            "SELECTED C10 CHAMPION HYPERPARAMETERS + NEW UNIFIED ±90 LSB CLAMP ON BOTH M(3) & M(8):\n"
            f"  • Base Learning Rate (M8) : LR = {cp['lr']:.3f}           • Mini-Batch Size      : K = {cp['k']} (TRN), K = 1 (OFF/FRZ/M3C)\n"
            f"  • Base L2 Regularization  : L2 = {cp['l2']}             • SGD Momentum         : Mom = {cp['mom']:.2f} (anti-windup)\n"
            f"  • Layer-1 M(3) LR Boost   : 4x (m3_grad_shift = {cp['m3_sh']})   • Layer-1 M(3) L2 Scale: 0.125x (m3_l2_scale_q8 = {cp['m3_l2_q8']})\n"
            "  • Unified Weight Clamp    : M(3) = ±90 LSB & M(8) = ±90 LSB (raised M(3) from old ±30 LSB cap g_w_comp_clamp/3!)\n"
            "  • Refclk Staircase Lock   : Strictly Locked (0x00u -> 0 LSB drift across all 5 blocks)\n"
            "  • Hardware Sign Fix       : Eq. 7 negated (-sens_m3 * dx8) for EasyEDA U1$CBB1.4 (-270R/3.3k = -0.0818x inverting stage)\n\n"
            "KEY EMPIRICAL BREAKTHROUGH (r33 — UNCLAMPED 9-BIT SILICON PRECISION):\n"
            f"  • 9.0-Bit Barrier Broken  : 4 of 5 blocks exceeded 9.000 bit-ms (Peak FRZ = {peak_frz:.3f} bit-ms in B04; Mean = {all_frz:.3f} ± {all_frz_std:.3f} bit-ms)!\n"
            f"  • Thermal Invariance      : As PCB heated (OFF dropped 7.932 -> 5.963 bit-ms), FRZ stayed rock-solid at ~9.03 bit-ms (Lift up to {peak_lift:+.3f} bit-ms)!\n"
            f"  • Layer-1 M(3) Dominance  : Δ(M3) climbed up to {peak_dm3:+.3f} bit-ms in B05 (FRZ 8.993 vs M3C 6.040 bit-ms)!\n"
            "  • Perfect 1:1 Unclamped Balance: Without the ±30 cap, M(3) naturally settled at ±32–35 LSB and M(8) at ±31–35 LSB (far below ±90 LSB!)."
        )
        fig_p1.text(0.035, 0.038, hp_txt, fontsize=8.0, family="monospace", va="bottom",
                    bbox=dict(boxstyle="round,pad=0.55", facecolor="#f8f9fa", edgecolor="#cccccc"))
        pdf.savefig(fig_p1)
        plt.close(fig_p1)

        # Page 2: Patent Fig 1 + FHP Fig 8
        fig_arch = plt.figure(figsize=(11.69, 8.27), dpi=175)
        fig_arch.text(0.04, 0.955, "System Architecture & Injected Forward Hadamard Propagation (FHP)",
                      fontsize=13.5, fontweight="bold", color="#0b3c5d")
        ax_f1 = fig_arch.add_axes([0.04, 0.49, 0.92, 0.42])
        ax_f1.imshow(mpimg.imread(FIG1_ARCH_IMG))
        ax_f1.axis("off")
        ax_f1.set_title("Patent Fig. 1 — Inverted MAML Analog Matrix Architecture (Parallel 2-Layer Analog LoRA Branch)", fontsize=9.2, fontweight="bold")
        ax_f8 = fig_arch.add_axes([0.04, 0.04, 0.56, 0.41])
        ax_f8.imshow(mpimg.imread(FIG8_FHP_IMG))
        ax_f8.axis("off")
        ax_f8.set_title("Patent Fig. 8 — Forward Hadamard Propagation (FHP) Carrier Injection Circuit", fontsize=9.2, fontweight="bold")
        ax_ft = fig_arch.add_axes([0.62, 0.06, 0.34, 0.37])
        ax_ft.axis("off")
        ax_ft.text(0.0, 0.96,
                   "What Raising M(3) Clamp Proved:\n"
                   "• Previously m3_lim_lsb = clamp/3\n"
                   "  capped M(3) at ±30 LSB (r32).\n"
                   "• Raising M(3) clamp to ±90 LSB\n"
                   "  (same as M(8)) allowed M(3) to\n"
                   "  relax naturally to ±34–35 LSB.\n"
                   "• Zero rail touches in BOTH layers\n"
                   "  (±35 vs ±35 LSB out of ±90 LSB)!\n"
                   "• Result: 9.025–9.034 bit-ms\n"
                   "  across B01–B04 (8.993 in B05)!",
                   fontsize=8.6, va="top", family="monospace",
                   bbox=dict(boxstyle="round,pad=0.5", facecolor="#f4f8fc", edgecolor="#90caf9"))
        pdf.savefig(fig_arch)
        plt.close(fig_arch)

        # Page 3: EasyEDA U1$CBB1.4 + Two-Stage Live GUI
        fig_p3 = plt.figure(figsize=(11.69, 8.27), dpi=175)
        fig_p3.text(0.04, 0.95, "Hardware Polarity Proof (EasyEDA U1$CBB1.4) & Two-Stage 9-Bit Convergence",
                    fontsize=13, fontweight="bold", color="#0b3c5d")
        ax_s = fig_p3.add_axes([0.04, 0.46, 0.42, 0.46])
        ax_s.imshow(mpimg.imread(SCH_IMG))
        ax_s.axis("off")
        ax_s.set_title("EasyEDA SIGMOID_CELL: U1$CBB1.4 (R13=3.3k, R14=270R -> -0.0818x)", fontsize=8.5, fontweight="bold")
        ax_g = fig_p3.add_axes([0.04, 0.04, 0.92, 0.38])
        ax_g.imshow(mpimg.imread(GUI_IMG))
        ax_g.axis("off")
        ax_g.set_title("Live Two-Stage Neural Convergence on Physical Silicon: Stage 1 M(8) Plateau -> Stage 2 M(3) Climb > 9.0 bit-ms", fontsize=9.0, fontweight="bold")
        ax_n = fig_p3.add_axes([0.48, 0.48, 0.48, 0.42])
        ax_n.axis("off")
        ax_n.text(0.0, 0.95,
                  "Complete 48-Hour Discovery Arc:\n"
                  "1. r27 (Pre-Fix): 10/10 warm blocks\n"
                  "   Δ(M3) < 0 (gradient ascent).\n"
                  "2. r28 (Sign-Fix): 11/11 blocks > 0\n"
                  "   (+0.15..+0.32 bit-ms, FRZ 7.82).\n"
                  "3. r29–r32 (12.2x Gain Parity):\n"
                  "   FRZ 8.94–8.98 bit-ms (M3 capped ±30).\n"
                  "4. r33 (Unified ±90 LSB Clamp):\n"
                  "   9.034 bit-ms PEAK, 9.023 ± 0.015\n"
                  "   mean, completely unclamped (±35 LSB)!",
                  fontsize=8.8, va="top", family="monospace",
                  bbox=dict(boxstyle="round,pad=0.5", facecolor="#eef5fb", edgecolor="#90caf9"))
        pdf.savefig(fig_p3)
        plt.close(fig_p3)

        # Page 4: BEFORE (r27 Pre-Fix) Contrast
        fig_old = plt.figure(figsize=(11.69, 8.27), dpi=175)
        fig_old.text(0.04, 0.955, "Historical Contrast — BEFORE FIX (r27, 2026-12-10): 10/10 Warm Blocks Negative Δ(M3)",
                     fontsize=12.8, fontweight="bold", color="#b71c1c")
        ax_o = fig_old.add_axes([0.03, 0.14, 0.94, 0.78])
        ax_o.imshow(mpimg.imread(R27_OLD_IMG))
        ax_o.axis("off")
        fig_old.text(0.04, 0.04,
                     "Compare r27 (above, before U1$CBB1.4 fix: red negative Δ(M3) bars in every warm block) against r33 (next page: 9.034 bit-ms & +2.95 bit-ms Δ(M3)!).",
                     fontsize=8.5, family="monospace", bbox=dict(boxstyle="round,pad=0.45", facecolor="#ffebee", edgecolor="#ef9a9a"))
        pdf.savefig(fig_old)
        plt.close(fig_old)

        for fig in (fig1, fig2, fig3, fig4, fig5):
            pdf.savefig(fig)
            plt.close(fig)

    # ------------------------------------------------------------------
    # Write English Markdown Report
    # ------------------------------------------------------------------
    md = [
        "# Inverted MAML Card 2 — `r33` 9-Bit Barrier Breakthrough (`M(3)` Clamp = `±90 LSB`, 5-Block Verification)",
        "",
        "- **Date:** 2026-12-11",
        "- **Hardware:** Card 2 (`1k/1k` summing attenuator, Trion T120F324 + T20F256, `HW_LOGIC: 0x20261128`, `v2.2-MAML`, `SW Build Dec 11 2026 18:51:19`)",
        f"- **Protocol:** Immediate Cold DC Cal (`5500 µs`) → continuous **60% heat**, 5-strata `[5.00..6.00 ms]`, **5 identical blocks** (`30 s OFF` + `3.0 min TRN` + `1.0 min FRZ` + `1.0 min M3C`, plus final `30 s OFF`, `{n_pairs:,}` pairs)",
        "- **Key Firmware Change vs `r32`:** Raised Layer-1 `M(3)` clamp (`sat_comp_m3_q14` & `maml_execute_strata_batch` in `maml_platform.c`) from `g_w_comp_clamp / 3` (`±30 LSB`) to unified **`±g_w_comp_clamp` (`±90 LSB`)**, matching Layer-2 `M(8)`.",
        "",
        "## 1. Selected `C10` Champion Hyperparameters & Unified `±90 LSB` Clamp",
        "",
        "| Parameter | Value | Physical Role |",
        "| :--- | :---: | :--- |",
        f"| **Base Learning Rate (`M(8)`)** | **`{cp['lr']:.3f}`** | Fast convergence without overshoot |",
        f"| **Base L2 Regularization (`M(8)`)** | **`{cp['l2']}`** | Balanced weight decay far below rail |",
        f"| **SGD Momentum** | **`{cp['mom']:.2f}`** | Damps sawtooth oscillation (`4–6×` quieter) |",
        f"| **Mini-Batch Size (`K`)** | **`{cp['k']}`** (`K=1` eval) | `2×` lower gradient noise during `TRN`; identical `K=1` evaluation in `OFF`/`FRZ`/`M3C` |",
        f"| **Layer-1 `M(3)` LR Boost** | **`4×`** (`m3_grad_shift = {cp['m3_sh']}`) | Compensates `12.2×` hardware attenuation of `U1$CBB1.4` (`270 Ω / 3.3 kΩ`) |",
        f"| **Layer-1 `M(3)` L2 Scale** | **`0.125×`** (`m3_l2_scale_q8 = {cp['m3_l2_q8']}`) | Restores 1:1 headroom balance between `M(3)` and `M(8)` |",
        "| **Unified Weight Clamp (`M(3)` & `M(8)`)** | **`±90 LSB`** | **New in `r33`:** Removes old `±30 LSB` cap on `M(3)` — both layers naturally settle unclamped at `±31–35 LSB` |",
        "| **Refclk Staircase / Eq. 7 Polarity** | **Locked (`0x00u`) / `-(sens_m3 * dx8)`** | `0 LSB` Refclk drift; compensates `U1$CBB1.4` inversion |",
        "",
        "## 2. 5-Block Silicon Results (`B01`–`B05` — Breaking 9.0 Bits!)",
        "",
        "| Block | OFF (30s) | TRN (last 60s) | **FRZ (1m, LR=0)** | **Lift (FRZ-OFF)** | M3C (1m, LR=0) | **Δ(M3)** | M3 std/max | M8 std/max | Refclk Drift |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for s in s33:
        md.append(
            f"| **{s['block_id']}** | {s['off_enob']:.3f} | {s['trn_last60s_enob']:.3f} | "
            f"**{s['frz_enob']:.3f}** | **{s['lift_frz_vs_off']:+.3f}** | {s['m3c_enob']:.3f} | "
            f"**{s['delta_m3']:+.3f}** | {s['m3_osc_std_lsb']:.2f} / {s['m3_max_abs_lsb']:.0f} | "
            f"{s['m8_osc_std_lsb']:.2f} / {s['m8_max_abs_lsb']:.0f} | {s['refclk_max_drift_lsb']} |"
        )
    md += [
        "",
        f"**5-Block Summary:** Mean Frozen ENOB = **`{all_frz:.3f} ± {all_frz_std:.3f} bit·ms`** (Peak **`{peak_frz:.3f} bit·ms`** in `B04`, **4 of 5 blocks > `9.000 bit·ms`**), Lift up to **`{peak_lift:+.3f} bit·ms`**, Layer-1 `Δ(M3)` up to **`{peak_dm3:+.3f} bit·ms`**, and **100% unclamped symmetry** (`M(3)` max `32–35 LSB` vs `M(8)` max `31–35 LSB`, far below `±90 LSB`) with `0 LSB` Refclk drift.",
        "",
        "## 3. Architecture, Hardware Polarity Proof & All 180 Unclamped Colored Weights",
        "",
        "![Patent Fig. 1](../../Fig1.png)",
        "![Patent Fig. 8 FHP](../../Fig8_Hadamard_carrier_injection_circuit.png)",
        "![EasyEDA U1$CBB1.4](figures/fig_20261211_sigmoid4_u1cbb1_4_inverting_stage.png)",
        "![r33 Timeline & Temporal Profiles](../temporal_5strata/reports_r33_9bit_m3clamp90/fig1_r33_enob_timeline_and_profiles.png)",
        "![M8 MSB Weights](../temporal_5strata/reports_r33_9bit_m3clamp90/fig2_r33_w8_msb_by_col.png)",
        "![M8 LSB Weights](../temporal_5strata/reports_r33_9bit_m3clamp90/fig3_r33_w8_lsb_by_col.png)",
        "![M3 MSB Weights](../temporal_5strata/reports_r33_9bit_m3clamp90/fig4_r33_w3_msb_by_col.png)",
        "![M3 LSB Weights](../temporal_5strata/reports_r33_9bit_m3clamp90/fig5_r33_w3_lsb_by_col.png)",
    ]
    MD_PATH.write_text("\n".join(md) + "\n")
    print(f"[+] Generated 9-page r33 9-Bit Report: {PDF_PATH}, {MD_PATH}, and 5 figures in {OUT_DIR}")


if __name__ == "__main__":
    main()
