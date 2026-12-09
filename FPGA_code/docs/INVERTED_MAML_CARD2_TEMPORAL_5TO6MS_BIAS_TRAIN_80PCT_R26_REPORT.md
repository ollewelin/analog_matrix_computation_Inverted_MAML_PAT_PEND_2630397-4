# Inverted MAML Analog Matrix (Card 2, r26): 80% Heat + Active Bias/Ref Cell Training & 75% M3-Ablation Split

**Hardware:** Card 2 (`1k / 1k` 50/50 Passive Summing Attenuator, Dual-2T1C Crossbar, T120F324 + T20F256)  
**Firmware:** `HW_LOGIC: 0x20261128` | `T120_SOC_ETH_FW v2.2-MAML` (Smooth Eq. 6 + Bias/Ref Training ON: `M3 R6/R7 = 0x3F`, `M8 R6 = 0x3F`, `5×` Bias L2 Anchor)  
**Dataset:** `card2_temporal_5strata_5to6ms_bias_train_80pct_r26.json` (`6,046` pairs, `[5.00..6.00 ms]`, `80%` Heat, `50%` FRZ M3+M8 → `75%` M3C M8 Only)  
**Notice:** *INVERTED MAML ANALOG MATRIX — PATENT PENDING SE 2630397-4*

---

## Executive Summary
- **Hot Cycle 5 (`P10 OFF` vs `P11 ON`):** `P11 FRZ (M3+M8) = 7.31 bit·ms` and `P11 M3C (M8+Bias Only) = 7.35 bit·ms` vs `P10 OFF = 5.67 bit·ms` (**`+1.64 bit·ms`** lift; Loss Area reduced **`2.04×`** from `96,857` to `47,580 LSB²·ms`).
- **Late-Stage Hold (`P13 ON` vs `P14 OFF`):** `P13 FRZ (M3+M8) = 6.51 bit·ms` vs `P13 M3C (M8 Only) = 6.33 bit·ms` (`Δ(M3) = +0.185 bit·ms`) vs `P14 OFF = 5.46 bit·ms` (**`+1.06 bit·ms`** lift).
- **Bias/Ref Cell Excursions:** With bias training enabled (`5×` L2 anchor), `M(8) R6 (Bias)` moved up to **`±41 LSB`** and `M(3) R6/R7` adapted by **`±5 LSB`** around the `±40 LSB` staircase.

## Complete 14-Phase Evaluation (`FRZ` vs `M3C` Ablation Split)

| Phase | Condition | Pairs | `TRN` (`0–50%`) | `FRZ M3+M8` (`50–75%`) | `M3C M8 Only` (`75–100%`) | `Δ(M3)` | `W8` Range (`R6 Bias`) | `W3` Data (`Clk Δ`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `P1` | Cold / Regler ON | `195` | `8.82` | **`9.00`** | **`9.00`** | `-0.005` | `[-22, +36]` (`±2`) | `±1` (`±0`) |
| `P2` | Cold / Regler OFF | `200` | `7.75` | — | — | — | `[+0, +0]` | `±0` |
| `P3` | 80% Heat / Regler ON | `777` | `8.57` | **`8.03`** | **`7.62`** | `+0.411` | `[-26, +14]` (`±4`) | `±2` (`±0`) |
| `P4` | 80% Heat / Regler OFF | `188` | `7.00` | — | — | — | `[+0, +0]` | `±0` |
| `P5` | 80% Heat / Regler ON | `744` | `7.10` | **`7.00`** | **`6.88`** | `+0.118` | `[-48, +27]` (`±7`) | `±11` (`±2`) |
| `P6` | 80% Heat / Regler OFF | `175` | `6.21` | — | — | — | `[+0, +0]` | `±0` |
| `P7` | 80% Heat / Regler ON | `760` | `6.64` | **`6.53`** | **`6.48`** | `+0.052` | `[-54, +45]` (`±11`) | `±16` (`±5`) |
| `P8` | 80% Heat / Regler OFF | `192` | `5.84` | — | — | — | `[+0, +0]` | `±0` |
| `P9` | 80% Heat / Regler ON | `751` | `6.60` | **`6.66`** | **`6.58`** | `+0.079` | `[-63, +47]` (`±14`) | `±12` (`±3`) |
| `P10` | 80% Heat / Regler OFF | `198` | `5.67` | — | — | — | `[+0, +0]` | `±0` |
| `P11` | 80% Heat / Regler ON | `743` | `7.07` | **`7.31`** | **`7.35`** | `-0.039` | `[-60, +9]` (`±41`) | `±6` (`±2`) |
| `P12` | 80% Heat / Regler OFF | `170` | `5.54` | — | — | — | `[+0, +0]` | `±0` |
| `P13` | 80% Heat / Regler ON | `758` | `6.35` | **`6.51`** | **`6.33`** | `+0.185` | `[-65, +71]` (`±26`) | `±20` (`±3`) |
| `P14` | 80% Heat / Regler OFF | `195` | `5.46` | — | — | — | `[+0, +0]` | `±0` |

## Complete Visual Telemetry (All 180 Weights + 50% & 75% Vertical Break Lines)
![2D Temporal ENOB Area & Loss Area](../temporal_5strata/reports_bias_train_80pct_r26/fig_r26_2d_enob.png)
![16-Minute Timeline with 50% Freeze & 75% M3-Center Lines](../temporal_5strata/reports_bias_train_80pct_r26/fig_r26_timeline.png)
![All 180 Compensation Weights Overview](../temporal_5strata/reports_bias_train_80pct_r26/fig_r26_w8_w3_all_weights.png)
![Matrix 8 MSB by Column](../temporal_5strata/reports_bias_train_80pct_r26/fig_r26_w8_msb_by_col.png)
![Matrix 8 LSB by Column](../temporal_5strata/reports_bias_train_80pct_r26/fig_r26_w8_lsb_by_col.png)
![Matrix 3 MSB by Column](../temporal_5strata/reports_bias_train_80pct_r26/fig_r26_w3_msb_by_col.png)
![Matrix 3 LSB by Column](../temporal_5strata/reports_bias_train_80pct_r26/fig_r26_w3_lsb_by_col.png)
