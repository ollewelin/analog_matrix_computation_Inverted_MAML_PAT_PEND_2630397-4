#!/usr/bin/env python3
"""Generate Report 2 + Master Synthesis (MD + 6-page PDF + publication figures):
  - Card 1 (1k/2.2k) r38: Restored Original 1.0x Full-Swing M(33) at 6.5-7.5 ms (5 blocks, 60% heat)
  - Master Synthesis across ALL 5 physical silicon campaigns:
      1. Card 2 r33 (1k/1k,   1.0x Full-Swing, 5.0-6.0 ms) — 9.023 bit·ms Champion
      2. Card 1 r34 (1k/2.2k, 1.0x Full-Swing, 5.0-6.0 ms) — 3.71 bit·ms (5.0 ms null)
      3. Card 1 r35 (1k/2.2k, 0.5x Half-Swing, 5.0-6.0 ms) — 5.32 raw / 4.32 SigRel (5.0 ms null)
      4. Card 1 r37 (1k/2.2k, 0.5x Half-Swing, 6.5-7.5 ms) — 7.767 raw / 6.767 SigRel (+0.556 lift)
      5. Card 1 r38 (1k/2.2k, 1.0x Full-Swing, 6.5-7.5 ms) — 6.238 bit·ms (+0.464 lift, Δ(M3)=+0.645)
"""

from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

R38_JSON = Path("FPGA_code/logs/bit_slicing/card1_1k2p2k_r38_fullswing_6p5to7p5ms_5block.json")
R37_JSON = Path("FPGA_code/logs/bit_slicing/card1_1k2p2k_r37_halfswing_6p5to7p5ms_5block.json")
R33_JSON = Path("FPGA_code/logs/bit_slicing/card2_r33_60pct_c10_m3clamp90_5block.json")

OUT_DIR = Path("FPGA_code/temporal_5strata/reports_card1_r38_fullswing_master")
MD_PATH = Path("FPGA_code/docs/INVERTED_MAML_CARD1_1K2P2K_R38_FULLSWING_AND_MASTER_SYNTHESIS_REPORT.md")
PDF_PATH = Path("FPGA_code/docs/INVERTED_MAML_CARD1_1K2P2K_R38_FULLSWING_AND_MASTER_SYNTHESIS_REPORT.pdf")


