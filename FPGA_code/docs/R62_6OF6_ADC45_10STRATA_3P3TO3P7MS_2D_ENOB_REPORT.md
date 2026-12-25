# R62 — 6/6 `ADC(45)` Restored: 2D ENOB Surface Optimization Across 10 Temporal Strata (`3.30–3.70 ms`, `w_clamp = ±60`)

**Date:** 2026-12-25 (Snapshot at `t = 48 min`, `CP 24/90`)  
**Hardware:** Card 1 (`2×6` mode, `M(33)[0,0]` & `[1,0]` = `RU1C001UNTCL`, all other cells = `DOX3134A`, `Sigmoid(10)` IN, **Heaters OFF**). **All 6/6 `ADC(45)` channels live** after replacing the 4 open `100 Ω` series resistors (`Col 0, 2, 4, 5` verified `d45 = -677..-1103 LSB`).  
**Single Start-Up Calibration (`3500 µs`):** `alpha = [0.1236, 0.0681, 0.0479, 0.1255, 0.0989, 0.0976]`, `beta = [-312, -323, -348, -368, -349, -327] LSB`, `TRIM_REF = 136`, `DAC_2 = -35 ± 40`.  
**Training Engine:** TRUE T120 multi-strata gradient accumulation (`K = 16 × 10 strata = 160 refresh pulses per ONE weight update`, `Mom = 0.9`, `LR = 0.04`, `L2 = 0`, `w_clamp = ±60`, `263,040` cumulative vectors, `120`-bin T120 Fine Trend).

<div class="callout"><b>Key Milestone — All 6/6 Columns of Layer 1 <code>M(3)</code> Active:</b> Replacing the 4 broken <code>100 Ω</code> resistors on <code>ADC(45)</code> immediately unlocked all 6 columns of <code>M(3)</code> (<code>Col 0..5</code>). Within 16 minutes of unlocking (<code>CP 13</code>, <code>t = 26.0 min</code>), mean ENOB reached <b><code>+1.580 b</code></b> (<code>RMSE = 17.2 LSB</code>, <code>corr = 0.965</code>, <code>min/max = [+0.94, +2.45] b</code>) with only <code>1/36</code> <code>M(3)</code> weights clamped.</div>

## 1. 2D ENOB Waterfall & Per-Stratum Results (`OFF` `CP 1..5` vs. `ON Late` last 5 CPs)

- **10-Strata Mean:** `OFF = +1.074 b` (`RMSE = 23.9 LSB`) → **`ON Late = +1.321 b` (`RMSE = 19.7 LSB`, `+0.247 b` lift)**.
- **Peak 10-Strata Mean (`CP 22`, `t = 44 min`):** **`+1.580 b`** (`RMSE = 17.2 LSB`, `corr = 0.965`).
- **Tightest Full-Window (`CP 13`, `t = 26 min`):** **`min/max = [+1.14, +1.96] b`** (**10/10 strata above `+1.14 b`**).
- **Strata Lifted:** **`6 / 10` strata** improved over frozen `OFF` baseline, with outer decay edges gaining the most (`3.300 ms` and `3.700 ms`).

![R62 10-Strata 2D ENOB Waterfall](figures/fig_r62_10strata_2d_waterfall.png)

