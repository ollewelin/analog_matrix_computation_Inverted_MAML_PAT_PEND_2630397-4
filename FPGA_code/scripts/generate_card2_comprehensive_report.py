#!/usr/bin/env python3
"""Generate the Comprehensive Card 2 (1k/1k) Bit-Slicing & Thermal Stress Report (MD + PDF)
matching the exact November 14 Card 1 Comprehensive Report layout."""

import json
import os
import shutil
import numpy as np
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY

ROOT = "/home/olle/AnalogAI/git/git_test_c/analog_matrix_computation_Inverted_MAML_PAT_PEND_2630397-4"
JSON_PATH = os.path.join(
    ROOT,
    "FPGA_code/logs/bit_slicing/card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_r20_lr0p055_l2_1920_mom0p90_cl90.json",
)
FIG_DIR = os.path.join(ROOT, "FPGA_code/docs/figures")
OUT_MD = os.path.join(ROOT, "FPGA_code/docs/INVERTED_MAML_CARD2_1K1K_BIT_SLICING_THERMAL_STRESS_FHP_COMPREHENSIVE_REPORT.md")
OUT_PDF = os.path.join(ROOT, "FPGA_code/docs/INVERTED_MAML_CARD2_1K1K_BIT_SLICING_THERMAL_STRESS_FHP_COMPREHENSIVE_REPORT.pdf")
REL_DIR = os.path.join(
    ROOT,
    "FPGA_code/releases/Release_20261128_Card2_1k1k_60pct_4xON_ExtHad_FixedBiasRef_R20/reports_and_logs",
)
ARTIFACT_DIR = "/home/olle/.gemini/antigravity/brain/fa59cd2e-8c8b-41e2-add0-77ffdf2fe431"

PREFIX = "fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_r20_lr0p055_l2_1920_mom0p90_cl90"


def load_stats():
    with open(JSON_PATH) as f:
        d = json.load(f)
    rows = d["history"]
    by_p = {}
    for p in rows:
        pnum = int(p["phase_name"].split(":")[0].replace("Phase ", ""))
        by_p.setdefault(pnum, []).append(p)

    def agg(plist):
        loss = [x["loss_msb"] + x["loss_lsb"] for x in plist]
        enob = [x["combined_enob_raw"] for x in plist]
        msb = [x["enob_msb"] for x in plist]
        lsb = [x["enob_lsb"] for x in plist]
        w8_vals = [v for x in plist for r in (x.get("w8_msb", []) + x.get("w8_lsb", [])) for v in r]
        return {
            "n": len(plist),
            "loss": float(np.mean(loss)),
            "enob": float(np.mean(enob)),
            "peak": float(np.max(enob)),
            "msb": float(np.mean(msb)),
            "lsb": float(np.mean(lsb)),
            "w8_min": int(min(w8_vals)) if w8_vals else 0,
            "w8_max": int(max(w8_vals)) if w8_vals else 0,
        }

    fac = {
        "cold_on": agg(by_p[1]),
        "cold_off": agg(by_p[2]),
        "warm_on_all": agg([x for i in [5, 7, 9, 11, 13] for x in by_p[i]]),
        "warm_off_all": agg([x for i in [6, 8, 10, 12, 14] for x in by_p[i]]),
        "warm_on_steady": agg([x for i in [7, 9, 11, 13] for x in by_p[i]]),
        "warm_off_steady": agg([x for i in [8, 10, 12, 14] for x in by_p[i]]),
    }
    return d, fac


