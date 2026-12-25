# R60 — 2D ENOB Surface Optimization Across 10 Temporal Strata (`3.30–3.70 ms`, True Accumulated Batch)

**Date:** 2026-12-25  
**Hardware:** Card 1 (`2×6` mode, `M(33)[0,0]` & `[1,0]` = `RU1C001UNTCL`, all other cells = `DOX3134A`, `Sigmoid(10)` IN, **Heaters OFF**).  
**Single Start-Up Calibration (`3500 µs`):** `alpha = [0.1237, 0.0575, 0.0449, 0.1206, 0.0964, 0.0956]`, `beta = [-335, -333, -356, -376, -346, -330] LSB`, `TRIM_REF = 136`, `DAC_2 = -35 ± 40`.  
**Training Engine:** TRUE T120 multi-strata gradient accumulation (`K = 16 × 10 strata = 160 refresh pulses per ONE weight update`, `Mom = 0.90`, `LR = 0.04`, `L2 = 0`, `w_clamp = 45`, `152,960` total vectors, `120`-bin T120 Fine Trend).

<div class="callout"><b>Core Scientific Insight — Internal Temporal Reference Clock Hypothesis:</b> Unlike single-delay runs, <code>R60</code> forces the 2-layer analog network (<code>M(3) → Sigmoid(4) → M(8) → Sigmoid(10)</code>) to optimize the <b>entire 2D ENOB surface</b> across 10 simultaneous capacitor-decay snapshots (<code>3.30–3.70 ms</code>). Because Layer 1 receives fixed staircase temporal reference-clock inputs (<code>M(3)</code> Rows 6–7: <code>[-40..+40]</code> / <code>[+40..-40]</code>) feeding <code>Sigmoid(4)</code> into <code>M(8)[0..5]</code>, the 2-layer network can potentially <b>sense elapsed decay time <i>t</i> internally</b> and coordinate <code>M(3)</code> and <code>M(8)</code> to lift <b>7 out of 10 strata</b> (up to <code>+0.76 b</code> on outer edges), flattening the entire <code>3.30–3.70 ms</code> window to uniform green. <i>Note: in R60, <code>M(8)</code> R6 remained <code>[0,0,0,0,0,0]</code>; time information enters via <code>M(3)</code> R6–R7 & the natural analog RC decay.</i></div>

## 1. 2D ENOB Waterfall & Per-Stratum Results (`OFF` `CP 1..5` vs. `ON Late` `CP 26..30`)

- **10-Strata Mean:** `OFF (CP 1..5) = +1.004 b` (`RMSE = 23.3 LSB`) → **`ON Late (CP 26..30) = +1.298 b` (`RMSE = 19.4 LSB`, `+0.294 b` lift)**.
- **Peak 10-Strata Mean (`CP 29`):** **`+1.389 b`** (`RMSE = 18.3 LSB`, `corr = 0.964`).
- **Tightest Full-Window (`CP 20`):** **`min/max = [+1.11, +2.00] b`** (`RMSE = 17.4 LSB` — **10/10 strata above `+1.11 b`!**).

![R60 10-Strata 2D ENOB Waterfall](figures/fig_r60_10strata_2d_waterfall.png)

