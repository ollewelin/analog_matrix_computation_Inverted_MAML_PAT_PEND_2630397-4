#!/usr/bin/env python3
"""Generate comprehensive English analysis report (MD + multi-page PDF + 180 colored weights)
for Card 2 r28 (M(3) U1$CBB1.4 Sign-Fix Verification) vs r27 baseline."""

from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from matplotlib.backends.backend_pdf import PdfPages

R27_JSON = Path("FPGA_code/logs/bit_slicing/card2_temporal_5strata_2h_sweep_60pct_r27.json")
R28_JSON = Path("FPGA_code/logs/bit_slicing/card2_temporal_5strata_2h_sweep_60pct_r28_m3signfix.json")
OUT_DIR = Path("FPGA_code/temporal_5strata/reports_r28_m3signfix")
MD_PATH = Path("FPGA_code/docs/INVERTED_MAML_CARD2_R28_M3_SIGNFIX_ANALYSIS_REPORT.md")
PDF_PATH = Path("FPGA_code/docs/INVERTED_MAML_CARD2_R28_M3_SIGNFIX_ANALYSIS_REPORT.pdf")
SCH_IMG = Path("FPGA_code/docs/figures/fig_20261211_sigmoid4_u1cbb1_4_inverting_stage.png")
GUI_IMG = Path("FPGA_code/docs/figures/fig_20261211_r28_live_gui_5blocks_m3_signfix.png")
FIG1_ARCH_IMG = Path("Fig1.png")
FIG8_FHP_IMG = Path("Fig8_Hadamard_carrier_injection_circuit.png")
R27_OLD_IMG = Path("FPGA_code/temporal_5strata/reports_2h_sweep_60pct_r27/fig2_block_enob_and_delta_m3.png")