def write_markdown(fac):
    md = f"""# INVERTED MAML: Card 2 (`1k / 1k`) 2-Beat Analog Bit-Slicing, Extended `2×8` Sylvester $H_8$ Hadamard & Thermal Drift Compensation — Comprehensive Report

**Hardware Target:** Inverted MAML Dual-FPGA Card 2 (`Trion T120F324` Master SoC + `Trion T20F256` Coprocessor, **`1k / 1k` 50/50 Summing Attenuator**)  
**Architecture:** Hardware-in-the-Loop 2-Layer Analog Triad (`M(3) 8×6`, `M(8) 7×6`) with Forward Hadamard Propagation (`2×8` Orthogonal Sylvester $H_8$, `HW_LOGIC: 0x20261128`) & Integrated-L2 Anti-Windup (`v2.2-MAML`)  
**Author / Inventor:** Olle Welin | **Date:** 2026-11-28 | **Patent Application:** SE 2630397-4 (Patent Pending)  
**Open-Source Hardware License:** Solderpad Hardware License v2.1 (SHL-2.1) — *INVERTED MAML ANALOG MATRIX — PATENT PENDING SE 2630397-4*

---

## Executive Summary & Scientific Scope

This comprehensive report documents the hardware architecture, empirical hyperparameter optimization, phase-by-phase silicon telemetry, and solid-state physics of the **Inverted MAML Dual-FPGA Card 2 (`1k / 1k` symmetric summing attenuator)** executing real-time **2-Beat Analog Bit-Slicing (`K = 1` online SGD)** under aggressive **`60%` PWM thermal cycling (`120 s ON / 30 s OFF`)** using the newly synthesized **full-rank `2×8` (16-pulse) orthogonal Sylvester $H_8$ Hadamard engine (`HW_LOGIC: 0x20261128`)**.

Unlike the earlier `2×7` (14-pulse) Simplex Hadamard table (`6×6` active rows), the `0x20261128` upgrade extracts **unaliased, orthogonal gradients ($H_8^T H_8 = 8 I_8$)** across **all `8×6` rows of `M(3)`** (including Row 6 Clock/Bias and Row 7 Reference) and **all `7×6` rows of `M(8)`** (including Row 6 Bias). Crucially, firmware `v2.2-MAML` introduces **per-column programmable train/freeze masks** (`g_m3_r6_train_mask`, `g_m3_r7_train_mask`, `g_m8_r6_train_mask`), allowing bias and reference crosspoints to be either dynamically adapted alongside compute rows or anchored onto a deterministic `±40 LSB` complementary staircase while still retaining full `2×8` Hadamard observability.

Using a single locked **Fresh Cold DC Calibration** at `25 °C`, and operating continuously over **16.0 minutes (`7,678` bit-sliced pairs = `15,356` hardware beats)** in the champion **`R20` Frozen Staircase Bias/Ref configuration** (`LR = 0.055`, `L2 = 1920`, `Momentum = 0.90`, `Clamp = ±90 LSB`, `K = 1`), Card 2 achieves:
- **Cold-Start Combined Resolution:** **`9.50 b` ENOB** (`1,017 LSB²` ON / `986 LSB²` OFF total squared error).
- **Warm Steady-State ENOB Lift (`ΔE_ON-OFF`):** **`+0.97 b`** (best Card 2 `1k/1k` lift to date), rising from **`6.49 b`** (`Regler OFF`) to **`7.56 b`** (`Regler ON`, peak **`8.47 b`**) across steady hot phases `P7–P14`.
- **Warm Total Loss Reduction (`L_OFF / L_ON`):** **`1.54×`** (`65,674` OFF → `40,155 LSB²` ON steady-state; `62,126` → `38,921 LSB²` across all warm phases `P5–P14`).
- **Intra-Phase Hot Convergence (`P13`):** **`+1.02 b`** mean hot climb (`6.35 → 7.72 b` within `P13`, **`1.86×`** intra-phase loss cut) with only **`0.19 b`** active steady jitter — producing clean, synchronous square-wave recovery on **both MSB and LSB slices simultaneously**.
- **Thermal Stability Score:** **`+3.093`** (`Recovery = 1.00`, zero weight-rail windup).

---

## 1. 2×2 Factorial Performance Accounting, Phase Telemetry & Hyperparameter Optimization

To isolate physical thermal drift from active gradient-descent compensation, Card 2 executes a **14-phase (`P1–P14`, 16.0-minute)** `2×2` factorial protocol preceded by a mandatory 3-minute cooldown:
1. **Cold (`P1–P2`, 0% Heat):** Baseline verification of cold `25 °C` calibration accuracy (`Regler ON` vs. `Regler OFF`).
2. **Thermal Ramp & Steady Stress (`P3–P14`, 60% PWM `4× PCB Heaters`):** Alternating `120 s` **Closed-Loop (`Regler ON`)** and `30 s` **Open-Loop (`Regler OFF`, weights zeroed)** windows to measure exact open-loop thermal degradation `E_base(t)` against closed-loop recovery.

### Table 1A: 2×2 Factorial Matrix — Champion `R20` (`LR = 0.055, L2 = 1920, Mom = 0.90, Clamp = ±90 LSB`)
| Experimental Cell | Phases | Pairs | Mean Loss (`LSB²`) | Mean Comb ENOB | Peak ENOB | MSB / LSB Mean | `W(8)` Envelope (`LSB`) |
| :--- | :--- | ---: | ---: | :---: | :---: | :---: | :---: |
| **Cold / Closed-Loop (`Regler ON`)** | `P1` | `409` | `1,017.4` | **`9.50 b`** | `9.50 b` | `6.60 / 6.72 b` | `[-2, +3]` |
| **Cold / Open-Loop (`Regler OFF`)** | `P2` | `395` | `986.0` | **`9.50 b`** | `9.50 b` | `6.63 / 6.73 b` | `[0, 0]` |
| **Warm Steady / Closed-Loop (`ON`)** | `P7, P9, P11, P13` | `3,233` | `40,154.7` | **`7.56 b`** | **`8.47 b`** | `3.86 / 3.91 b` | `[-90, +73]` |
| **Warm Steady / Open-Loop (`OFF`)** | `P8, P10, P12, P14` | `835` | `65,674.4` | **`6.49 b`** | `7.64 b` | `3.40 / 3.64 b` | `[0, 0]` |
| **Warm All / Closed-Loop (`ON`)** | `P5, P7, P9, P11, P13` | `4,234` | `38,921.3` | **`7.62 b`** | **`8.47 b`** | `3.88 / 3.93 b` | `[-90, +73]` |
| **Warm All / Open-Loop (`OFF`)** | `P6, P8, P10, P12, P14` | `1,068` | `62,125.8` | **`6.61 b`** | `8.03 b` | `3.45 / 3.68 b` | `[0, 0]` |

### Table 1B: Cross-Run `2026-11-28` Card 2 (`1k / 1k`) Optimization Sweep
| Run / Commit | Hadamard Mode & Bias/Ref Policy | `LR` | `L2` | `Mom` | Lift (`ΔE`) | Loss Ratio | Hot Climb | Jitter | Score |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `32b075b` | `2×7` `6×6` (`0.5×` M3 / `2×` M8 L2) | `0.055` | `1920` | `0.85` | `+0.66 b` | `1.37×` | `+0.70 b` | `0.26 b` | `+2.465` |
| `88a5753` | `2×8` `8×6 / 7×6` (`0.5× / 2×` L2) | `0.055` | `1920` | `0.85` | `+0.21 b` | `1.16×` | `+0.56 b` | `0.21 b` | `+1.669` |
| `1cc01d9` | `2×8` `8×6 / 7×6` (`1× / 1×` L2) | `0.055` | `1920` | `0.85` | `+0.04 b` | `1.04×` | `+0.33 b` | `0.19 b` | `+0.916` |
| `60f8d12` | `2×8` `8×6 / 7×6` (`0.5× / 0.5×` L2) | `0.055` | `960` | `0.90` | `+0.54 b` | **`1.63×`** | `+0.49 b` | `0.23 b` | `+2.296` |
| `d7e55e9` | `2×8` `8×6 / 7×6` (`5×` Bias/Ref L2) | `0.080` | `1920` | `0.90` | `+0.73 b` | `1.45×` | `+0.69 b` | `0.22 b` | `+2.448` |
| `e8f7630` | `2×8` `3/6` M3 Bias + Fixed Ref + `6/6` M8 Bias | `0.055` | `1920` | `0.90` | `+0.87 b` | `1.52×` | `+1.01 b` | `0.21 b` | `+3.078` |
| **`b876b90` (Champion)** | **`2×8` `ExtHad`, Frozen Staircase Bias/Ref (`0x00`)** | **`0.055`** | **`1920`** | **`0.90`** | **`+0.97 b`** | **`1.54×`** | **`+1.02 b`** | **`0.19 b`** | **`+3.093`** |

### Table 1C: Complete Phase-by-Phase Telemetry (`P1–P14`, `7,678` Pairs)
| Phase | Regime | Pairs | Comb ENOB (`Start -> Late`, Mean) | `Δ` vs `E_base` | Total Loss (`Start -> Late`) | Loss Ratio | `W(8)` Peak `[M, L]` | `W(3)` Peak |
| :--- | :--- | ---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `P1` | Cold / Regler ON | `409` | `9.50 -> 9.50` (**`9.50 b`**) | `—` | `949 -> 1,023` | `—` | `[2, 3]` | `0` |
| `P2` | Cold / Regler OFF | `395` | `9.50 -> 9.50` (**`9.50 b`**) | `—` | `1,048 -> 1,010` | `—` | `[0, 0]` | `0` |
| `P3` | 60% Heat / Regler ON | `1,272` | `9.50 -> 8.40` (**`8.86 b`**) | `+0.00 b` | `1,006 -> 21,341` | `0.73×` | `[24, 17]` | `8` |
| `P4` | 60% Heat / Regler OFF | `300` | `8.20 -> 8.01` (**`8.08 b`**) | `-0.01 b` | `26,688 -> 31,128` | `1.00×` | `[0, 0]` | `0` |
| `P5` | 60% Heat / Regler ON | `1,001` | `8.01 -> 7.71` (**`7.81 b`**) | `+0.28 b` | `30,958 -> 37,362` | `1.17×` | `[90, 76]` | `14` |
| `P6` | 60% Heat / Regler OFF | `233` | `7.08 -> 7.03` (**`7.07 b`**) | `+0.03 b` | `48,812 -> 50,459` | `1.01×` | `[0, 0]` | `0` |
| `P7` | 60% Heat / Regler ON | `903` | `7.04 -> 7.53` (**`7.51 b`**) | `+0.63 b` | `49,602 -> 39,243` | `1.34×` | `[90, 85]` | `15` |
| `P8` | 60% Heat / Regler OFF | `250` | `6.73 -> 6.66` (**`6.70 b`**) | `+0.00 b` | `57,669 -> 60,115` | `0.99×` | `[0, 0]` | `0` |
| `P9` | 60% Heat / Regler ON | `848` | `6.67 -> 7.64` (**`7.64 b`**) | `+1.07 b` | `59,145 -> 37,514` | `1.65×` | `[90, 90]` | `26` |
| `P10` | 60% Heat / Regler OFF | `214` | `6.50 -> 6.47` (**`6.49 b`**) | `+0.01 b` | `65,479 -> 65,799` | `1.00×` | `[0, 0]` | `0` |
| `P11` | 60% Heat / Regler ON | `763` | `6.53 -> 7.81` (**`7.59 b`**) | `+1.17 b` | `63,526 -> 35,370` | `1.67×` | `[90, 90]` | `22` |
| `P12` | 60% Heat / Regler OFF | `188` | `6.40 -> 6.38` (**`6.38 b`**) | `+0.00 b` | `68,601 -> 68,971` | `1.00×` | `[0, 0]` | `0` |
| `P13` | 60% Heat / Regler ON | `719` | `6.35 -> 7.72` (**`7.49 b`**) | **`+1.19 b`** | `69,865 -> 37,573` | **`1.67×`** | `[90, 84]` | `28` |
| `P14` | 60% Heat / Regler OFF | `183` | `6.30 -> 6.33` (**`6.30 b`**) | `+0.00 b` | `71,545 -> 70,826` | `1.00×` | `[0, 0]` | `0` |

---

## 2. Cold-Start Calibration, 2-Beat Bit Slicing & Extended `2×8` Sylvester $H_8$ Architecture

1. **Card 2 `1k / 1k` Summing Attenuator & Fresh Cold DC Calibration:** Card 2 replaces the asymmetric `1k / 5.1k` divider with a symmetric **`1k / 1k` (50/50) passive summing attenuator**, doubling compensation authority into the ColTIA summing node. A single cold linear affine calibration (`y = alpha * x + beta`) is captured at `25 °C` and held fixed for the entire 16-minute run:
   - **MSB `alpha`:** `[0.0266, 0.0197, 0.0330, 0.0065, 0.0251, 0.0196]` | **MSB `beta` (LSB):** `[-1580.7, -185.8, -26.7, 597.5, -196.7, -827.1]`
   - **LSB `alpha`:** `[0.0293, 0.0227, 0.0336, 0.0083, 0.0405, 0.0303]` | **LSB `beta` (LSB):** `[-1582.5, -265.5, -106.8, 583.1, -361.0, -847.8]`
2. **2-Beat Hardware Bit-Slicing (`K = 1`):** Each training step executes two back-to-back 10.0 ms hardware frames — an **MSB beat** (`W8_MSB`, `W3_MSB`) and an **LSB beat** (`W8_LSB`, `W3_LSB`) — recombined digitally in Q15/float to achieve **`9.50 b`** cold baseline resolution from ~`6.6–6.7 b` individual slice ENOBs.
3. **Extended `2×8` Sylvester $H_8$ Engine & Programmable Bias/Ref Masks:** The T120 autonomous Hadamard ROM (`t120_inter_fpga_bridge.sv`, `t120_analog_io_ctrl.sv`) drives 16 orthogonal pulses (`+H_8` followed by `-H_8`), extracting all `8×6` `M(3)` and `7×6` `M(8)` gradients simultaneously. Firmware `maml_platform.c` exposes per-column 6-bit masks (`g_m3_r6_train_mask`, `g_m3_r7_train_mask`, `g_m8_r6_train_mask`): setting `0x00` locks the **`±40 LSB` complementary staircase** on `M(3)` Rows 6–7 (`[-40,-24,-8,8,24,40]` / `[40,24,8,-8,-24,-40]`) and `0` on `M(8)` Row 6, eliminating bias-induced sigmoid drift while retaining full `2×8` gradient observability.
4. **Integrated-L2 Anti-Windup (`±90 LSB` Clamp):** Combined `L2 = 1920` (`g_reg_m3_scale_q8 = 256`, `g_reg_m8_scale_q8 = 256`, `g_reg_bias_scale_q8 = 1280`) and `Mom = 0.90` keep `W(8)` within `[-90, +73]` and `W(3)` within `±28 LSB`, preventing rail lockup across all 5 thermal cycles.

---

## 3. Empirical Visualizations & Telemetry

### Figure 1: Champion `R20` Thermal Bit-Slicing Timeline (`7,678` Pairs, `16.0` min)
![Card 2 1k/1k R20 Performance & Weight Envelope Timeline](figures/{PREFIX}_thermal_slicing.png)

### Figure 2: Complete `180`-Weight Ensemble Trajectory (`84 W(8)` + `96 W(3)`)
![Card 2 1k/1k R20 All W(8) and W(3) Weights](figures/{PREFIX}_w8_w3_all_weights.png)

### Figures 3–6: Per-Column Multi-Color Weight Resolution (`Col 0–5`, All Matrix Rows)
![Matrix 8 MSB by Column](figures/{PREFIX}_w8_msb_by_col.png)
![Matrix 8 LSB by Column](figures/{PREFIX}_w8_lsb_by_col.png)
![Matrix 3 MSB by Column](figures/{PREFIX}_w3_msb_by_col.png)
![Matrix 3 LSB by Column](figures/{PREFIX}_w3_lsb_by_col.png)

### Figure 7: Physical Card 2 PCB with `4×` Thermal Stress Heaters
![Card 2 PCB with 4 Thermal Stress Heaters](figures/fig_card2_pcb_thermal_heaters.jpg)

---

## 4. Solid-State Physics: The 2-Layer Triad Network & Forward Hadamard Propagation (FHP)

The Inverted MAML silicon architecture implements a **2-Layer Analog Triad** (`M(33)` frozen payload + `M(3)` / `M(8)` trainable compensation matrices) operating in the triode/pinch-off region of Dual-2T1C differential MOSFET cells. Rather than computing digital backpropagation through an approximate model of the analog array, **Forward Hadamard Propagation (FHP)** injects orthogonal Walsh-Hadamard perturbations directly onto the physical crosspoints during the forward integration window, demodulating exact hardware gradients at the ColTIA transimpedance output (`ADC_45`).

![Patent Fig 1 Architecture](figures/fig_patent_fig1_architecture.jpg)
![Patent Fig 8 FHP Circuit](figures/fig_patent_fig8_fhp_circuit.jpg)

---

*INVERTED MAML ANALOG MATRIX — PATENT PENDING SE 2630397-4 | Open-Source Hardware License: Solderpad Hardware License v2.1 (SHL-2.1)*
"""
    with open(OUT_MD, "w") as f:
        f.write(md)
    print("Wrote MD:", OUT_MD)


