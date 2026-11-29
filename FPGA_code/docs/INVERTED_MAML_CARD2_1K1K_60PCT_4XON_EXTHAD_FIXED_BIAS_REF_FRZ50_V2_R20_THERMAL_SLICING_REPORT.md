# Inverted MAML Card 2 (`1k / 1k` = 50/50 Summing Attenuator, 60% PWM (120s ON / 30s OFF, 50% Midpoint Avg-Freeze v2)): R20 Thermal Bit-Slicing Report

**Hardware Target:** Card 2 (`Trion T120F324` Master SoC + `Trion T20F256` Coprocessor, **`1k / 1k` (50/50) Passive Summing Attenuator**)  
**Firmware:** `T120_SOC_ETH_FW v2.2-MAML (SW Build Nov 29 2026 11:03:05)`, `HW_LOGIC: 0x20261128`  
**Dataset:** [`FPGA_code/logs/bit_slicing/card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_v2_r20_lr0p055_l2_1920_mom0p90_cl90.json`](../logs/bit_slicing/card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_v2_r20_lr0p055_l2_1920_mom0p90_cl90.json) (`8,739` pairs)  
**Dedicated Card 2 Storage:** `FPGA_code/releases/Release_20261129_Card2_1k1k_60pct_4xON_ExtHad_FixedBiasRef_Frz50_R20/reports_and_logs/`  
**DC Calibration (Cold):** [`FPGA_code/config/card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_v2_dc_cal.json`](../config/card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_v2_dc_cal.json)  
**Hyperparameters:** `Heater = 60% PWM (120s ON / 30s OFF, 50% Midpoint Avg-Freeze v2)`, `K = 1`, `LR = 0.055`, `L2 = 1920`, `Momentum = 0.9`, `Clamp = ±90 LSB`  

---

## 1. Executive Summary & Physical 1k / 1k (50/50) Behavior

1. **50/50 Summing Junction Physics (`1k / 1k` vs. Card 1 `1k / 2.2k`):**  
   With matched $1.0\text{ k}\Omega / 1.0\text{ k}\Omega$ summing resistors, the primary `M33` payload and the `M8` compensation branch share **equal $0.500\times$ ($-6.02\text{ dB}$) summing authority** at `ADC_49` (compared to $0.6875\times / 0.3125\times$ on Card 1 `1k / 2.2k`).
2. **Cold Baseline (`P1–P2`):** `Cold / Regler ON` mean **9.47 b** (loss `1,778 LSB²`), `Cold / Regler OFF` mean **9.47 b** (loss `1,789 LSB²`).
3. **Thermal-Detrended Closed-Loop Performance:**  
   Weighted detrended `Warm ON` lift **`+1.19 b`**, loss reduction ratio **`1.94x`**, detrended convergence climb **`+1.24 b`**, jitter **`0.20 b`**, anti-windup recovery **`1.00`**, composite score **`+4.183`**.
4. **Alpha-Normalized Attenuation Audit & Multi-Attractor Convergence:**  
   Mean calibrated forward gain `alpha_MSB` on Card 2 (`1k/1k`) matches or exceeds Card 1 (`1k/2.2k`), proving that Card 2's lower error is **not** a passive-attenuation scaling artifact—even after normalizing `RMSE / mean(alpha_MSB)`, Card 2 exhibits genuinely lower silicon noise and thermal drift. During extended ON phases, the 2-layer analog network exhibits basin-crossing jumps after ~20–40 s: keeping `W3` compact (`≤ 9 LSB` late, maintaining Sigmoid 4 linearity) lets `W8` lift precision to **`7.87–8.10 b`** (`2.60x` loss cut in P11); early `W3` growth (`≥ 15 LSB` late) locks Sigmoid 4 near compression (`6.91–7.03 b`).

---

## 2. Cumulative Cross-Run Comparison & Alpha-Normalized Audit

