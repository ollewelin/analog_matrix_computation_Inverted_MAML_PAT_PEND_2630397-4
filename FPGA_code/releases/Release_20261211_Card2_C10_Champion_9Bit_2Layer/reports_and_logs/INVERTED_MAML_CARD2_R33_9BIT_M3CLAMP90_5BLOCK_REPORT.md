# Inverted MAML Card 2 — `r33` 9-Bit Barrier Breakthrough (`M(3)` Clamp = `±90 LSB`, 5-Block Verification)

- **Date:** 2026-12-11
- **Hardware:** Card 2 (`1k/1k` summing attenuator, Trion T120F324 + T20F256, `HW_LOGIC: 0x20261128`, `v2.2-MAML`, `SW Build Dec 11 2026 18:51:19`)
- **Protocol:** Immediate Cold DC Cal (`5500 µs`) → continuous **60% heat**, 5-strata `[5.00..6.00 ms]`, **5 identical blocks** (`30 s OFF` + `3.0 min TRN` + `1.0 min FRZ` + `1.0 min M3C`, plus final `30 s OFF`, `6,541` pairs)
- **Key Firmware Change vs `r32`:** Raised Layer-1 `M(3)` clamp (`sat_comp_m3_q14` & `maml_execute_strata_batch` in `maml_platform.c`) from `g_w_comp_clamp / 3` (`±30 LSB`) to unified **`±g_w_comp_clamp` (`±90 LSB`)**, matching Layer-2 `M(8)`.

## 1. Selected `C10` Champion Hyperparameters & Unified `±90 LSB` Clamp

| Parameter | Value | Physical Role |
| :--- | :---: | :--- |
| **Base Learning Rate (`M(8)`)** | **`0.035`** | Fast convergence without overshoot |
| **Base L2 Regularization (`M(8)`)** | **`640`** | Balanced weight decay far below rail |
| **SGD Momentum** | **`0.50`** | Damps sawtooth oscillation (`4–6×` quieter) |
| **Mini-Batch Size (`K`)** | **`4`** (`K=1` eval) | `2×` lower gradient noise during `TRN`; identical `K=1` evaluation in `OFF`/`FRZ`/`M3C` |
| **Layer-1 `M(3)` LR Boost** | **`4×`** (`m3_grad_shift = 4`) | Compensates `12.2×` hardware attenuation of `U1$CBB1.4` (`270 Ω / 3.3 kΩ`) |
| **Layer-1 `M(3)` L2 Scale** | **`0.125×`** (`m3_l2_scale_q8 = 32`) | Restores 1:1 headroom balance between `M(3)` and `M(8)` |
| **Unified Weight Clamp (`M(3)` & `M(8)`)** | **`±90 LSB`** | **New in `r33`:** Removes old `±30 LSB` cap on `M(3)` — both layers naturally settle unclamped at `±31–35 LSB` |
| **Refclk Staircase / Eq. 7 Polarity** | **Locked (`0x00u`) / `-(sens_m3 * dx8)`** | `0 LSB` Refclk drift; compensates `U1$CBB1.4` inversion |

## 2. 5-Block Silicon Results (`B01`–`B05` — Breaking 9.0 Bits!)

| Block | OFF (30s) | TRN (last 60s) | **FRZ (1m, LR=0)** | **Lift (FRZ-OFF)** | M3C (1m, LR=0) | **Δ(M3)** | M3 std/max | M8 std/max | Refclk Drift |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **B01** | 7.932 | 8.910 | **9.025** | **+1.093** | 6.915 | **+2.110** | 1.46 / 32 | 2.02 / 32 | 0 |
| **B02** | 6.700 | 8.919 | **9.033** | **+2.333** | 6.480 | **+2.553** | 1.17 / 34 | 1.34 / 31 | 0 |
| **B03** | 6.290 | 9.014 | **9.032** | **+2.742** | 6.276 | **+2.756** | 0.80 / 35 | 1.14 / 31 | 0 |
| **B04** | 6.088 | 8.980 | **9.034** | **+2.946** | 6.151 | **+2.883** | 0.77 / 35 | 1.20 / 33 | 0 |
| **B05** | 5.963 | 8.925 | **8.993** | **+3.030** | 6.040 | **+2.953** | 0.86 / 34 | 1.52 / 35 | 0 |

**5-Block Summary:** Mean Frozen ENOB = **`9.023 ± 0.016 bit·ms`** (Peak **`9.034 bit·ms`** in `B04`, **4 of 5 blocks > `9.000 bit·ms`**), Lift up to **`+3.030 bit·ms`**, Layer-1 `Δ(M3)` up to **`+2.953 bit·ms`**, and **100% unclamped symmetry** (`M(3)` max `32–35 LSB` vs `M(8)` max `31–35 LSB`, far below `±90 LSB`) with `0 LSB` Refclk drift.

## 3. Architecture, Hardware Polarity Proof & All 180 Unclamped Colored Weights

![Patent Fig. 1](../../Fig1.png)
![Patent Fig. 8 FHP](../../Fig8_Hadamard_carrier_injection_circuit.png)
![EasyEDA U1$CBB1.4](figures/fig_20261211_sigmoid4_u1cbb1_4_inverting_stage.png)
![r33 Timeline & Temporal Profiles](../temporal_5strata/reports_r33_9bit_m3clamp90/fig1_r33_enob_timeline_and_profiles.png)
![M8 MSB Weights](../temporal_5strata/reports_r33_9bit_m3clamp90/fig2_r33_w8_msb_by_col.png)
![M8 LSB Weights](../temporal_5strata/reports_r33_9bit_m3clamp90/fig3_r33_w8_lsb_by_col.png)
![M3 MSB Weights](../temporal_5strata/reports_r33_9bit_m3clamp90/fig4_r33_w3_msb_by_col.png)
![M3 LSB Weights](../temporal_5strata/reports_r33_9bit_m3clamp90/fig5_r33_w3_lsb_by_col.png)