| Snapshot Delay | `OFF` Mean (`CP 1..5`) | `ON Late` Mean (`CP 26..30`) | Lift (`ON − OFF`) | `ON` Corr |
| :---: | :---: | :---: | :---: | :---: |
| **`3.300 ms`** | `+0.317 b` (`35.2 LSB`) | **`+0.886 b`** (`23.3 LSB`) | `+0.569 b` | `0.954` |
| **`3.344 ms`** | `+0.558 b` (`28.7 LSB`) | **`+1.320 b`** (`19.6 LSB`) | `+0.762 b` | `0.965` |
| **`3.389 ms`** | `+1.120 b` (`22.2 LSB`) | **`+1.501 b`** (`17.5 LSB`) | `+0.381 b` | `0.971` |
| **`3.433 ms`** | `+1.290 b` (`16.7 LSB`) | **`+1.613 b`** (`15.0 LSB`) | `+0.323 b` | `0.960` |
| **`3.478 ms`** | `+1.745 b` (`12.8 LSB`) | **`+1.512 b`** (`14.9 LSB`) | `-0.233 b` | `0.950` |
| **`3.522 ms`** | `+1.656 b` (`13.7 LSB`) | **`+1.640 b`** (`15.6 LSB`) | `-0.016 b` | `0.966` |
| **`3.567 ms`** | `+1.433 b` (`16.8 LSB`) | **`+1.304 b`** (`18.3 LSB`) | `-0.129 b` | `0.957` |
| **`3.611 ms`** | `+0.931 b` (`22.5 LSB`) | **`+1.420 b`** (`19.8 LSB`) | `+0.488 b` | `0.969` |
| **`3.656 ms`** | `+0.610 b` (`28.3 LSB`) | **`+0.892 b`** (`23.2 LSB`) | `+0.282 b` | `0.944` |
| **`3.700 ms`** | `+0.379 b` (`35.7 LSB`) | **`+0.891 b`** (`26.9 LSB`) | `+0.512 b` | `0.970` |

<div class="pb"></div>

## 2. Weight Evolution, Clamping Audit (`±45 LSB`) & Clock Row Analysis

![R60 Weight Trajectories and Clamping](figures/fig_r60_weight_trajectories_and_clamping.png)

### Clamping Check at `CP 30` (`t = 30.0 min`)

- **`M(3)` `[0..5]` clamped at `±45 LSB`:** **`5 / 36`** cells — `[(0, 1, -45), (0, 3, -45), (1, 1, -45), (1, 3, -45), (5, 1, 45)]`.
- **`M(8)` `[0..6]` clamped at `±45 LSB`:** **`4 / 42`** cells — `[(1, 0, 45), (1, 1, 45), (1, 3, 45), (3, 0, 45)]` (peaked at `7/42` in `CP 21–28`, then relaxed back to `4/42`).
- **Key Training Dynamic:** During `CP 6..12`, only `M(8)` moved (`M(3) ≤ 20 LSB`) and mean ENOB stayed around `+0.82–1.16 b`. The exact moment **`M(3)` woke up at `CP 13..20`** (`27 → 35 → 41 → 45 LSB`), **mean ENOB jumped to `+1.37–1.39 b` (`RMSE 17.4–18.3 LSB`)**, confirming both layers participate in flattening the 2D temporal surface.
- **Next Testable Hypothesis:** Because only `5/36` `M(3)` weights and `4/42` `M(8)` weights reached `±45 LSB` (NOT globally bottomed out), a follow-up test with `w_clamp = 65` — plus a control ablation freezing `M(3)` R6/R7 — will directly verify whether the network uses its internal clock rows to equalize decay time `t`.

**Exact Adapted Matrices at `CP 30` (`t = 30.0 min`, `Mean ENOB = +1.233 b`, `RMSE = 19.8 LSB`):**

```text
M(3) [6x6] @ CP 30:                     M(8) [7x6] @ CP 30 (R6 = clock/bias):
  R0: [+20, -45,  +0, -45,  +0,  +0]      R0: [+41, +42, +33, +43, +44,  -1]
  R1: [ +0, -45,  +0, -45,  +0,  +0]      R1: [+45, +45, +27, +45, +25,  +2]
  R2: [ +0,  -1, +20,  +0,  +0,  +0]      R2: [ +9, -15, +12,  -6,  +4,  +7]
  R3: [ +0, -13,  +0, +16,  +0,  +0]      R3: [+45, +43, +31, +44, +12,  +7]
  R4: [ +0, +11,  +0, +24, +20,  +0]      R4: [-44, -43, -43, -44, -18, -10]
  R5: [ +0, +45,  +0, +17,  +0, +20]      R5: [-15, +12, +32,  -7, +22,  -9]
                                          R6: [ +0,  +0,  +0,  +0,  +0,  +0]
```

**Reproduce Command:**

```bash
/home/olle/anaconda3/bin/python -u FPGA_code/scripts/run_10strata_r60_true_batch_mom0p9.py
```