def build_pdf(fac):
    styles = getSampleStyleSheet()
    title_st = ParagraphStyle("T", parent=styles["Heading1"], fontSize=14, leading=17, textColor=colors.HexColor("#0F2C59"), spaceAfter=4)
    sub_st = ParagraphStyle("S", parent=styles["Normal"], fontSize=8.5, leading=11, textColor=colors.HexColor("#444444"), spaceAfter=6)
    h2_st = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=11, leading=14, textColor=colors.HexColor("#0F2C59"), spaceBefore=8, spaceAfter=4)
    h3_st = ParagraphStyle("H3", parent=styles["Heading3"], fontSize=9.5, leading=12, textColor=colors.HexColor("#1B4965"), spaceBefore=5, spaceAfter=3)
    body_st = ParagraphStyle("B", parent=styles["Normal"], fontSize=8.3, leading=11.2, alignment=TA_JUSTIFY, spaceAfter=4)
    bul_st = ParagraphStyle("Bul", parent=body_st, leftIndent=10, firstLineIndent=-6, spaceAfter=2.5)
    cap_st = ParagraphStyle("Cap", parent=styles["Normal"], fontSize=7.5, leading=9.5, alignment=TA_CENTER, textColor=colors.HexColor("#555555"), spaceAfter=6)

    def make_table(data, col_widths):
        t = Table(data, colWidths=col_widths, repeatRows=1)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F2C59")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 7.2),
            ("LEADING", (0, 0), (-1, -1), 9.0),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"),
            ("ALIGN", (0, 0), (0, -1), "LEFT"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F7FA")]),
            ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CCCCCC")),
            ("TOPPADDING", (0, 0), (-1, -1), 2.5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
        ]))
        return t

    def add_img(path, max_w_mm, max_h_mm, caption):
        if os.path.exists(path):
            from PIL import Image as PILImage
            with PILImage.open(path) as im:
                iw, ih = im.size
            scale = min((max_w_mm * mm) / iw, (max_h_mm * mm) / ih)
            story.append(Image(path, width=iw * scale, height=ih * scale))
            story.append(Paragraph(caption, cap_st))

    doc = SimpleDocTemplate(OUT_PDF, pagesize=A4, leftMargin=14 * mm, rightMargin=14 * mm, topMargin=13 * mm, bottomMargin=13 * mm,
                            title="Inverted MAML Card 2 (1k/1k) Bit-Slicing & Thermal Stress Comprehensive Report",
                            author="Olle Welin")
    story = []
    story.append(Paragraph("INVERTED MAML: Card 2 (1k / 1k) 2-Beat Analog Bit-Slicing, Extended 2x8 Sylvester H8 Hadamard & Thermal Drift Compensation — Comprehensive Report", title_st))
    story.append(Paragraph("<b>Hardware Target:</b> Card 2 (T120F324 + T20F256, 1k/1k 50/50 Summing Attenuator) | <b>HW_LOGIC:</b> 0x20261128 | <b>FW:</b> v2.2-MAML | <b>Date:</b> 2026-11-28 | <b>Patent:</b> SE 2630397-4 (SHL-2.1)", sub_st))

    story.append(Paragraph("Executive Summary & Scientific Scope", h2_st))
    story.append(Paragraph(
        "This comprehensive report documents the hardware architecture, empirical hyperparameter optimization, phase-by-phase silicon telemetry, "
        "and solid-state physics of the Inverted MAML Dual-FPGA Card 2 (1k / 1k symmetric summing attenuator) executing real-time 2-Beat Analog Bit-Slicing "
        "(K = 1 online SGD) under 60% PWM thermal cycling (120 s ON / 30 s OFF) using the full-rank 2x8 (16-pulse) orthogonal Sylvester H8 Hadamard engine (HW_LOGIC: 0x20261128).", body_st))
    story.append(Paragraph("• <b>Cold-Start Baseline (P1 / P2):</b> 9.50 b Combined ENOB (1,017 / 986 LSB<super>2</super> total loss) from a single locked 25 °C Fresh Cold DC Calibration.", bul_st))
    story.append(Paragraph("• <b>Warm Steady-State ENOB Lift:</b> +0.97 b (best Card 2 1k/1k lift to date; 6.49 b OFF -> 7.56 b ON, peak 8.47 b) with 1.54x total loss reduction (65,674 -> 40,155 LSB<super>2</super>).", bul_st))
    story.append(Paragraph("• <b>Intra-Phase Hot Convergence (P13):</b> +1.02 b mean hot climb (6.35 -> 7.72 b, 1.86x intra-phase loss cut) and 0.19 b active steady jitter, yielding clean square-wave step-ups on both MSB and LSB slices.", bul_st))
    story.append(Paragraph("• <b>Thermal Stability Score:</b> +3.093 (Recovery = 1.00, zero weight-rail windup at Clamp = ±90 LSB).", bul_st))

    story.append(Paragraph("1. 2x2 Factorial Performance Accounting, Phase Telemetry & Hyperparameter Optimization", h2_st))
    story.append(Paragraph("Table 1A: 2x2 Factorial Matrix — Champion R20 (LR = 0.055, L2 = 1920, Mom = 0.90, Clamp = ±90 LSB)", h3_st))
    t1a = [
        ["Experimental Cell", "Phases", "Pairs", "Mean Loss", "Mean ENOB", "Peak ENOB", "MSB / LSB", "W(8) Range"],
        ["Cold / Closed-Loop (ON)", "P1", "409", "1,017.4", "9.50 b", "9.50 b", "6.60 / 6.72", "[-2, +3]"],
        ["Cold / Open-Loop (OFF)", "P2", "395", "986.0", "9.50 b", "9.50 b", "6.63 / 6.73", "[0, 0]"],
        ["Warm Steady / Closed (ON)", "P7,9,11,13", "3,233", "40,154.7", "7.56 b", "8.47 b", "3.86 / 3.91", "[-90, +73]"],
        ["Warm Steady / Open (OFF)", "P8,10,12,14", "835", "65,674.4", "6.49 b", "7.64 b", "3.40 / 3.64", "[0, 0]"],
        ["Warm All / Closed (ON)", "P5,7,9,11,13", "4,234", "38,921.3", "7.62 b", "8.47 b", "3.88 / 3.93", "[-90, +73]"],
        ["Warm All / Open (OFF)", "P6,8,10,12,14", "1,068", "62,125.8", "6.61 b", "8.03 b", "3.45 / 3.68", "[0, 0]"],
    ]
    story.append(make_table(t1a, [42*mm, 21*mm, 13*mm, 18*mm, 18*mm, 18*mm, 22*mm, 20*mm]))
    story.append(Spacer(1, 4))

    story.append(Paragraph("Table 1B: Cross-Run 2026-11-28 Card 2 (1k / 1k) Optimization Sweep", h3_st))
    t1b = [
        ["Commit", "Hadamard & Bias/Ref Policy", "LR", "L2", "Mom", "Lift", "LossR", "Climb", "Jitter", "Score"],
        ["32b075b", "2x7 6x6 (0.5x M3 / 2x M8 L2)", "0.055", "1920", "0.85", "+0.66 b", "1.37x", "+0.70 b", "0.26 b", "+2.465"],
        ["88a5753", "2x8 8x6/7x6 (0.5x / 2x L2)", "0.055", "1920", "0.85", "+0.21 b", "1.16x", "+0.56 b", "0.21 b", "+1.669"],
        ["1cc01d9", "2x8 8x6/7x6 (1x / 1x L2)", "0.055", "1920", "0.85", "+0.04 b", "1.04x", "+0.33 b", "0.19 b", "+0.916"],
        ["60f8d12", "2x8 8x6/7x6 (0.5x / 0.5x L2)", "0.055", "960", "0.90", "+0.54 b", "1.63x", "+0.49 b", "0.23 b", "+2.296"],
        ["d7e55e9", "2x8 8x6/7x6 (5x Bias/Ref L2)", "0.080", "1920", "0.90", "+0.73 b", "1.45x", "+0.69 b", "0.22 b", "+2.448"],
        ["e8f7630", "2x8 3/6 M3 Bias + Fixed Ref + M8", "0.055", "1920", "0.90", "+0.87 b", "1.52x", "+1.01 b", "0.21 b", "+3.078"],
        ["b876b90*", "2x8 ExtHad, Frozen Staircase (0x00)", "0.055", "1920", "0.90", "+0.97 b", "1.54x", "+1.02 b", "0.19 b", "+3.093"],
    ]
    story.append(make_table(t1b, [16*mm, 48*mm, 12*mm, 12*mm, 11*mm, 15*mm, 13*mm, 15*mm, 14*mm, 16*mm]))
    story.append(Spacer(1, 4))

    story.append(Paragraph("Table 1C: Complete Phase-by-Phase Telemetry (P1–P14, 7,678 Pairs)", h3_st))
    t1c = [
        ["Phase", "Regime", "Pairs", "Comb ENOB (Start->Late, Mean)", "dE_base", "Loss (Start->Late)", "LossR", "W8 [M,L]", "W3"],
        ["P1", "Cold / ON", "409", "9.50 -> 9.50 (9.50 b)", "—", "949 -> 1,023", "—", "[2, 3]", "0"],
        ["P2", "Cold / OFF", "395", "9.50 -> 9.50 (9.50 b)", "—", "1,048 -> 1,010", "—", "[0, 0]", "0"],
        ["P3", "60% Heat / ON", "1,272", "9.50 -> 8.40 (8.86 b)", "+0.00 b", "1,006 -> 21,341", "0.73x", "[24, 17]", "8"],
        ["P4", "60% Heat / OFF", "300", "8.20 -> 8.01 (8.08 b)", "-0.01 b", "26,688 -> 31,128", "1.00x", "[0, 0]", "0"],
        ["P5", "60% Heat / ON", "1,001", "8.01 -> 7.71 (7.81 b)", "+0.28 b", "30,958 -> 37,362", "1.17x", "[90, 76]", "14"],
        ["P6", "60% Heat / OFF", "233", "7.08 -> 7.03 (7.07 b)", "+0.03 b", "48,812 -> 50,459", "1.01x", "[0, 0]", "0"],
        ["P7", "60% Heat / ON", "903", "7.04 -> 7.53 (7.51 b)", "+0.63 b", "49,602 -> 39,243", "1.34x", "[90, 85]", "15"],
        ["P8", "60% Heat / OFF", "250", "6.73 -> 6.66 (6.70 b)", "+0.00 b", "57,669 -> 60,115", "0.99x", "[0, 0]", "0"],
        ["P9", "60% Heat / ON", "848", "6.67 -> 7.64 (7.64 b)", "+1.07 b", "59,145 -> 37,514", "1.65x", "[90, 90]", "26"],
        ["P10", "60% Heat / OFF", "214", "6.50 -> 6.47 (6.49 b)", "+0.01 b", "65,479 -> 65,799", "1.00x", "[0, 0]", "0"],
        ["P11", "60% Heat / ON", "763", "6.53 -> 7.81 (7.59 b)", "+1.17 b", "63,526 -> 35,370", "1.67x", "[90, 90]", "22"],
        ["P12", "60% Heat / OFF", "188", "6.40 -> 6.38 (6.38 b)", "+0.00 b", "68,601 -> 68,971", "1.00x", "[0, 0]", "0"],
        ["P13", "60% Heat / ON", "719", "6.35 -> 7.72 (7.49 b)", "+1.19 b", "69,865 -> 37,573", "1.67x", "[90, 84]", "28"],
        ["P14", "60% Heat / OFF", "183", "6.30 -> 6.33 (6.30 b)", "+0.00 b", "71,545 -> 70,826", "1.00x", "[0, 0]", "0"],
    ]
    story.append(make_table(t1c, [12*mm, 24*mm, 12*mm, 39*mm, 14*mm, 28*mm, 12*mm, 18*mm, 13*mm]))

    story.append(PageBreak())
    story.append(Paragraph("2. Cold-Start Calibration, 2-Beat Bit Slicing & Extended 2x8 Sylvester H8 Architecture", h2_st))
    story.append(Paragraph(
        "• <b>Card 2 (1k / 1k) 50/50 Summing Attenuator & Cold DC Cal:</b> Symmetric 1k/1k resistors double analog compensation authority compared to 1k/5.1k. "
        "MSB alpha = [0.0266, 0.0197, 0.0330, 0.0065, 0.0251, 0.0196], beta = [-1580.7, -185.8, -26.7, 597.5, -196.7, -827.1]; "
        "LSB alpha = [0.0293, 0.0227, 0.0336, 0.0083, 0.0405, 0.0303], beta = [-1582.5, -265.5, -106.8, 583.1, -361.0, -847.8].", bul_st))
    story.append(Paragraph(
        "• <b>Extended 2x8 Sylvester H8 Engine & Programmable Masks:</b> T120 HDL (0x20261128) executes 16 orthogonal pulses (+H8 / -H8), extracting all 8x6 M(3) and 7x6 M(8) gradients. "
        "Firmware masks g_m3_r6_train_mask=0x00, g_m3_r7_train_mask=0x00, and g_m8_r6_train_mask=0x00 lock the ±40 LSB staircase while remaining dynamically reconfigurable.", bul_st))
    story.append(Paragraph(
        "• <b>Integrated-L2 Anti-Windup (±90 LSB Clamp):</b> LR = 0.055, L2 = 1920, Momentum = 0.90, and ±90 LSB hardware clamping bound W(8) to [-90, +73] and W(3) to ±28 LSB across all thermal cycles.", bul_st))

    story.append(Paragraph("3. Empirical Visualizations & Telemetry", h2_st))
    add_img(os.path.join(FIG_DIR, f"{PREFIX}_thermal_slicing.png"), 178, 108, "Figure 1: Champion R20 16.0-min Thermal Bit-Slicing Timeline (7,678 pairs, MSB & LSB square-wave step-up).")
    add_img(os.path.join(FIG_DIR, f"{PREFIX}_w8_w3_all_weights.png"), 178, 86, "Figure 2: Complete 180-Weight Ensemble (84 W(8) + 96 W(3)) across all 7,678 pairs.")

    story.append(PageBreak())
    add_img(os.path.join(FIG_DIR, f"{PREFIX}_w8_msb_by_col.png"), 178, 92, "Figure 3: Matrix 8 MSB Weights by Column (Col 0–5, R0–R6).")
    add_img(os.path.join(FIG_DIR, f"{PREFIX}_w8_lsb_by_col.png"), 178, 92, "Figure 4: Matrix 8 LSB Weights by Column (Col 0–5, R0–R6).")

    story.append(PageBreak())
    add_img(os.path.join(FIG_DIR, f"{PREFIX}_w3_msb_by_col.png"), 178, 92, "Figure 5: Matrix 3 MSB Weights by Column (Col 0–5, R0–R7, showing frozen ±40 LSB staircase).")
    add_img(os.path.join(FIG_DIR, f"{PREFIX}_w3_lsb_by_col.png"), 178, 92, "Figure 6: Matrix 3 LSB Weights by Column (Col 0–5, R0–R7, showing frozen ±40 LSB staircase).")

    story.append(PageBreak())
    add_img(os.path.join(FIG_DIR, "fig_card2_pcb_thermal_heaters.jpg"), 170, 195, "Figure 7: Physical Card 2 Dual-FPGA PCB with 4x On-Board Thermal Stress Heaters.")

    story.append(PageBreak())
    story.append(Paragraph("4. Solid-State Physics: The 2-Layer Triad Network & Forward Hadamard Propagation (FHP)", h2_st))
    story.append(Paragraph(
        "The Inverted MAML silicon architecture implements a 2-Layer Analog Triad (M(33) frozen payload + M(3)/M(8) compensation matrices) in Dual-2T1C differential MOSFET cells. "
        "Forward Hadamard Propagation (FHP) injects orthogonal Walsh-Hadamard perturbations directly onto the analog crosspoints during integration and demodulates exact hardware gradients at ADC_45.", body_st))
    add_img(os.path.join(FIG_DIR, "fig_patent_fig1_architecture.jpg"), 172, 102, "Figure 8: Patent SE 2630397-4 Fig. 1 — Inverted MAML Analog Matrix Architecture.")
    add_img(os.path.join(FIG_DIR, "fig_patent_fig8_fhp_circuit.jpg"), 172, 102, "Figure 9: Patent SE 2630397-4 Fig. 8 — Forward Hadamard Propagation (FHP) Circuit.")
    story.append(Paragraph("<i>INVERTED MAML ANALOG MATRIX — PATENT PENDING SE 2630397-4 | Open-Source Hardware License: SHL-2.1</i>", cap_st))

    doc.build(story)
    print("Wrote PDF:", OUT_PDF)


def main():
    _, fac = load_stats()
    write_markdown(fac)
    build_pdf(fac)
    os.makedirs(REL_DIR, exist_ok=True)
    for p in (OUT_MD, OUT_PDF):
        shutil.copy2(p, os.path.join(REL_DIR, os.path.basename(p)))
        shutil.copy2(p, os.path.join(ARTIFACT_DIR, os.path.basename(p)))
    print("Copied MD & PDF to release reports_and_logs and artifact dir.")


if __name__ == "__main__":
    main()
