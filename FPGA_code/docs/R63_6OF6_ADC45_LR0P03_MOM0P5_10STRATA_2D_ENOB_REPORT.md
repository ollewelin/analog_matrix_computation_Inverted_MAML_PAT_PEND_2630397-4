# R63 — 6/6 `ADC(45)` Restored: 2D ENOB Surface Optimization (`LR = 0.03`, `Mom = 0.5`, `w_clamp = ±60`)

**Date:** 2026-12-25 (`t = 76 min`, `CP 38/90`)  
**Hardware:** Card 1 (`2×6` mode, `M(33)[0,0]` & `[1,0]` = `RU1C001UNTCL`, all other cells = `DOX3134A`, `Sigmoid(10)` IN, **Heaters OFF**). **All 6/6 `ADC(45)` channels live** after replacing the 4 open `100 Ω` series resistors.  
**Single Start-Up Calibration (`3500 µs`):** `alpha = [0.1391, 0.0661, 0.0555, 0.1349, 0.105, 0.0936]`, `beta = [-292, -324, -336, -360, -332, -331] LSB`, `TRIM_REF = 136`, `DAC_2 = -35 ± 40`.  
**Training Engine:** TRUE T120 multi-strata gradient accumulation (`K = 16 × 10 strata = 160 refresh pulses per ONE weight update`, `LR = 0.03`, `Mom = 0.5`, `L2 = 0`, `w_clamp = ±60`, `418,880` cumulative vectors, `120`-bin T120 Fine Trend).

<div class="callout"><b>Key Result — Smooth Convergence Across All 10 Strata:</b> Lowering <code>Mom</code> from <code>0.90 → 0.5</code> and <code>LR</code> to <code>0.03</code> with all 6/6 <code>ADC(45)</code> channels restored eliminated momentum overshoot. Mean ENOB climbed smoothly from <b><code>+1.153 b</code></b> (<code>RMSE = 23.8 LSB</code>) to <b><code>+1.561 b</code></b> (<code>RMSE = 17.8 LSB</code>), peaking at <b><code>+1.660 b</code></b> (<code>CP 24</code>, <code>t = 48 min</code>) with <b>10/10 strata simultaneously in <code>[+1.30, +2.00] b</code></b> at <code>CP 34</code>!</div>

## 1. 2D ENOB Waterfall & Per-Stratum Results (`OFF` `CP 1..5` vs. `ON Late` last 5 CPs)

- **10-Strata Mean:** `OFF = +1.153 b` (`RMSE = 23.8 LSB`) → **`ON Late = +1.561 b` (`RMSE = 17.8 LSB`, `+0.408 b` lift)**.
- **Peak 10-Strata Mean (`CP 24`, `t = 48 min`):** **`+1.660 b`** (`RMSE = 17.1 LSB`, `corr = 0.966`).
- **Tightest Full-Window (`CP 34`, `t = 68 min`):** **`min/max = [+1.30, +2.00] b`** (**10/10 strata > `+1.30 b`**).
- **Strata Lifted:** **`9 / 10` strata** improved over frozen `OFF` baseline, with outer decay edges gaining `+0.26..+0.78 b`.

![R63 10-Strata 2D ENOB Waterfall](figures/fig_r63_10strata_2d_waterfall.png)

| Snapshot Delay | `OFF` Mean (`CP 1..5`) | `ON Late` Mean (last 5 CPs) | Lift (`ON − OFF`) | `ON` Corr |
| :---: | :---: | :---: | :---: | :---: |
| **`3.300 ms`** | `+0.334 b` (`39.3 LSB`) | **`+1.540 b`** (`19.0 LSB`) | `+1.206 b` | `0.968` |
| **`3.344 ms`** | `+0.722 b` (`31.5 LSB`) | **`+1.578 b`** (`17.5 LSB`) | `+0.856 b` | `0.968` |
| **`3.389 ms`** | `+0.807 b` (`25.5 LSB`) | **`+1.629 b`** (`15.0 LSB`) | `+0.822 b` | `0.960` |
| **`3.433 ms`** | `+1.470 b` (`18.7 LSB`) | **`+1.896 b`** (`15.7 LSB`) | `+0.427 b` | `0.967` |
| **`3.478 ms`** | `+1.691 b` (`14.9 LSB`) | **`+1.723 b`** (`13.9 LSB`) | `+0.032 b` | `0.949` |
| **`3.522 ms`** | `+2.009 b` (`12.5 LSB`) | **`+1.825 b`** (`15.2 LSB`) | `-0.184 b` | `0.964` |
| **`3.567 ms`** | `+1.644 b` (`15.3 LSB`) | **`+1.714 b`** (`16.2 LSB`) | `+0.070 b` | `0.972` |
| **`3.611 ms`** | `+1.405 b` (`20.1 LSB`) | **`+1.421 b`** (`20.1 LSB`) | `+0.017 b` | `0.959` |
| **`3.656 ms`** | `+0.792 b` (`27.1 LSB`) | **`+1.242 b`** (`22.3 LSB`) | `+0.450 b` | `0.955` |
| **`3.700 ms`** | `+0.656 b` (`33.4 LSB`) | **`+1.038 b`** (`23.3 LSB`) | `+0.382 b` | `0.955` |

<div class="pb"></div>

## 2. System Architecture & Injected Forward Hadamard Propagation (FHP)