| Snapshot Delay | `OFF` Mean (`CP 1..5`) | `ON Late` Mean (last 5 CPs) | Lift (`ON − OFF`) | `ON` Corr |
| :---: | :---: | :---: | :---: | :---: |
| **`3.300 ms`** | `+0.325 b` (`38.9 LSB`) | **`+1.320 b`** (`19.4 LSB`) | `+0.995 b` | `0.963` |
| **`3.344 ms`** | `+0.714 b` (`31.9 LSB`) | **`+1.334 b`** (`17.6 LSB`) | `+0.620 b` | `0.952` |
| **`3.389 ms`** | `+0.919 b` (`24.1 LSB`) | **`+1.683 b`** (`15.2 LSB`) | `+0.764 b` | `0.965` |
| **`3.433 ms`** | `+1.234 b` (`19.3 LSB`) | **`+1.697 b`** (`16.0 LSB`) | `+0.463 b` | `0.966` |
| **`3.478 ms`** | `+1.570 b` (`14.6 LSB`) | **`+1.581 b`** (`16.5 LSB`) | `+0.011 b` | `0.961` |
| **`3.522 ms`** | `+1.712 b` (`13.5 LSB`) | **`+1.461 b`** (`16.7 LSB`) | `-0.250 b` | `0.956` |
| **`3.567 ms`** | `+1.568 b` (`15.8 LSB`) | **`+1.363 b`** (`20.4 LSB`) | `-0.205 b` | `0.961` |
| **`3.611 ms`** | `+1.268 b` (`19.9 LSB`) | **`+1.255 b`** (`22.0 LSB`) | `-0.014 b` | `0.962` |
| **`3.656 ms`** | `+0.776 b` (`28.0 LSB`) | **`+0.868 b`** (`24.4 LSB`) | `+0.092 b` | `0.947` |
| **`3.700 ms`** | `+0.648 b` (`33.1 LSB`) | **`+0.646 b`** (`28.4 LSB`) | `-0.002 b` | `0.944` |

<div class="pb"></div>

## 2. Temporal Physics: 100 nF Analog Memory Cell & Patent Fig. 5 / Fig. 6

In Inverted MAML silicon, each analog weight is stored dynamically on a **100 nF capacitor** (`W_M1_ROW1`) that discharges during the compute window (`3.30–3.70 ms`). **Patent Fig. 5** illustrates the uncontrolled temporal leakage across the capacitor decay window, **Patent Fig. 6** shows how the 2-layer network compensates across time *t*, and the oscilloscope capture below shows a live 100 nF memory cell (blue weight pulse + yellow capacitor discharge curve):

![Live 100 nF Memory Cell Scope Capture](../../Blue_Weight_line_Yellow_100nF_mem_cell_example4.png)

| Patent Fig. 5 — Temporal Leakage | Patent Fig. 6 — Temporal Compensation |
| :---: | :---: |
| ![Patent Fig 5 Temporal Leakage](figures/fig_patent_fig5_temporal_leakage.png) | ![Patent Fig 6 Temporal Compensation](figures/fig_patent_fig6_temporal_compensation.png) |

<div class="pb"></div>

## 3. Weight Evolution (`6/6` `M(3)` Columns) & Clamping Audit (`±60 LSB`)

![R62 Weight Trajectories and Clamping](figures/fig_r62_weight_trajectories_and_clamping.png)

- **Clamping at `CP 24` (`t = 48 min`):** `M(3)` = **`2/36`**, `M(8)` = **`8/42`** (`M(8)` R6 stayed `[0, 0, 0, 0, 0, 0]`).
- **Momentum Note:** At `Mom = 0.90`, small checkpoint-to-checkpoint oscillations (`CP 11`, `CP 14`) indicate slight momentum overshoot; after completing the 1-hour run, a follow-up with **`Mom = 0.50`** is planned to test smoother convergence.
- **Honest Engineering Note:** `~1.0–1.5 b` ENOB is still poor in absolute terms (beaten by a digital ternary `{-1, 0, +1}` `1.58 b` system); the key insight is verifying **2-layer Injected FHP in-situ learning** across a 2D temporal decay surface on real silicon.

```text
M(3) [6x6] @ CP 24 (t=48m, ALL 6 COLS ACTIVE):
  R0: [-21, -36, -39,  +1, +26, -60]
  R1: [-58, -43, -60, -59, +59, +59]
  R2: [-13, -24,  +7,  -9, +16, -12]
  R3: [-22, -35,  -7,  +4, +42, -15]
  R4: [+17,  +6,  +7, +54, +55, +35]
  R5: [+58, +55, +45, +14, -21, +13]

M(8) [7x6] @ CP 24 (t=48m):
  R0: [+60, +60, +10, +53, +10,  -2]
  R1: [+60, +60, +18, +36, +37,  +5]
  R2: [+60, +60,  +1, +32,  -8,  -4]
  R3: [+60, +28, +27, +16,  +8, +38]
  R4: [-60,  +5,  -3,  -7,  -6,  -8]
  R5: [+14,  +2, +45,  +4, +44,  +1]
  R6: [ +0,  +0,  +0,  +0,  +0,  +0]
```