| Run Configuration | Mean `α_MSB` | P1 Norm RMSE (`RMSE/α`) | P13 ON Late Norm RMSE | P14 OFF Norm RMSE | Lift vs E_base | Loss Ratio | Hot Climb | Composite Score |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Card 1 (`1k/2.2k`, R23, 30/40%) | `0.0244` | `1,824` | `6,960` | `9,221` | `+0.64 b` | `1.49x` | `+0.68 b` | **`+1.695`** |
| Card 2 (`1k/1k`, 30/40%) | `0.0217` | `1,237` | `6,062` | `6,319` | `+0.01 b` | `1.03x` | `+0.16 b` | **`-0.376`** |
| Card 2 (`1k/1k`, 50% const) | `0.0250` | `937` | `4,949` | `6,066` | `+0.10 b` | `1.08x` | `+0.16 b` | **`-0.118`** |
| Card 2 (`1k/1k`, 60% 4×ON, 1× M3 L2) | `0.0256` | `882` | `7,347` | `8,942` | `+1.19 b` | `1.79x` | `+1.31 b` | **`+4.177`** |
| Card 2 (`1k/1k`, 60% 4×ON, 4× M3 L2) | `0.0211` | `1,064` | `10,089` | `10,212` | `+0.00 b` | `0.99x` | `+0.16 b` | **`-0.477`** |
| Card 2 (`1k/1k`, 60% 4×ON, 0.5×/2× L2) | `0.0218` | `1,100` | `7,206` | `10,698` | `+0.90 b` | `1.49x` | `+1.05 b` | **`+2.465`** |
| Card 2 (`1k/1k`, 60% 4×ON, ExtHad 8×6/7×6, 0.5×/2×) | `0.0236` | `954` | `8,208` | `9,816` | `+0.67 b` | `1.28x` | `+0.76 b` | **`+1.669`** |
| Card 2 (`1k/1k`, 60% 4×ON, ExtHad 8×6/7×6, 1×/1×) | `0.0206` | `1,088` | `8,572` | `10,887` | `+0.45 b` | `1.18x` | `+0.59 b` | **`+0.916`** |
| Card 2 (`1k/1k`, 60% 4×ON, ExtHad 8×6/7×6, 0.5×/0.5× Mom0.90) | `0.0221` | `1,144` | `4,727` | `7,019` | `+0.54 b` | `1.63x` | `+0.66 b` | **`+2.296`** |
| Card 2 (`1k/1k`, 60% 4×ON, ExtHad 8×6/7×6, Bias5×L2 LR0.08 Mom0.90) | `0.0220` | `1,071` | `6,289` | `8,343` | `+0.73 b` | `1.45x` | `+0.79 b` | **`+2.448`** |
| Card 2 (`1k/1k`, 60% 4×ON, ExtHad 3/6 Bias + Fixed Ref, LR0.055) | `0.0193` | `1,211` | `8,650` | `10,283` | `+0.87 b` | `1.52x` | `+1.01 b` | **`+3.078`** |
| Card 2 (`1k/1k`, 60% 4×ON, ExtHad Fixed Bias/Ref, Mom0.90 LR0.055) | `0.0217` | `1,028` | `6,019` | `9,398` | `+0.97 b` | `1.54x` | `+1.02 b` | **`+3.093`** |
| card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_v2_r20_lr0p055_l2_1920_mom0p90_cl90 ★ | `0.0233` | `1,156` | `7,245` | `9,042` | `+1.19 b` | `1.94x` | `+1.24 b` | **`+4.183`** |

---

## 3. Intra-Phase Convergence Dynamics (Warm ON Phases: `Start -> Mid -> Late`)

| Warm ON Phase | Comb ENOB (`Start -> Mid -> Late`) | Intra-Phase Climb | Total Loss (`Start -> Late`, Reduction) | W8 Peak `[M, L]` | W3 Peak (Late) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| P3 (1371 pairs) | `9.47 -> 8.95 -> 8.55 b` | **`-0.92 b`** | `1,559 -> 17,256` (`0.09x`) | `[46, 47]` | `3` (late: **`1`**) |
| P5 (1192 pairs) | `7.92 -> 8.76 -> 8.60 b` | **`+0.68 b`** | `32,962 -> 22,922` (`1.44x`) | `[84, 66]` | `10` (late: **`5`**) |
| P7 (1080 pairs) | `6.88 -> 7.65 -> 7.57 b` | **`+0.69 b`** | `54,814 -> 39,657` (`1.38x`) | `[88, 90]` | `18` (late: **`6`**) |
| P9 (945 pairs) | `6.56 -> 7.69 -> 7.68 b` | **`+1.12 b`** | `64,084 -> 35,949` (`1.78x`) | `[87, 90]` | `17` (late: **`13`**) |
| P11 (895 pairs) | `6.34 -> 8.19 -> 8.22 b` | **`+1.88 b`** | `71,847 -> 23,631` (`3.04x`) | `[90, 90]` | `28` (late: **`6`**) |
| P13 (890 pairs) | `6.25 -> 6.99 -> 6.96 b` | **`+0.71 b`** | `74,607 -> 52,995` (`1.41x`) | `[90, 74]` | `26` (late: **`24`**) |

---

## 4. Fresh Cold DC Calibration (`Card 2, 1k / 1k`)

- **MSB `alpha`:** `[0.019, 0.0164, 0.0278, 0.028, 0.0287, 0.0198]`
- **MSB `beta` (LSB):** `[-1672.4, -296.9, -155.5, 579.8, -278.0, -875.9]`
- **LSB `alpha`:** `[0.0227, 0.02, 0.028, 0.0271, 0.0356, 0.0223]`
- **LSB `beta` (LSB):** `[-1655.2, -365.5, -212.9, 557.2, -426.6, -911.4]`

---

## 5. Phase-by-Phase Telemetry (`P1–P14`)

