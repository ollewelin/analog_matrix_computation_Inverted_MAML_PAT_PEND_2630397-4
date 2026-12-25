# R62 — 6/6 `ADC(45)` Restored: 2D ENOB Surface Optimization Across 10 Temporal Strata (`3.30–3.70 ms`, `w_clamp = ±60`)

**Date:** 2026-12-25 (Snapshot at `t = 38 min`, `CP 19/90`)  
**Hardware:** Card 1 (`2×6` mode, `M(33)[0,0]` & `[1,0]` = `RU1C001UNTCL`, all other cells = `DOX3134A`, `Sigmoid(10)` IN, **Heaters OFF**). **All 6/6 `ADC(45)` channels live** after replacing the 4 open `100 Ω` series resistors (`Col 0, 2, 4, 5` verified `d45 = -677..-1103 LSB`).  
**Single Start-Up Calibration (`3500 µs`):** `alpha = [0.1236, 0.0681, 0.0479, 0.1255, 0.0989, 0.0976]`, `beta = [-312, -323, -348, -368, -349, -327] LSB`, `TRIM_REF = 136`, `DAC_2 = -35 ± 40`.  
**Training Engine:** TRUE T120 multi-strata gradient accumulation (`K = 16 × 10 strata = 160 refresh pulses per ONE weight update`, `Mom = 0.9`, `LR = 0.04`, `L2 = 0`, `w_clamp = ±60`, `207,840` cumulative vectors, `120`-bin T120 Fine Trend).

<div class="callout"><b>Key Milestone — All 6/6 Columns of Layer 1 <code>M(3)</code> Active:</b> Replacing the 4 broken <code>100 Ω</code> resistors on <code>ADC(45)</code> immediately unlocked all 6 columns of <code>M(3)</code> (<code>Col 0..5</code>). Within 16 minutes of unlocking (<code>CP 13</code>, <code>t = 26.0 min</code>), mean ENOB reached <b><code>+1.539 b</code></b> (<code>RMSE = 17.2 LSB</code>, <code>corr = 0.960</code>, <code>min/max = [+1.14, +1.96] b</code>) with only <code>1/36</code> <code>M(3)</code> weights clamped.</div>

## 1. 2D ENOB Waterfall & Per-Stratum Results (`OFF` `CP 1..5` vs. `ON Late` last 5 CPs)

- **10-Strata Mean:** `OFF = +1.074 b` (`RMSE = 23.9 LSB`) → **`ON Late = +1.315 b` (`RMSE = 19.5 LSB`, `+0.242 b` lift)**.
- **Peak 10-Strata Mean (`CP 13`, `t = 26 min`):** **`+1.539 b`** (`RMSE = 17.2 LSB`, `corr = 0.960`).
- **Tightest Full-Window (`CP 13`, `t = 26 min`):** **`min/max = [+1.14, +1.96] b`** (**10/10 strata above `+1.14 b`**).
- **Strata Lifted:** **`8 / 10` strata** improved over frozen `OFF` baseline, with outer decay edges gaining the most (`3.300 ms` and `3.700 ms`).

![R62 10-Strata 2D ENOB Waterfall](figures/fig_r62_10strata_2d_waterfall.png)

| Snapshot Delay | `OFF` Mean (`CP 1..5`) | `ON Late` Mean (last 5 CPs) | Lift (`ON − OFF`) | `ON` Corr |
| :---: | :---: | :---: | :---: | :---: |
| **`3.300 ms`** | `+0.325 b` (`38.9 LSB`) | **`+1.036 b`** (`22.3 LSB`) | `+0.711 b` | `0.957` |
| **`3.344 ms`** | `+0.714 b` (`31.9 LSB`) | **`+1.330 b`** (`20.3 LSB`) | `+0.616 b` | `0.957` |
| **`3.389 ms`** | `+0.919 b` (`24.1 LSB`) | **`+1.465 b`** (`18.1 LSB`) | `+0.546 b` | `0.967` |
| **`3.433 ms`** | `+1.234 b` (`19.3 LSB`) | **`+1.409 b`** (`16.9 LSB`) | `+0.175 b` | `0.961` |
| **`3.478 ms`** | `+1.570 b` (`14.6 LSB`) | **`+1.639 b`** (`15.6 LSB`) | `+0.069 b` | `0.963` |
| **`3.522 ms`** | `+1.712 b` (`13.5 LSB`) | **`+1.547 b`** (`16.8 LSB`) | `-0.165 b` | `0.965` |
| **`3.567 ms`** | `+1.568 b` (`15.8 LSB`) | **`+1.262 b`** (`18.3 LSB`) | `-0.306 b` | `0.954` |
| **`3.611 ms`** | `+1.268 b` (`19.9 LSB`) | **`+1.287 b`** (`19.4 LSB`) | `+0.018 b` | `0.946` |
| **`3.656 ms`** | `+0.776 b` (`28.0 LSB`) | **`+1.164 b`** (`21.8 LSB`) | `+0.388 b` | `0.961` |
| **`3.700 ms`** | `+0.648 b` (`33.1 LSB`) | **`+1.013 b`** (`25.3 LSB`) | `+0.364 b` | `0.949` |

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

- **Clamping at `CP 19` (`t = 38 min`):** `M(3)` = **`2/36`**, `M(8)` = **`4/42`** (`M(8)` R6 stayed `[0, 0, 0, 0, 0, 0]`).
- **Momentum Note:** At `Mom = 0.90`, small checkpoint-to-checkpoint oscillations (`CP 11`, `CP 14`) indicate slight momentum overshoot; after completing the 1-hour run, a follow-up with **`Mom = 0.50`** is planned to test smoother convergence.
- **Honest Engineering Note:** `~1.0–1.5 b` ENOB is still poor in absolute terms (beaten by a digital ternary `{-1, 0, +1}` `1.58 b` system); the key insight is verifying **2-layer Injected FHP in-situ learning** across a 2D temporal decay surface on real silicon.

```text
M(3) [6x6] @ CP 19 (t=38m, ALL 6 COLS ACTIVE):
  R0: [-17, -27, -16,  +2, +27, -56]
  R1: [-57, -56, -60, -49, +60, +31]
  R2: [-10, -18, +12,  -5, +12,  -5]
  R3: [-18, -27,  -3, +10, +32,  -6]
  R4: [+16,  +9, +10, +44, +56, +23]
  R5: [+49, +57, +30, +21, -14, +20]

M(8) [7x6] @ CP 19 (t=38m):
  R0: [+59, +59, +14, +55, +18,  +0]
  R1: [+60, +60, +30, +37, +52,  +9]
  R2: [+58, +59,  +0, +22, -10,  -7]
  R3: [+60, +25, +36, +18, +13, +27]
  R4: [-60,  +4,  +0,  -9,  -3,  -6]
  R5: [+24,  +8, +44,  +8, +40,  -3]
  R6: [ +0,  +0,  +0,  +0,  +0,  +0]
```