In Inverted MAML, the primary compute matrix **`M(33)`** is shadowed by a **2-layer autonomous analog neural compensation network** (`M(3) → Sigmoid(4) → M(8) → Sigmoid(10)`) summing into **`SUM(35) → ADC(49)`** (**Patent Fig. 1 & Fig. 11**). Instead of digital backpropagation, orthogonal Walsh–Hadamard carrier probes (`±V_PTU`) are injected directly onto the wordlines (**Patent Fig. 8**), while analog weights are refreshed onto 2T1C `C_W` capacitors (**Patent Fig. 10**), enabling pure-forward local gradient measurement across both layers.

| Patent Fig. 1 — Inverted MAML 2-Layer Architecture | Patent Fig. 8 — FHP Carrier Injection Circuit |
| :---: | :---: |
| ![Patent Fig 1 Architecture](figures/fig_patent_fig1_architecture.jpg) | ![Patent Fig 8 FHP Circuit](figures/fig_patent_fig8_fhp_circuit.jpg) |

| Patent Fig. 10 — 2T1C Weight Charging Matrix | Patent Fig. 11 — 2-Layer FHP Signal Graph |
| :---: | :---: |
| ![Patent Fig 10 2T1C Matrix](../../YouTube/bilder/04_Patent_Fig10_2T1C_Weight_Charging_Matrix.png) | ![Patent Fig 11 Signal Graph](../../YouTube/bilder/20_Patent_Fig11_Graph_Representation_Bug_i_vs_j.png) |

<div class="pb"></div>

## 3. 2D ENOB Surface & Temporal Timing Physics (`100 nF` Retention + Patent Fig. 5 & Fig. 6)

Why optimize a **2D ENOB Surface** (`ENOB(delay, time)`) instead of a single snapshot delay? Each analog weight is stored dynamically on a **100 nF capacitor** (`W_M1_ROW1`) that discharges continuously during the compute window (`3.30–3.70 ms`, **Patent Fig. 5**). In `R63`, T120 accumulates gradients across **all 10 temporal strata simultaneously** (`16 × 10 = 160` pulses per update), while Layer 1 (`M(3)`) receives fixed staircase temporal reference-clock inputs on `R6–R7` (`[-40..+40]` / `[+40..-40]`). This allows the 2-layer network to sense elapsed decay time *t* internally and flatten the entire 2D temporal surface (**Patent Fig. 6**).

![Live 100 nF Memory Cell Scope Capture](../../Blue_Weight_line_Yellow_100nF_mem_cell_example4.png)

| Patent Fig. 5 — Temporal Capacitor Leakage | Patent Fig. 6 — 2-Layer Temporal Compensation |
| :---: | :---: |
| ![Patent Fig 5 Temporal Leakage](figures/fig_patent_fig5_temporal_leakage.png) | ![Patent Fig 6 Temporal Compensation](figures/fig_patent_fig6_temporal_compensation.png) |

<div class="pb"></div>

## 4. Layer 2 `M(8)` Weight Trajectories (42 Synapses, `R0–R6 × 6 Cols`)

All 6 columns of `M(8)` adapt smoothly after the vertical `OFF → ON` breakpoint (`t = 10 min`), with **`8/42`** weights at `±60 LSB` at `CP 38` (`M(8)` Row 6 stayed `[0, 0, 0, 0, 0, 0]`).

![R63 Matrix 8 6-Column White Weight Trajectories](figures/fig_r63_m8_6col_white.png)

<div class="pb"></div>

## 5. Layer 1 `M(3)` Weight Trajectories (`6/6` Columns Active) & Exact Matrices

With all 6 `ADC(45)` channels operational, **all 6 columns (`Col 0..5`) of `M(3)`** adapt smoothly in concert with `M(8)` (`2/36` clamped at `±60 LSB` at `CP 38`), while `R6` (`ClkB1`) and `R7` (`ClkRef`) remain fixed at `±40..±8 LSB`.

![R63 Matrix 3 6-Column White Weight Trajectories](figures/fig_r63_m3_6col_white.png)

- **Honest Engineering Note:** `~1.0–1.7 b` ENOB is still poor in absolute terms (beaten by a digital ternary `{-1, 0, +1}` `1.58 b` system); the key insight is verifying **2-layer Injected FHP in-situ learning** across a 2D temporal decay surface on real silicon.

```text
M(3) [6x6] @ CP 38 (t=76m, ALL 6 COLS ACTIVE):
  R0: [ +2, -21,  -1, +16, +23,  -7]
  R1: [-60, -20, -53, -25, +50, +28]
  R2: [ +0,  +0, +20,  +0,  +7,  +0]
  R3: [ -2,  +0,  +0, +20, +27,  +0]
  R4: [+17,  +2, +10, +18, +59,  +2]
  R5: [+60, +36, +21, +16, -17, +24]

M(8) [7x6] @ CP 38 (t=76m):
  R0: [+60, +60, +44, +60, +20, +10]
  R1: [+60, +60, +50, +32, +29,  +2]
  R2: [+60, +60,  +8, +26,  -1,  -4]
  R3: [+60, +29, +30, +11, +11, +25]
  R4: [-59, -24, -11, -58,  -7,  -8]
  R5: [ +1,  +9, +34, +14, +22,  -8]
  R6: [ +0,  +0,  +0,  +0,  +0,  +0]
```