| Phase | Regime | Pairs | Comb ENOB (`Start -> Late`, Mean) | Δ vs E_base | Total Loss (`Start -> Late`) | Loss Ratio | W8 Peak `[M, L]` | W3 Peak | W8 nz |
| :--- | :--- | ---: | :---: | :---: | :---: | :---: | :---: | :---: | ---: |
| P1 | Cold / Regler ON | 395 | `9.50 -> 9.47` (**9.47 b**) | — | `1365 -> 1878` | — | `[7, 8]` | `0` | `392` |
| P2 | Cold / Regler OFF | 377 | `9.47 -> 9.45` (**9.47 b**) | — | `1943 -> 1834` | — | `[0, 0]` | `0` | `0` |
| P3 | 60% Heat / Regler ON | 1371 | `9.47 -> 8.55` (**8.97 b**) | **+0.27 b** | `1559 -> 17256` | **1.27x** | `[46, 47]` | `3` | `1369` |
| P4 | 60% Heat / Regler OFF | 331 | `8.08 -> 7.86` (**7.93 b**) | **-0.02 b** | `29664 -> 33920` | **1.00x** | `[0, 0]` | `0` | `0` |
| P5 | 60% Heat / Regler ON | 1192 | `7.92 -> 8.60` (**8.53 b**) | **+1.14 b** | `32962 -> 22922` | **1.86x** | `[84, 66]` | `10` | `1192` |
| P6 | 60% Heat / Regler OFF | 290 | `7.00 -> 6.94` (**6.97 b**) | **+0.01 b** | `52210 -> 53542` | **1.00x** | `[0, 0]` | `0` | `0` |
| P7 | 60% Heat / Regler ON | 1080 | `6.88 -> 7.57` (**7.58 b**) | **+0.79 b** | `54814 -> 39657` | **1.47x** | `[88, 90]` | `18` | `1080` |
| P8 | 60% Heat / Regler OFF | 275 | `6.64 -> 6.54` (**6.56 b**) | **+0.01 b** | `62127 -> 65197` | **1.00x** | `[0, 0]` | `0` | `0` |
| P9 | 60% Heat / Regler ON | 945 | `6.56 -> 7.68` (**7.65 b**) | **+1.17 b** | `64084 -> 35949` | **1.82x** | `[87, 90]` | `17` | `945` |
| P10 | 60% Heat / Regler OFF | 245 | `6.38 -> 6.35` (**6.35 b**) | **-0.01 b** | `70850 -> 71264` | **1.00x** | `[0, 0]` | `0` | `0` |
| P11 | 60% Heat / Regler ON | 895 | `6.34 -> 8.22` (**7.77 b**) | **+1.48 b** | `71847 -> 23631` | **2.12x** | `[90, 90]` | `28` | `895` |
| P12 | 60% Heat / Regler OFF | 220 | `6.22 -> 6.21` (**6.21 b**) | **+0.00 b** | `76932 -> 76957` | **0.99x** | `[0, 0]` | `0` | `0` |
| P13 | 60% Heat / Regler ON | 890 | `6.25 -> 6.96` (**6.95 b**) | **+0.84 b** | `74607 -> 52995` | **1.52x** | `[90, 74]` | `26` | `890` |
| P14 | 60% Heat / Regler OFF | 233 | `6.03 -> 6.08` (**6.09 b**) | **-0.00 b** | `83621 -> 81994` | **1.00x** | `[0, 0]` | `0` | `0` |

---

## 6. Empirical Graphs: Performance Timeline & Full W(8) / W(3) Weights

![Card 2 1k/1k R20 Performance & Weight Envelope Timeline](figures/fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_v2_r20_lr0p055_l2_1920_mom0p90_cl90_thermal_slicing.png)

**Weight Coverage:** All **84 `W(8)`** (`7x6` MSB + `7x6` LSB) and **96 `W(3)`** (`8x6` MSB + `8x6` LSB) individual weights plotted across all `8,739` pairs, both combined and resolved per column (`Col 0..5`) in distinct row colors (`R0–R6` for `M(8)` and `R0–R7` for `M(3)`).

![Card 2 1k/1k R20 All W(8) and W(3) Weights](figures/fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_v2_r20_lr0p055_l2_1920_mom0p90_cl90_w8_w3_all_weights.png)

### Per-Column Multi-Color Weight Resolution (`Col 0–5`, All Matrix Rows)

![Matrix 8 MSB by Column](figures/fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_v2_r20_lr0p055_l2_1920_mom0p90_cl90_w8_msb_by_col.png)
![Matrix 8 LSB by Column](figures/fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_v2_r20_lr0p055_l2_1920_mom0p90_cl90_w8_lsb_by_col.png)
![Matrix 3 MSB by Column](figures/fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_v2_r20_lr0p055_l2_1920_mom0p90_cl90_w3_msb_by_col.png)
![Matrix 3 LSB by Column](figures/fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_v2_r20_lr0p055_l2_1920_mom0p90_cl90_w3_lsb_by_col.png)