def plot_weights_by_col(w_recs, key: str, n_rows: int, title: str, phases, t_max_min: float,
                        trn_m: float, frz_m: float, out_path: Path, is_m3: bool = False):
    t_w = np.array([r["elapsed_s"] / 60.0 for r in w_recs])
    arr = np.array([r[key] for r in w_recs], dtype=np.float64)
    colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#e377c2", "#17becf"]

    fig, axes = plt.subplots(2, 3, figsize=(14.5, 7.6), dpi=160, sharex=True, sharey=True)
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
        ax.axhline(90, color="#d62728", ls=":", lw=0.8)
        ax.axhline(-90, color="#d62728", ls=":", lw=0.8)
        ax.set_ylim(-96, 96)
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
    fig.savefig(out_path, dpi=160)
    plt.close(fig)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    d38 = json.loads(R38_JSON.read_text())
    d37 = json.loads(R37_JSON.read_text())
    d33 = json.loads(R33_JSON.read_text())

    hist38 = d38["history"]
    bs38 = d38["block_summaries"]
    bs37 = d37["block_summaries"]
    bs33 = d33["block_summaries"]
    phases38 = d38["metadata"]["phases"]
    t_max = max(r["elapsed_s"] for r in hist38) / 60.0

    # Warm steady-state means (B02-B05)
    c2_off = float(np.mean([b["off_enob"] for b in bs33[1:]]))
    c2_frz = float(np.mean([b["frz_enob"] for b in bs33[1:]]))
    c2_lift = float(np.mean([b["lift_frz_vs_off"] for b in bs33[1:]]))
    c2_dm3 = float(np.mean([b["delta_m3"] for b in bs33[1:]]))

    r37_off = float(np.mean([b["off_enob"] for b in bs37[1:]]))
    r37_frz = float(np.mean([b["frz_enob"] for b in bs37[1:]]))
    r37_sr = float(np.mean([b["frz_enob_signal_rel"] for b in bs37[1:]]))
    r37_lift = float(np.mean([b["lift_frz_vs_off"] for b in bs37[1:]]))
    r37_dm3 = float(np.mean([b["delta_m3"] for b in bs37[1:]]))

    r38_off = float(np.mean([b["off_enob"] for b in bs38[1:]]))
    r38_frz = float(np.mean([b["frz_enob"] for b in bs38[1:]]))
    r38_m3c = float(np.mean([b["m3c_enob"] for b in bs38[1:]]))
    r38_lift = float(np.mean([b["lift_frz_vs_off"] for b in bs38[1:]]))
    r38_dm3 = float(np.mean([b["delta_m3"] for b in bs38[1:]]))

    # --- Fig 1: r38 Full 28-min ENOB Timeline ---
    t_min = np.array([r["elapsed_s"] / 60.0 for r in hist38])
    enob = np.array([r["combined_enob_raw"] for r in hist38])

    fig, ax = plt.subplots(figsize=(13.5, 5.2), dpi=160)
    acc_s = 0.0
    for p in phases38:
        t0, t1 = acc_s / 60.0, (acc_s + p["dur_s"]) / 60.0
        if not p["regler"]:
            ax.axvspan(t0, min(t1, t_max), color="#ffe6e6", alpha=0.55)
        else:
            t_frz = t0 + 3.0
            t_m3c = t0 + 4.0
            ax.axvspan(t0, min(t_frz, t_max), color="#e8f5e9", alpha=0.35)
            ax.axvline(t_frz, color="#1f77b4", ls="--", lw=1.0, alpha=0.85)
            ax.axvline(t_m3c, color="#b300b3", ls="-.", lw=1.0, alpha=0.85)
            ax.text(t0 + 1.5, 9.25, p["block_id"], ha="center", fontsize=9, fontweight="bold", color="#222")
        acc_s += p["dur_s"]

    ax.plot(t_min, enob, color="#d62728", lw=1.15, label="Card 1 r38 Full-Swing 1.0x M33 [6.5..7.5 ms] (1k/2.2k)")
    ax.axhline(r37_sr, color="#1f77b4", ls="--", lw=1.2, label=f"Card 1 r37 (0.5x Half-Swing, 6.5..7.5 ms) Signal-Rel Mean = {r37_sr:.3f} bit·ms")
    ax.axhline(c2_frz, color="#2ca02c", ls=":", lw=1.5, label=f"Card 2 r33 (1k/1k, 1.0x Full-Swing, 5.0..6.0 ms) Mean FRZ = {c2_frz:.3f} bit·ms")
    ax.set_ylim(5.0, 9.6)
    ax.set_xlim(0, t_max)
    ax.set_xlabel("Elapsed Time (min)", fontsize=10)
    ax.set_ylabel("5-Strata ENOB Area Integral (bit·ms)", fontsize=10)
    ax.set_title("Card 1 (1k/2.2k, Original 1.0x Full-Swing M33, 6.5–7.5 ms) r38: Strong Causal Δ(M3)=+0.74 bit·ms but Clamped ±90 LSB", fontsize=11, fontweight="bold")
    ax.grid(True, ls=":", alpha=0.45)
    ax.legend(loc="upper right", fontsize=8.5, framealpha=0.92)
    fig.tight_layout()
    f1 = OUT_DIR / "fig1_r38_timeline_enob.png"
    fig.savefig(f1, dpi=160)
    plt.close(fig)

    # --- Fig 2: Master 5-Campaign Comparison Chart ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.2, 5.4), dpi=160)
    runs = [
        "Card 2 r33\n(1k/1k, 1.0x)\n5.0–6.0 ms",
        "Card 1 r34\n(1k/2.2k, 1.0x)\n5.0–6.0 ms",
        "Card 1 r35\n(1k/2.2k, 0.5x)\n5.0–6.0 ms",
        "Card 1 r37\n(1k/2.2k, 0.5x)\n6.5–7.5 ms",
        "Card 1 r38\n(1k/2.2k, 1.0x)\n6.5–7.5 ms",
    ]
    sig_rel_vals = [c2_frz, 3.71, 4.32, r37_sr, r38_frz]
    colors_bar = ["#2ca02c", "#999999", "#bbbbbb", "#1f77b4", "#d62728"]
    bars = ax1.bar(np.arange(len(runs)), sig_rel_vals, color=colors_bar, width=0.58, edgecolor="#222", lw=0.8)
    for bar, v in zip(bars, sig_rel_vals):
        ax1.text(bar.get_x() + bar.get_width() / 2, v + 0.15, f"{v:.2f} b", ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax1.axhline(9.0, color="#2ca02c", ls=":", lw=1.0, alpha=0.7)
    ax1.set_xticks(np.arange(len(runs)))
    ax1.set_xticklabels(runs, fontsize=8.0)
    ax1.set_ylim(0, 10.2)
    ax1.set_ylabel("True Signal-Relative Frozen ENOB (bit·ms)", fontsize=9.5)
    ax1.set_title("Master 5-Campaign Comparison: Signal-Relative Frozen ENOB", fontsize=10.5, fontweight="bold")
    ax1.grid(True, axis="y", ls=":", alpha=0.45)

    # Panel B: Warm Lift & Causal Δ(M3) across the 3 valid operating-window campaigns
    valid_labels = ["Card 2 r33\n(1k/1k, 1.0x)\n5.0–6.0 ms", "Card 1 r37\n(1k/2.2k, 0.5x)\n6.5–7.5 ms", "Card 1 r38\n(1k/2.2k, 1.0x)\n6.5–7.5 ms"]
    lifts = [c2_lift, r37_lift, r38_lift]
    dm3s = [c2_dm3, r37_dm3, r38_dm3]
    x = np.arange(len(valid_labels))
    w = 0.34
    b_l = ax2.bar(x - w / 2, lifts, w, color="#1f77b4", label="Warm Closed-Loop Lift (FRZ − OFF)")
    b_m = ax2.bar(x + w / 2, dm3s, w, color="#ff7f0e", label="Causal Layer-1 Contribution Δ(M3)")
    for bars_g in (b_l, b_m):
        for bar in bars_g:
            h = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width() / 2, h + (0.08 if h >= 0 else -0.22),
                     f"{h:+.2f}", ha="center", va="bottom" if h >= 0 else "top", fontsize=8.8, fontweight="bold")
    ax2.axhline(0, color="black", lw=0.8)
    ax2.set_xticks(x)
    ax2.set_xticklabels(valid_labels, fontsize=8.5)
    ax2.set_ylim(-0.5, 3.6)
    ax2.set_ylabel("ENOB Contribution (bit·ms)", fontsize=9.5)
    ax2.set_title("Steady-State Warm Lift & Causal Layer-1 Δ(M3) (B02–B05)", fontsize=10.5, fontweight="bold")
    ax2.grid(True, axis="y", ls=":", alpha=0.45)
    ax2.legend(loc="upper right", fontsize=8.2)
    fig.tight_layout()
    f2 = OUT_DIR / "fig2_master_5run_comparison.png"
    fig.savefig(f2, dpi=160)
    plt.close(fig)

    # --- Fig 3 & 4: Colored Weight Plots (r38 M3 MSB & M8 MSB) ---
    w_recs = [r for r in hist38 if "w3_msb" in r and "w8_msb" in r]
    f3 = OUT_DIR / "fig3_r38_m3_msb_weights.png"
    f4 = OUT_DIR / "fig4_r38_m8_msb_weights.png"
    plot_weights_by_col(w_recs, "w3_msb", 8,
                        "Card 1 r38 (1k/2.2k, 1.0x Full-Swing, 6.5–7.5 ms): Matrix 3 MSB Weights (Hits ±90 LSB in B02–B05, 0 Drift Refclk)",
                        phases38, t_max, 3.0, 1.0, f3, is_m3=True)
    plot_weights_by_col(w_recs, "w8_msb", 7,
                        "Card 1 r38 (1k/2.2k, 1.0x Full-Swing, 6.5–7.5 ms): Matrix 8 MSB Weights (Clamps ±90 LSB in ALL 5 Blocks under 1k/2.2k)",
                        phases38, t_max, 3.0, 1.0, f4, is_m3=False)

    # --- Write Markdown Report ---
    rows_38 = []
    for b in bs38:
        rows_38.append(
            f"| {b['block_id']} | {b['off_enob']:.3f} | {b['frz_enob']:.3f} | {b['lift_frz_vs_off']:+.3f} | "
            f"{b['m3c_enob']:.3f} | {b['delta_m3']:+.3f} | {b['m3_max_abs_lsb']:.0f} | {b['m8_max_abs_lsb']:.0f} | {b['refclk_max_drift_lsb']} |"
        )

    md_text = f"""# Inverted MAML Physical Silicon Report (r38) & Master Cross-Board Synthesis: Card 1 (`1k/2.2k`) vs Card 2 (`1k/1k`, `r33`)

**Date:** 2026-12-17  
**Campaign `r38`:** Card 1 (`1kΩ / 2.2kΩ` attenuator) with **Restored Original `1.0x` Full-Swing `M(33)` Payload Matrices** at Card 1's **`6.5–7.5 ms`** window (`2,574` pairs, 5 blocks, 60% heat, `T120_SOC_ETH_FW v2.2-MAML Dec 11 2026 18:51:19`, `HW_LOGIC: 0x20261128`, Clamp `±90 LSB`, `C10 Champion` hyperparameters).  
**Raw Data:** `FPGA_code/logs/bit_slicing/card1_1k2p2k_r38_fullswing_6p5to7p5ms_5block.json`

---

## 1. Card 1 `r38` (`1k/2.2k`, Original `1.0x` Full-Swing `M(33)`, `6.5–7.5 ms`) Results

| Block | `OFF` (bit·ms) | `FRZ` (bit·ms) | `Lift` (`FRZ−OFF`) | `M3C` (bit·ms) | `Δ(M3)` | `M3 max` | `M8 max` | `ClkDr` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(rows_38)}
| **B02–B05 Mean (Warm)** | **{r38_off:.3f}** | **{r38_frz:.3f}** | **{r38_lift:+.3f}** | **{r38_m3c:.3f}** | **{r38_dm3:+.3f}** | **90** | **90** | **0** |

### Key Observations from `r38` (Original `1.0x` Full-Swing on Card 1 `1k/2.2k`)
1. **Strong, Repeatable Causal Layer-1 `M(3)` Contribution on Card 1:** Across all four warm steady-state blocks (`B02–B05`), centering `M(3)` (`M3C`) caused an immediate precision drop of **`-0.391 / -0.733 / -0.717 / -0.739 bit·ms`** (mean **`Δ(M3) = +0.645 bit·ms`**, peak **`+0.739 bit·ms`** in `B05`). This independently confirms on a **second physical PCB** that the `U1$CBB1.4` polarity sign-fix enables true 2-layer analog backpropagation via Forward Hadamard Propagation (FHP).
2. **Severe Rail Clamping Under `1k/2.2k` at Full Swing:** Unlike Card 2 (`1k/1k`, `r33`) where both `M(3)` and `M(8)` converged comfortably at `≤35 LSB`, on Card 1 (`1k/2.2k`) **`M(8)` slammed into `±90 LSB` in all 5 blocks** and **`M(3)` slammed into `±90 LSB` in all 4 warm blocks (`B02–B05`)**. Because `1k/2.2k` only grants `31.25%` current authority (vs `50.0%` on `1k/1k`), the compensation network runs out of analog headroom at `6.238 bit·ms` (`+0.464 bit·ms` lift), compared to **`9.023 bit·ms` (`+3.023 bit·ms` lift)** on Card 2 `r33`.

---

## 2. Master Synthesis: All 5 Physical Silicon Campaigns (Card 2 `r33` vs Card 1 `r34`, `r35`, `r37`, `r38`)

| Campaign | Board & Summing | `M(33)` Swing | Window | Warm `OFF` | `FRZ` Raw | **Signal-Rel ENOB** | **Warm Lift** | **Causal `Δ(M3)`** | `M3 / M8 max` | Verdict |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---|
| **`r33`** | **Card 2 (`1k/1k`, 50%)** | `1.0x` Full | `5.0–6.0 ms` | `6.000` | **`9.023`** | **`9.023`** | **`+3.023`** | **`+2.953`** | **`≤35 / ≤35`** | **9-Bit Champion (Unclamped)** |
| `r34` | Card 1 (`1k/2.2k`, 31%) | `1.0x` Full | `5.0–6.0 ms` | `5.27` | `3.71` | `3.71` | `-1.56` | — | `90 / 90` | Collapsed in Card 1 `5.0 ms` null |
| `r35` | Card 1 (`1k/2.2k`, 31%) | `0.5x` Half | `5.0–6.0 ms` | `8.22` | `5.32` | `4.32` | `-2.90` | — | `90 / 52` | Collapsed in Card 1 `5.0 ms` null |
| **`r37`** | **Card 1 (`1k/2.2k`, 31%)** | **`0.5x` Half** | **`6.5–7.5 ms`** | `7.211` | `7.767` | **`6.767`** | **`+0.556`** | `-0.022` *(+0.11 pk)* | `67 / 90` | **Best on `1k/2.2k` (+0.53 b over `r38`)** |
| **`r38`** | **Card 1 (`1k/2.2k`, 31%)** | **`1.0x` Full** | **`6.5–7.5 ms`** | `5.774` | `6.238` | `6.238` | **`+0.464`** | **`+0.645`** *(+0.74 pk)* | `90 / 90` | **Proves `Δ(M3)` on Card 1, rail-limited** |

### Overall Technical Conclusions
1. **Board-to-Board Analog Individuality Is Real and Measurable:** Card 1 and Card 2 are electrically identical PCB v1.3.2 designs running the exact same FPGA bitstream and C firmware, yet Card 1's optimal `M(8)` operating window sits **`+1.5 ms` later (`6.5–7.5 ms`)** than Card 2's (`5.0–6.0 ms`). Running Card 1 in Card 2's window (`r34`, `r35`) hit a local `M(8)` gain null (`+7..+29 LSB`) and caused collapse; shifting to `6.5–7.5 ms` (`r37`, `r38`) immediately restored clean positive `MSB alpha` on all 6 columns and positive closed-loop lift in all warm blocks.
2. **Olle's `0.5x` Half-Swing Hypothesis (`r37` vs `r38`) Is Confirmed:** On the under-powered `1k/2.2k` attenuator, halving `M(33)` (`r37`) **outperformed full-swing `r38` by `+0.529 bit·ms` even after subtracting the honest `-1.0 bit` signal-relative penalty (`6.767` vs `6.238 bit·ms`)**, because it kept `M(3)` unclamped (`≤67 LSB`) and relieved `ColTIA(49)` saturation.
3. **Why `1k/1k` (50% Authority) Is Essential for 9-Bit Performance:** Comparing `r38` (`Card 1, 1k/2.2k, 1.0x`) directly against `r33` (`Card 2, 1k/1k, 1.0x`) — both starting from nearly identical warm uncompensated baselines (`5.774` vs `6.000 bit·ms`) — shows a **`-2.785 bit·ms` performance gap (`6.238` vs `9.023 bit·ms`)** caused directly by `1k/2.2k` forcing both `M(3)` and `M(8)` into `±90 LSB` saturation.
4. **Next Hardware Step:** Card 1 has **all 6 columns verified healthy** (`M(3)`, `Sigmoid 4`, `M(8)`, `Sigmoid 10`, `M(33)`, and `2.2k` resistors). Replacing Card 1's `2.2kΩ` summing resistors with **`1kΩ` (`1k/1k` symmetric summing)** and re-testing with the restored original `1.0x` full-swing `M(33)` matrices in Card 1's `6.5–7.5 ms` window is directly predicted to unlock Card 1's unclamped `~8.5–9.0 bit·ms` regime.

---

## 3. Figures

![Card 1 r38 Full-Swing Timeline](../temporal_5strata/reports_card1_r38_fullswing_master/fig1_r38_timeline_enob.png)

![Master 5-Campaign Comparison](../temporal_5strata/reports_card1_r38_fullswing_master/fig2_master_5run_comparison.png)

![Card 1 r38 Matrix 3 MSB Weights](../temporal_5strata/reports_card1_r38_fullswing_master/fig3_r38_m3_msb_weights.png)

![Card 1 r38 Matrix 8 MSB Weights](../temporal_5strata/reports_card1_r38_fullswing_master/fig4_r38_m8_msb_weights.png)
"""
    MD_PATH.write_text(md_text)

    # --- Compile 6-Page Publication PDF ---
    with PdfPages(PDF_PATH) as pdf:
        # Page 1: Executive Summary + Master 5-Run Table
        fig = plt.figure(figsize=(11.69, 8.27), dpi=150)
        fig.text(0.05, 0.935, "Inverted MAML Report (r38) & Master Cross-Board Synthesis: Card 1 (1k/2.2k) vs Card 2 (1k/1k)",
                 fontsize=13.2, fontweight="bold")
        fig.text(0.05, 0.90, "Date: 2026-12-17 | Original 1.0x Full-Swing M(33) on Card 1 (6.5–7.5 ms) & Complete 5-Campaign Comparison",
                 fontsize=9.3, color="#444")

        concl_txt = (
            "MASTER SYNTHESIS CONCLUSIONS (5 PHYSICAL SILICON CAMPAIGNS, 100% REAL HARDWARE):\n"
            "1. Board Individuality: Card 1's M(8) sweet spot sits at 6.5–7.5 ms (+1.5 ms later than Card 2's 5.0–6.0 ms).\n"
            "   Running Card 1 at 5.0–6.0 ms (r34/r35) hit an M(8) gain null and collapsed; shifting to 6.5–7.5 ms fixed it.\n"
            "2. Olle's 0.5x Half-Swing Hypothesis Proven: On 1k/2.2k, r37 (0.5x) beat r38 (1.0x) by +0.529 bit·ms in TRUE\n"
            "   signal-relative ENOB (6.767 vs 6.238 bit·ms) because M(3) stayed unclamped (≤67 LSB) vs ±90 LSB in r38.\n"
            "3. Causal 2-Layer M(3) Verified on Second PCB: In r38 (1.0x, 6.5–7.5 ms), centering M(3) dropped ENOB by\n"
            "   -0.645 bit·ms mean (-0.739 peak in B05) across all 4 warm blocks — confirming U1$CBB1.4 sign-fix on Card 1.\n"
            "4. Hardware Verdict (1k/2.2k vs 1k/1k): Starting from nearly identical warm OFF baselines (~5.8–6.0 bit·ms),\n"
            "   Card 2 (1k/1k, 50% authority) reached 9.023 bit·ms unclamped (≤35 LSB), while Card 1 (1k/2.2k, 31%)\n"
            "   clamped both layers at ±90 LSB at 6.238 bit·ms. Soldering 1k/1k on Card 1 is the clear next step."
        )
        fig.text(0.05, 0.56, concl_txt, fontsize=8.8, family="monospace",
                 bbox=dict(boxstyle="round,pad=0.6", facecolor="#f5f8fc", edgecolor="#aac4e0"))

        cols = ["Campaign", "Board / Atten", "M33", "Window", "Warm OFF", "FRZ Raw", "SigRel", "Lift", "Δ(M3)", "M3/M8 max"]
        tdata = [
            ["r33 (Champ)", "Card 2 (1k/1k)", "1.0x", "5.0–6.0ms", f"{c2_off:.3f}", f"{c2_frz:.3f}", f"{c2_frz:.3f}", f"{c2_lift:+.3f}", f"{c2_dm3:+.3f}", "≤35 / ≤35"],
            ["r34 (Null)", "Card 1 (1k/2.2k)", "1.0x", "5.0–6.0ms", "5.270", "3.710", "3.710", "-1.560", "—", "90 / 90"],
            ["r35 (Null)", "Card 1 (1k/2.2k)", "0.5x", "5.0–6.0ms", "8.220", "5.320", "4.320", "-2.900", "—", "90 / 52"],
            ["r37 (Half)", "Card 1 (1k/2.2k)", "0.5x", "6.5–7.5ms", f"{r37_off:.3f}", f"{r37_frz:.3f}", f"{r37_sr:.3f}", f"{r37_lift:+.3f}", f"{r37_dm3:+.3f}", "67 / 90"],
            ["r38 (Full)", "Card 1 (1k/2.2k)", "1.0x", "6.5–7.5ms", f"{r38_off:.3f}", f"{r38_frz:.3f}", f"{r38_frz:.3f}", f"{r38_lift:+.3f}", f"{r38_dm3:+.3f}", "90 / 90"],
        ]
        ax_t = fig.add_axes([0.05, 0.12, 0.90, 0.38])
        ax_t.axis("off")
        tbl = ax_t.table(cellText=tdata, colLabels=cols, loc="center", cellLoc="center")
        tbl.auto_set_font_size(False)
        tbl.set_fontsize(8.4)
        tbl.scale(1.0, 1.75)
        for (r, c), cell in tbl.get_celld().items():
            if r == 0:
                cell.set_facecolor("#1f4e78")
                cell.set_text_props(color="white", fontweight="bold")
            elif r == 1:
                cell.set_facecolor("#e6f7e6")
                cell.set_text_props(fontweight="bold")
            elif r in (4, 5):
                cell.set_facecolor("#e6f0fa")
        pdf.savefig(fig)
        plt.close(fig)

        # Page 2: r38 Block-by-Block Table
        fig = plt.figure(figsize=(11.69, 8.27), dpi=150)
        fig.text(0.05, 0.92, "Card 1 r38 (1k/2.2k, Original 1.0x Full-Swing M33, 6.5–7.5 ms): Block-by-Block Breakdown",
                 fontsize=13, fontweight="bold")
        cols2 = ["Block", "OFF (bit·ms)", "FRZ (bit·ms)", "Lift (FRZ−OFF)", "M3C (bit·ms)", "Δ(M3)", "M3 max", "M8 max", "ClkDr"]
        tdata2 = [
            [b["block_id"], f"{b['off_enob']:.3f}", f"{b['frz_enob']:.3f}", f"{b['lift_frz_vs_off']:+.3f}",
             f"{b['m3c_enob']:.3f}", f"{b['delta_m3']:+.3f}", f"{b['m3_max_abs_lsb']:.0f}",
             f"{b['m8_max_abs_lsb']:.0f}", str(b["refclk_max_drift_lsb"])]
            for b in bs38
        ]
        tdata2.append(["B02–B05 Mean", f"{r38_off:.3f}", f"{r38_frz:.3f}", f"{r38_lift:+.3f}", f"{r38_m3c:.3f}", f"{r38_dm3:+.3f}", "90", "90", "0"])
        ax_t2 = fig.add_axes([0.06, 0.40, 0.88, 0.44])
        ax_t2.axis("off")
        tbl2 = ax_t2.table(cellText=tdata2, colLabels=cols2, loc="center", cellLoc="center")
        tbl2.auto_set_font_size(False)
        tbl2.set_fontsize(9.2)
        tbl2.scale(1.0, 1.9)
        for (r, c), cell in tbl2.get_celld().items():
            if r == 0:
                cell.set_facecolor("#8b1e1e")
                cell.set_text_props(color="white", fontweight="bold")
            elif r == 6:
                cell.set_facecolor("#fde8e8")
                cell.set_text_props(fontweight="bold")
        pdf.savefig(fig)
        plt.close(fig)

        # Pages 3-6: Full-page figures
        for img_p in (f1, f2, f3, f4):
            fig = plt.figure(figsize=(11.69, 8.27), dpi=150)
            ax = fig.add_axes([0.02, 0.02, 0.96, 0.96])
            ax.imshow(plt.imread(img_p))
            ax.axis("off")
            pdf.savefig(fig)
            plt.close(fig)

    print(f"[+] Report 2 + Master Synthesis MD  -> {MD_PATH}")
    print(f"[+] Report 2 + Master Synthesis PDF -> {PDF_PATH}")


if __name__ == "__main__":
    main()
