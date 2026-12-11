# Inverted MAML Card 2 — `r32` `C10` Champion 5-Block Verification Report

- **Date:** 2026-12-11
- **Hardware:** Card 2 (`1k/1k` summing attenuator, Trion T120F324 + T20F256, `HW_LOGIC: 0x20261128`, `v2.2-MAML`)
- **Protocol:** 3-minute heaters-OFF cooldown → Cold DC Cal (`5500 µs`) → continuous **60% heat**, 5-strata `[5.00..6.00 ms]`, **5 identical blocks** (`30 s OFF` + `2.5 min TRN` + `1 min FRZ` + `1 min M3C`, plus final `30 s OFF`, `6,061` pairs)

## 1. Selected `C10` (RECORD) Champion Hyperparameters

| Parameter | Value | Role / Physical Justification |
| :--- | :---: | :--- |
| **Base Learning Rate (`M(8)`)** | **`0.035`** | Fast convergence without rail overshoot |
| **Base L2 Regularization (`M(8)`)** | **`640`** | Balanced weight decay (zero rail clamping) |
| **SGD Momentum** | **`0.50`** | Damps sawtooth oscillation (`4–6×` quieter than `0.90`) |
| **Mini-Batch Size (`K`)** | **`4`** (`K=1` eval) | `2×` lower gradient noise during `TRN`; identical `K=1` evaluation in `OFF`/`FRZ`/`M3C` |
| **Layer-1 `M(3)` LR Boost** | **`4×`** (`m3_grad_shift = 4`) | Compensates `12.2×` hardware attenuation of `U1$CBB1.4` (`270 Ω / 3.3 kΩ`) |
| **Layer-1 `M(3)` L2 Scale** | **`0.125×`** (`m3_l2_scale_q8 = 32`) | Balances `M(3)` & `M(8)` weight excursions (`±30 / ±31 LSB`) |
| **Weight Clamp / Refclk Lock** | **`±90 LSB` / `0x00u`** | Hard clamp rail; fixed `±40 LSB` `R6/R7` temporal clock staircase (`0 LSB` drift) |
| **Eq. 7 Polarity Fix** | **`-(sens_m3 * dx8)`** | Compensates inverting buffer `U1$CBB1.4` between `SIG_OUT_FULL` and `ADC(45)` |

## 2. 5-Block Silicon Results (`B01`–`B05`)

| Block | Regime | OFF (30s) | TRN (last 60s) | **FRZ (1m, LR=0)** | **Lift (FRZ-OFF)** | M3C (1m, LR=0) | **Δ(M3)** | M3 std/max | M8 std/max | Refclk Drift |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **B01** | Warm-Up | 8.164 | 8.508 | **8.405** | **+0.241** | 6.928 | **+1.477** | 3.95 / 30 | 4.73 / 46 | 0 |
| **B02** | Warm-Up | 7.788 | 8.310 | **8.316** | **+0.528** | 7.574 | **+0.743** | 1.99 / 30 | 2.09 / 32 | 0 |
| **B03** | Steady-State | 7.454 | 8.693 | **8.944** | **+1.489** | 7.411 | **+1.532** | 2.89 / 30 | 3.73 / 44 | 0 |
| **B04** | Steady-State | 7.303 | 8.789 | **8.945** | **+1.643** | 7.292 | **+1.653** | 2.82 / 30 | 3.88 / 49 | 0 |
| **B05** | Steady-State | 7.238 | 8.819 | **8.937** | **+1.700** | 7.207 | **+1.731** | 2.95 / 30 | 4.22 / 56 | 0 |

**Steady-State Mean (`B03`–`B05`):** **`FRZ = 8.942 ± 0.004 bit·ms`** (vs `OFF = 7.332` → **`Lift = +1.611 bit·ms`**, **`Δ(M3) = +1.639 bit·ms`**) with `2.5-minute` training windows from Center and `0 LSB` Refclk drift.

## 3. Architecture, Hardware Polarity Proof & All 180 Colored Weights

![Patent Fig. 1](../../Fig1.png)
![Patent Fig. 8 FHP](../../Fig8_Hadamard_carrier_injection_circuit.png)
![EasyEDA U1$CBB1.4](figures/fig_20261211_sigmoid4_u1cbb1_4_inverting_stage.png)
![r32 Timeline & Temporal Profiles](../temporal_5strata/reports_r32_c10_champion/fig1_r32_enob_timeline_and_profiles.png)
![M8 MSB Weights](../temporal_5strata/reports_r32_c10_champion/fig2_r32_w8_msb_by_col.png)
![M8 LSB Weights](../temporal_5strata/reports_r32_c10_champion/fig3_r32_w8_lsb_by_col.png)
![M3 MSB Weights](../temporal_5strata/reports_r32_c10_champion/fig4_r32_w3_msb_by_col.png)
![M3 LSB Weights](../temporal_5strata/reports_r32_c10_champion/fig5_r32_w3_lsb_by_col.png)