def plot_weights_by_col(w_recs, key: str, n_rows: int, title: str, phases, t_max_min: float, out_path: Path, is_m3: bool = False):
    t_w = np.array([r["elapsed_s"] / 60.0 for r in w_recs])
    arr = np.array([r[key] for r in w_recs], dtype=np.float64)  # (T, n_rows, 6)
    colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#e377c2", "#17becf"]

    fig, axes = plt.subplots(2, 3, figsize=(14.5, 7.6), dpi=170, sharex=True, sharey=True)
    for col in range(6):
        ax = axes[col // 3, col % 3]
        acc_s = 0.0
        for p in phases:
            t0 = acc_s / 60.0
            t1 = (acc_s + p["dur_s"]) / 60.0
            if t0 > t_max_min:
                break
            if not p["regler"]:
                ax.axvspan(t0, min(t1, t_max_min), color="#ffe6e6", alpha=0.5)
            else:
                t_frz = t0 + 5.0
                t_m3c = t0 + 7.5
                ax.axvspan(t0, min(t_frz, t_max_min), color="#e8f5e9", alpha=0.35)
                if t_frz < t_max_min:
                    ax.axvline(t_frz, color="#1f77b4", ls="--", lw=0.8, alpha=0.8)
                if t_m3c < t_max_min:
                    ax.axvline(t_m3c, color="#b300b3", ls="-.", lw=0.8, alpha=0.8)
            acc_s += p["dur_s"]

        for row in range(n_rows):
            ls = "--" if row >= 6 else "-"
            lw = 0.85 if row < 6 else 0.75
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
        if not is_m3:
            ax.axhline(90, color="#d62728", ls=":", lw=0.7)
            ax.axhline(-90, color="#d62728", ls=":", lw=0.7)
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
    with open(R27_JSON) as f:
        d27 = json.load(f)
    with open(R28_JSON) as f:
        d28 = json.load(f)

    r27_map = {s["block_id"]: s for s in d27["block_summaries"]}
    s28 = d28["block_summaries"]
    hist = d28["history"]
    phases = d28["metadata"]["phases"]
    t_min = np.array([r["elapsed_s"] / 60.0 for r in hist])
    enob = np.array([r["combined_enob_raw"] for r in hist])
    t_max_min = float(t_min[-1])
    n_blk = len(s28)
    n_pairs = len(hist)

    # ------------------------------------------------------------------
    # Fig 1: r28 ENOB Timeline + r27 vs r28 FRZ ENOB & Delta(M3) Flip
    # ------------------------------------------------------------------
    fig1 = plt.figure(figsize=(14, 8.2), dpi=175)
    gs = fig1.add_gridspec(2, 2, height_ratios=[1.25, 1.0])
    ax_t = fig1.add_subplot(gs[0, :])
    ax_frz = fig1.add_subplot(gs[1, 0])
    ax_dm3 = fig1.add_subplot(gs[1, 1])

    ax_t.plot(t_min, enob, color="#1f77b4", lw=0.75, alpha=0.85, label="r28 Combined ENOB Area [5.00..6.00 ms]")
    if len(enob) > 25:
        sm = np.convolve(enob, np.ones(25) / 25.0, mode="same")
        ax_t.plot(t_min, sm, color="#0b3c5d", lw=1.25, label="25-pt Moving Avg")

    acc_s = 0.0
    for p in phases:
        t0 = acc_s / 60.0
        t1 = (acc_s + p["dur_s"]) / 60.0
        if t0 > t_max_min:
            break
        if not p["regler"]:
            ax_t.axvspan(t0, min(t1, t_max_min), color="#ffcccc", alpha=0.38)
        else:
            t_frz = t0 + 5.0
            t_m3c = t0 + 7.5
            ax_t.axvspan(t0, min(t_frz, t_max_min), color="#e6f5e6", alpha=0.30)
            if t_frz < t_max_min:
                ax_t.axvspan(t_frz, min(t_m3c, t_max_min), color="#fff7cc", alpha=0.32)
                ax_t.axvline(t_frz, color="#1f77b4", ls="--", lw=0.9)
            if t_m3c < t_max_min:
                ax_t.axvspan(t_m3c, min(t1, t_max_min), color="#f2e6ff", alpha=0.32)
                ax_t.axvline(t_m3c, color="#b300b3", ls="-.", lw=0.9)
            ax_t.text(0.5 * (t0 + min(t1, t_max_min)), 8.65, p["block_id"], ha="center", va="top",
                      fontsize=9, fontweight="bold", color="#111111")
        acc_s += p["dur_s"]

    ax_t.set_title(f"Card 2 r28 (M(3) U1$CBB1.4 Sign-Fix): Live 5-Strata ENOB Timeline ({n_blk}/11 Blocks, {n_pairs:,} Pairs)", fontsize=11.5, fontweight="bold")
    ax_t.set_xlabel("Elapsed Time (min)")
    ax_t.set_ylabel("ENOB Area (bit-ms)")
    ax_t.set_ylim(4.4, 8.9)
    ax_t.set_xlim(0, t_max_min)
    ax_t.grid(True, ls=":", alpha=0.5)
    ax_t.legend(loc="upper right", fontsize=8.5)

    ids = [s["block_id"] for s in s28]
    x = np.arange(len(ids))
    frz27 = [r27_map[b]["frz_enob"] for b in ids]
    frz28 = [s["frz_enob"] for s in s28]
    dm3_27 = [r27_map[b]["delta_m3"] for b in ids]
    dm3_28 = [s["delta_m3"] for s in s28]

    w = 0.35
    ax_frz.bar(x - w / 2, frz27, width=w, color="#9e9e9e", label="r27 FRZ (Pre-Fix, Wrong Sign)")
    ax_frz.bar(x + w / 2, frz28, width=w, color="#2ca02c", label="r28 FRZ (U1$CBB1.4 Sign-Fix)")
    for i in range(len(ids)):
        ax_frz.text(x[i] + w / 2, frz28[i] + 0.06, f"{frz28[i]:.2f}\n({frz28[i]-frz27[i]:+.2f})",
                    ha="center", va="bottom", fontsize=7.5, fontweight="bold", color="#1b5e20")
    ax_frz.set_title("Frozen Hold ENOB Area: r27 vs r28", fontsize=10.5, fontweight="bold")
    ax_frz.set_ylabel("FRZ ENOB Area (bit-ms)")
    ax_frz.set_ylim(6.0, 8.1)
    ax_frz.set_xticks(x)
    ax_frz.set_xticklabels(ids)
    ax_frz.grid(True, axis="y", ls=":", alpha=0.5)
    ax_frz.legend(loc="lower right", fontsize=8)

    ax_dm3.bar(x - w / 2, dm3_27, width=w, color="#d62728", alpha=0.85, label="r27 Δ(M3) (Gradient Ascent)")
    ax_dm3.bar(x + w / 2, dm3_28, width=w, color="#1f77b4", alpha=0.92, label="r28 Δ(M3) (Gradient Descent)")
    ax_dm3.axhline(0, color="black", lw=0.9)
    for i in range(len(ids)):
        ax_dm3.text(x[i] - w / 2, dm3_27[i] + (0.01 if dm3_27[i] >= 0 else -0.015), f"{dm3_27[i]:+.3f}",
                    ha="center", va="bottom" if dm3_27[i] >= 0 else "top", fontsize=7.3, color="#b71c1c")
        ax_dm3.text(x[i] + w / 2, dm3_28[i] + 0.01, f"{dm3_28[i]:+.3f}",
                    ha="center", va="bottom", fontsize=7.5, fontweight="bold", color="#0b3c5d")
    ax_dm3.set_title("Layer-1 Causal Contribution Δ(M3) = FRZ - M3C", fontsize=10.5, fontweight="bold")
    ax_dm3.set_ylabel("Δ(M3) (bit-ms)")
    ax_dm3.set_ylim(-0.34, 0.30)
    ax_dm3.set_xticks(x)
    ax_dm3.set_xticklabels(ids)
    ax_dm3.grid(True, axis="y", ls=":", alpha=0.5)
    ax_dm3.legend(loc="lower right", fontsize=8)

    fig1.tight_layout()
    f1_path = OUT_DIR / "fig1_r28_enob_timeline_and_r27_comparison.png"
    fig1.savefig(f1_path)

    # ------------------------------------------------------------------
    # Figs 2-5: All 180 Colored Weights (M8 MSB/LSB, M3 MSB/LSB)
    # ------------------------------------------------------------------
    w_recs = [r for r in hist if "w8_msb" in r]
    f2_path = OUT_DIR / "fig2_r28_w8_msb_by_col.png"
    f3_path = OUT_DIR / "fig3_r28_w8_lsb_by_col.png"
    f4_path = OUT_DIR / "fig4_r28_w3_msb_by_col.png"
    f5_path = OUT_DIR / "fig5_r28_w3_lsb_by_col.png"

    fig2 = plot_weights_by_col(w_recs, "w8_msb", 7, f"Card 2 r28: Matrix 8 MSB Weights (42 Synapses, R0–R6 × 6 Cols) | Blue=FRZ, Magenta=M3C", phases, t_max_min, f2_path, is_m3=False)
    fig3 = plot_weights_by_col(w_recs, "w8_lsb", 7, f"Card 2 r28: Matrix 8 LSB Weights (42 Synapses, R0–R6 × 6 Cols) | Blue=FRZ, Magenta=M3C", phases, t_max_min, f3_path, is_m3=False)
    fig4 = plot_weights_by_col(w_recs, "w3_msb", 8, f"Card 2 r28: Matrix 3 MSB Weights (48 Synapses, R0–R5 Data + R6–R7 Fixed ±40 Staircase)", phases, t_max_min, f4_path, is_m3=True)
    fig5 = plot_weights_by_col(w_recs, "w3_lsb", 8, f"Card 2 r28: Matrix 3 LSB Weights (48 Synapses, R0–R5 Data + R6–R7 Fixed ±40 Staircase)", phases, t_max_min, f5_path, is_m3=True)

    # ------------------------------------------------------------------
    # Multi-Page Publication PDF Report
    # ------------------------------------------------------------------
    with PdfPages(PDF_PATH) as pdf:
        # Page 1: Executive Summary + r27 vs r28 Table + Hypothesis & Skeptical Stance
        fig_p1 = plt.figure(figsize=(11.69, 8.27), dpi=175)
        fig_p1.text(0.04, 0.945, "Inverted MAML Card 2 — r28 Layer-1 M(3) Sign-Fix Verification & Analysis Report",
                    fontsize=14, fontweight="bold", color="#0b3c5d")
        fig_p1.text(0.04, 0.912, f"Date: 2026-12-11 | Physical Silicon (Card 2, 1k/1k) | 10-Min Idle Stabilization + 60% Heat 5-Strata [5.00..6.00 ms] | Snapshot: {n_blk}/11 Blocks ({n_pairs:,} Pairs)",
                    fontsize=9.0, color="#444444")

        cols = ["Block", "LR", "L2", "Mom", "K", "OFF", "r27 FRZ", "r28 FRZ", "FRZ Gain", "r28 M3C", "r27 Δ(M3)", "r28 Δ(M3)", "M3 std/max", "M8 max", "ClkDr"]
        rows = []
        for s in s28:
            b = s["block_id"]
            p = s["params"]
            r27 = r27_map[b]
            rows.append([
                b, f"{p['lr']:.3f}", str(p["l2"]), f"{p['mom']:.2f}", str(p["k"]),
                f"{s['off_enob']:.3f}", f"{r27['frz_enob']:.3f}", f"{s['frz_enob']:.3f}",
                f"{s['frz_enob']-r27['frz_enob']:+.3f}", f"{s['m3c_enob']:.3f}",
                f"{r27['delta_m3']:+.3f}", f"{s['delta_m3']:+.3f}",
                f"{s['m3_osc_std_lsb']:.2f}/{s['m3_max_abs_lsb']:.0f}",
                f"{s['m8_max_abs_lsb']:.0f}", str(s["refclk_max_drift_lsb"]),
            ])
        ax_tbl = fig_p1.add_axes([0.03, 0.56, 0.94, 0.32])
        ax_tbl.axis("off")
        tbl = ax_tbl.table(cellText=rows, colLabels=cols, loc="center", cellLoc="center")
        tbl.auto_set_font_size(False)
        tbl.set_fontsize(8.0)
        tbl.scale(1.0, 1.55)
        for (r, c), cell in tbl.get_celld().items():
            if r == 0:
                cell.set_facecolor("#0b3c5d")
                cell.set_text_props(color="white", fontweight="bold")
            elif r % 2 == 0:
                cell.set_facecolor("#f4f7fa")
            if r > 0 and c == 10:
                cell.set_text_props(color="#b71c1c", fontweight="bold")
            if r > 0 and c in (8, 11):
                cell.set_text_props(color="#1b5e20", fontweight="bold")

        body_txt = (
            "1. ROOT CAUSE IDENTIFIED & FIXED (EasyEDA SIGMOID_CELL U1$CBB1.4 INVERTING BUFFER):\n"
            "   In r27 (2026-12-10, 10/10 warm blocks), resetting M(3) to zero (M3C) consistently IMPROVED ENOB (Δ(M3) = -0.038 to -0.271 bit-ms).\n"
            "   Schematic audit of SIGMOID_CELL (CBB1..CBB6) exposed the physical cause: MATRIX(8) receives SIG_OUT_FULL (U1$CBB1.2 pin 7), whereas\n"
            "   ADC(45) measures SIG_OUT_Y (U1$CBB1.4 pin 14) via an INVERTING op-amp stage (R13 = 3.3 kOhm, R14 = 270 Ohm -> gain = -0.082x).\n"
            "   Thus sens_m3 demodulated on ADC(45) carried the exact opposite sign (-1x) of d(SIG_OUT_FULL)/dV_PTU, forcing M(3) into gradient ASCENT.\n"
            "   Negating Eq. 7 in maml_platform.c (prod = -(sens_m3 * dx8)) immediately flipped Δ(M3) to strictly POSITIVE in 5/5 blocks (+0.149 to +0.218 bit-ms)\n"
            "   and lifted total Frozen Hold ENOB by +0.40 to +0.76 bit-ms at identical PCB temperatures (e.g. B03: 6.724 -> 7.487 bit-ms, Lift +2.472 bit-ms)!\n\n"
            "2. WORKING ARCHITECTURAL HYPOTHESIS (OLLE WELIN):\n"
            "   Layer 1 M(3) now genuinely contributes causal precision lift (+0.15 to +0.22 bit-ms) on physical silicon. However, the largest, dominant share\n"
            "   of compensation in this 6x6 prototype is likely linear / DC-offset compensation performed by Layer 2 M(8) (together with the fixed ±40 LSB\n"
            "   M(3) R6/R7 temporal clock staircase), because this prototype intentionally omits dynamic hardware DC-offset calibration. Dedicated analog\n"
            "   DC-offset cancellation circuitry is planned for the next-generation 16x16 hardware board. In the current 6x6 board, M(3) data rows (R0..R5)\n"
            "   most likely refine smaller higher-order / nonlinear residual errors on top of M(8)'s primary offset/linear correction.\n\n"
            "3. CRITICAL & SKEPTICAL ENGINEERING STANCE (CONTINUED TUNING & TESTING):\n"
            "   This is a complex mixed-signal physical machine and must continue to be examined with critical, skeptical eyes. Because Olle has not yet\n"
            "   audited every line of the C firmware and Python host stack personally, other subtle pitfalls, sign conventions, or hidden assumptions may still\n"
            "   exist. Further evaluation, deeper code verification, and systematic hyperparameter tuning will continue."
        )
        fig_p1.text(0.04, 0.035, body_txt, fontsize=8.0, family="monospace", va="bottom",
                    bbox=dict(boxstyle="round,pad=0.55", facecolor="#f8f9fa", edgecolor="#cccccc"))
        pdf.savefig(fig_p1)
        plt.close(fig_p1)

        # Page 2: Patent Architecture (Fig 1) + Forward Hadamard Propagation (FHP, Fig 8)
        fig_arch = plt.figure(figsize=(11.69, 8.27), dpi=175)
        fig_arch.text(0.04, 0.955, "System Architecture & Injected Forward Hadamard Propagation (FHP)",
                      fontsize=13.5, fontweight="bold", color="#0b3c5d")
        fig_arch.text(0.04, 0.925, "Patent SE 2630397-4: Analog 2-Layer Compensation Network (M3 -> Sigmoid 4 -> M8 -> Sigmoid 10 -> Sum 35) & Orthogonal Hadamard Carrier Injection",
                      fontsize=8.8, color="#444444")
        ax_f1 = fig_arch.add_axes([0.04, 0.49, 0.92, 0.41])
        ax_f1.imshow(mpimg.imread(FIG1_ARCH_IMG))
        ax_f1.axis("off")
        ax_f1.set_title("Patent Fig. 1 — Inverted MAML Analog Matrix Architecture (Parallel Analog LoRA Compensation Branch)", fontsize=9.2, fontweight="bold")

        ax_f8 = fig_arch.add_axes([0.04, 0.04, 0.56, 0.41])
        ax_f8.imshow(mpimg.imread(FIG8_FHP_IMG))
        ax_f8.axis("off")
        ax_f8.set_title("Patent Fig. 8 — Forward Hadamard Propagation (FHP) Circuit", fontsize=9.2, fontweight="bold")

        ax_ft = fig_arch.add_axes([0.62, 0.06, 0.34, 0.37])
        ax_ft.axis("off")
        ax_ft.text(0.0, 0.96,
                   "FHP Signal & Gradient Flow:\n"
                   "• Orthogonal 16x16 Walsh-Hadamard\n"
                   "  pulses inject tiny dV_PTU carriers\n"
                   "  capacitively onto Dual-2T1C gates\n"
                   "  (C_PTU) inside one 10.000 ms frame.\n\n"
                   "• Layer 2 M(8) sensitivities sens_m8\n"
                   "  are demodulated directly on ADC(49)\n"
                   "  (always exact physical sign).\n\n"
                   "• Layer 1 M(3) sensitivities sens_m3\n"
                   "  are demodulated on ADC(45) AFTER\n"
                   "  Sigmoid 4's inverting U1$CBB1.4\n"
                   "  stage (-0.0818x) — which caused\n"
                   "  the pre-fix sign inversion in r27!",
                   fontsize=8.3, va="top", family="monospace",
                   bbox=dict(boxstyle="round,pad=0.5", facecolor="#f4f8fc", edgecolor="#90caf9"))
        pdf.savefig(fig_arch)
        plt.close(fig_arch)

        # Page 3: EasyEDA Schematic U1$CBB1.4 + Live GUI Running Screenshot
        fig_p2 = plt.figure(figsize=(11.69, 8.27), dpi=175)
        fig_p2.text(0.04, 0.95, "Hardware Evidence: EasyEDA U1$CBB1.4 Inverting Stage & Live r28 Silicon Monitor",
                    fontsize=13, fontweight="bold", color="#0b3c5d")
        ax_s = fig_p2.add_axes([0.04, 0.45, 0.42, 0.47])
        ax_s.imshow(mpimg.imread(SCH_IMG))
        ax_s.axis("off")
        ax_s.set_title("EasyEDA SIGMOID_CELL: U1$CBB1.4 (R13=3.3k, R14=270R -> -0.082x)", fontsize=8.5, fontweight="bold")

        ax_n = fig_p2.add_axes([0.48, 0.48, 0.48, 0.42])
        ax_n.axis("off")
        ax_n.text(0.0, 0.95,
                  "PCB Signal Polarity Proof:\n"
                  "• U1$CBB1.2 pin 7 -> SIG_OUT_FULL\n"
                  "    drives MATRIX(8) IN_ROW 1..6 directly.\n"
                  "• U1$CBB1.4 pin 13 (-) receives SIG_OUT_FULL\n"
                  "    through R13$CBB1 (3.3 kOhm) with\n"
                  "    R14$CBB1 (270 Ohm) feedback to pin 14.\n"
                  "• SIG_OUT_Y = -(270 / 3300) * SIG_OUT_FULL\n"
                  "    drives ADC(45) AIN 1..6 (INVERTED -1x!).\n\n"
                  "Live GUI Proof (Bottom, 16,721 pairs):\n"
                  "• Every single magenta dash-dot line\n"
                  "  (M3 CENTERED / M8 ONLY, LR=0) now shows\n"
                  "  a clean, repeatable STEP DOWN in ENOB\n"
                  "  across all 5 blocks (B01..B05)!\n"
                  "• Zero M(3) sawtooth oscillation (std ~0.09 LSB)\n"
                  "  and zero Refclk staircase drift (0 LSB).",
                  fontsize=8.8, va="top", family="monospace",
                  bbox=dict(boxstyle="round,pad=0.5", facecolor="#eef5fb", edgecolor="#90caf9"))

        ax_g = fig_p2.add_axes([0.04, 0.04, 0.92, 0.37])
        ax_g.imshow(mpimg.imread(GUI_IMG))
        ax_g.axis("off")
        ax_g.set_title("Live Running Monitor Capture During r28 (16,721 pairs, B01–B05): Visible ENOB Drop at Every Magenta M3-Centered Split", fontsize=9.0, fontweight="bold")
        pdf.savefig(fig_p2)
        plt.close(fig_p2)

        # Page 4: BEFORE (r27 Pre-Fix Wrong-Sign Run: 10/10 Warm Blocks Negative Δ(M3))
        fig_old = plt.figure(figsize=(11.69, 8.27), dpi=175)
        fig_old.text(0.04, 0.955, "BEFORE FIX (r27, 2026-12-10): Wrong M(3) Sign Caused by U1$CBB1.4 Op-Amp Inversion",
                     fontsize=13, fontweight="bold", color="#b71c1c")
        fig_old.text(0.04, 0.922, "2-Hour 11-Block Sweep (33,538 pairs, 60% Heat): In 10/10 warm blocks (B02–B11), zeroing M(3) (M3C) IMPROVED ENOB (Δ(M3) < 0)!",
                     fontsize=8.8, color="#444444")
        ax_o = fig_old.add_axes([0.03, 0.16, 0.94, 0.74])
        ax_o.imshow(mpimg.imread(R27_OLD_IMG))
        ax_o.axis("off")
        fig_old.text(0.04, 0.035,
                     "DIAGNOSIS FROM r27 (PRE-FIX): Even after Refclk staircase drift was locked at 0 LSB and M(3) sawtooth oscillation was damped to 0.04 LSB\n"
                     "(B05/B06/B09), every single warm block degraded when M(3) was active (red bars below zero, worst in B03 = -0.271 bit-ms when L2 was halved).\n"
                     "Compare directly with the next page (r28 AFTER FIX): every single block immediately flipped to strictly POSITIVE Δ(M3) = +0.149..+0.218 bit-ms!",
                     fontsize=8.3, family="monospace", va="bottom",
                     bbox=dict(boxstyle="round,pad=0.5", facecolor="#ffebee", edgecolor="#ef9a9a"))
        pdf.savefig(fig_old)
        plt.close(fig_old)

        for fig in (fig1, fig2, fig3, fig4, fig5):
            pdf.savefig(fig)
            plt.close(fig)

    # ------------------------------------------------------------------
    # Write English Markdown Report
    # ------------------------------------------------------------------
    md = [
        "# Inverted MAML Card 2 — `r28` Layer-1 `M(3)` Sign-Fix Verification, 180-Weight Analysis & Architectural Hypothesis",
        "",
        f"- **Date:** 2026-12-11",
        f"- **Hardware:** Card 2 (`1k/1k` summing attenuator, Trion T120F324 Master SoC + T20F256 Controller, `HW_LOGIC: 0x20261128`, `v2.2-MAML`)",
        f"- **Protocol:** 10-minute idle temperature stabilization (`600 s`, heaters OFF) → Cold DC Cal (`mid = 5500 µs`) → continuous **60% heat**, 5-strata `[5.00 .. 6.00 ms]`, Refclk staircase locked (`0x00u` → `0 LSB` drift)",
        f"- **Snapshot Included:** First **{n_blk}/11 blocks (`B01`–`B{n_blk:02d}`, `{n_pairs:,}` pairs)** while the 2-hour `r28` sweep continues running live",
        f"- **Release Package:** [`Release_20261211_Card2_M3_SignFix_U1CBB1_4_R28/`](../releases/Release_20261211_Card2_M3_SignFix_U1CBB1_4_R28/)",
        "",
        "## 1. Root Cause Discovered & Fixed: EasyEDA `U1$CBB1.4` Inverting Buffer (`ADC(45)` Polarity)",
        "",
        "During the 2-hour `r27` sweep (2026-12-10, 33,538 pairs), **10 out of 10 thermally warm blocks (`B02`–`B11`)** showed a strictly negative `Δ(M3) = FRZ - M3C` (`-0.038` to `-0.271 bit·ms`) even after sawtooth oscillation was damped to `0.04 LSB` and the `Refclk` staircase was locked at `0 LSB` drift. Halving `L2` (`B03`, `L2 = 960`) produced the largest degradation (`-0.271 bit·ms`), proving `M(3)` was stepping *uphill* (gradient ascent) against L2 decay.",
        "",
        "Cross-checking `FPGA_code/sw/t120_master/src/maml_platform.c` (Equation 7) against the EasyEDA PCB schematic (`SCH_Inverted_MAML_2026-09-04-1`, `SIGMOID_CELL` `CBB1..CBB6`) exposed the exact physical cause:",
        "",
        "- **`SIG_OUT_FULL`** (`U1$CBB1.2`, pin 7) drives **`MATRIX(8)` `IN_ROW 1..6`** directly.",
        "- **`SIG_OUT_Y`** (`U1$CBB1.4`, pin 14) drives **`ADC(45)` `AIN 1..6`** through an **inverting amplifier/attenuator stage** (`R13$CBB1 = 3.3 kΩ` into pin 13 `-`, feedback `R14$CBB1 = 270 Ω` → gain $= -270 / 3300 = -0.0818\times$).",
        "- Consequently, `sens_m3[i][j]` demodulated on `ADC(45)` had the **exact opposite sign (`-1×`)** relative to `∂(SIG_OUT_FULL_j)/∂V_i^PTU` entering `MATRIX(8)`. Negating the Equation 7 product (`prod = -((int32_t)sens_m3[i][j] * dx8[j])`) restored true gradient descent in Layer 1 `M(3)`.",
        "",
        "![EasyEDA SIGMOID_CELL U1$CBB1.4 Inverting Stage](figures/fig_20261211_sigmoid4_u1cbb1_4_inverting_stage.png)",
        "*Figure A: EasyEDA `SIGMOID_CELL` schematic showing `SIG_OUT_FULL` (to `MATRIX(8)`) vs. `SIG_OUT_Y` (to `ADC(45)`) through the inverting stage `U1$CBB1.4` (`R13 = 3.3 kΩ`, `R14 = 270 Ω`).*",
        "",
        "## 2. Direct 1-to-1 Silicon Verification: `r27` (Pre-Fix) vs `r28` (Fixed `M(3)` Sign)",
        "",
        "| Block | LR | L2 | Mom | K | OFF (`r28`) | `r27` FRZ | **`r28` FRZ** | **FRZ Gain** | `r28` M3C | `r27` Δ(M3) | **`r28` Δ(M3)** | `r28` Lift | M3 std / max | M8 max | Refclk Drift |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for s in s28:
        b = s["block_id"]
        p = s["params"]
        r27 = r27_map[b]
        md.append(
            f"| **{b}** | {p['lr']:.3f} | {p['l2']} | {p['mom']:.2f} | {p['k']} | {s['off_enob']:.3f} | "
            f"{r27['frz_enob']:.3f} | **{s['frz_enob']:.3f}** | **{s['frz_enob']-r27['frz_enob']:+.3f}** | "
            f"{s['m3c_enob']:.3f} | {r27['delta_m3']:+.3f} | **{s['delta_m3']:+.3f}** | "
            f"{s['lift_frz_vs_off']:+.3f} | {s['m3_osc_std_lsb']:.2f} / {s['m3_max_abs_lsb']:.0f} | "
            f"{s['m8_max_abs_lsb']:.0f} | {s['refclk_max_drift_lsb']} |"
        )
    md += [
        "",
        "**Key Empirical Takeaway:** In **5 out of 5 completed blocks (`B01`–`B05`)** at matching PCB temperatures, `Δ(M3)` flipped from negative (`-0.046` to `-0.271 bit·ms`) to **consistently positive (`+0.149` to `+0.218 bit·ms`)**, while total Frozen Hold ENOB jumped by **`+0.40` to `+0.76 bit·ms`** (e.g., `B03`: `6.724 → 7.487 bit·ms`, `+2.472 bit·ms` lift) with ultra-quiet `M(3)` weights (`std = 0.08–0.11 LSB`), zero `M(8)` rail clamping (`max = 40–46 LSB`), and `0 LSB` Refclk drift.",
        "",
        "![Live r28 Monitor Capture (16,721 pairs)](figures/fig_20261211_r28_live_gui_5blocks_m3_signfix.png)",
        "*Figure B: Live running 5-Strata Temporal Area ENOB Lift Monitor during `r28` (`16,721` pairs, `B01`–`B05`) — a clear, repeatable ENOB step DOWN is visible at every magenta dash-dot line when `M(3)` is centered back to zero (`M3C`).*",
        "",
        "## 3. Working Hypothesis & Critical Engineering Stance",
        "",
        "- **Architectural Hypothesis (Olle Welin):** Layer 1 `M(3)` now demonstrably contributes real, causal compensation (`+0.15` to `+0.22 bit·ms`) on physical silicon. However, the **largest, dominant share of compensation** in this 6×6 prototype is likely **linear and DC-offset compensation performed by Layer 2 `M(8)`** (working alongside the fixed `±40 LSB` `M(3)` `R6/R7` temporal clock staircase). This is expected because the current 6×6 prototype intentionally does **not** include dynamic hardware DC-offset calibration — dedicated **analog DC-offset cancellation circuitry** is planned for the next-generation **16×16 hardware board**. In the current 6×6 hardware, `M(3)` data rows (`R0`–`R5`) most likely fix **smaller higher-order / fine-detail residuals** on top of `M(8)`'s primary offset correction.",
        "- **Critical & Skeptical Approach:** This is a complex mixed-signal physical machine that must continue to be examined with **critical, skeptical eyes**. Because Olle has not yet audited every line of the C firmware and Python control stack personally, other subtle pitfalls, sign assumptions, or hidden interactions may still exist. **Further evaluation, deeper code inspection, and systematic hyperparameter tuning will continue.**",
        "",
        "## 4. Architecture, FHP Circuit, Pre-Fix (`r27`) Comparison & All 180 Colored Weights",
        "",
        "![Patent Fig. 1 Architecture](../../Fig1.png)",
        "![Patent Fig. 8 Forward Hadamard Propagation (FHP)](../../Fig8_Hadamard_carrier_injection_circuit.png)",
        "![BEFORE FIX: r27 10/10 Negative Delta M3](../temporal_5strata/reports_2h_sweep_60pct_r27/fig2_block_enob_and_delta_m3.png)",
        f"![AFTER FIX: r28 Timeline & r27 vs r28 Comparison](../temporal_5strata/reports_r28_m3signfix/fig1_r28_enob_timeline_and_r27_comparison.png)",
        f"![M8 MSB Weights](../temporal_5strata/reports_r28_m3signfix/fig2_r28_w8_msb_by_col.png)",
        f"![M8 LSB Weights](../temporal_5strata/reports_r28_m3signfix/fig3_r28_w8_lsb_by_col.png)",
        f"![M3 MSB Weights](../temporal_5strata/reports_r28_m3signfix/fig4_r28_w3_msb_by_col.png)",
        f"![M3 LSB Weights](../temporal_5strata/reports_r28_m3signfix/fig5_r28_w3_lsb_by_col.png)",
    ]
    MD_PATH.write_text("\n".join(md) + "\n")
    print(f"[+] Generated r28 comprehensive report: {MD_PATH}, {PDF_PATH}, and 5 figures in {OUT_DIR}")


if __name__ == "__main__":
    main()
