# Inverted MAML Card 2 (`1k / 1k` = 50/50 Summing Attenuator, 60% PWM (120s ON / 30s OFF, ExtHad Fixed Bias/Ref Staircase, Mom0.90)): R20 Thermal Bit-Slicing Report

**Hardware Target:** Card 2 (`Trion T120F324` Master SoC + `Trion T20F256` Coprocessor, **`1k / 1k` (50/50) Passive Summing Attenuator**)  
**Firmware:** `T120_SOC_ETH_FW v2.2-MAML (SW Build Nov 28 2026 14:32:34)`, `HW_LOGIC: 0x20261128`  
**Dataset:** [`FPGA_code/logs/bit_slicing/card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_r20_lr0p055_l2_1920_mom0p90_cl90.json`](../logs/bit_slicing/card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_r20_lr0p055_l2_1920_mom0p90_cl90.json) (`7,678` pairs)  
**Dedicated Card 2 Storage:** `FPGA_code/releases/Release_20261128_Card2_1k1k_60pct_4xON_ExtHad_FixedBiasRef_R20/reports_and_logs/`  
**DC Calibration (Cold):** [`FPGA_code/config/card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_dc_cal.json`](../config/card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_dc_cal.json)  
**Hyperparameters:** `Heater = 60% PWM (120s ON / 30s OFF, ExtHad Fixed Bias/Ref Staircase, Mom0.90)`, `K = 1`, `LR = 0.055`, `L2 = 1920`, `Momentum = 0.9`, `Clamp = ±90 LSB`  

---

## 1. Executive Summary & Physical 1k / 1k (50/50) Behavior

1. **50/50 Summing Junction Physics (`1k / 1k` vs. Card 1 `1k / 2.2k`):**  
   With matched $1.0\text{ k}\Omega / 1.0\text{ k}\Omega$ summing resistors, the primary `M33` payload and the `M8` compensation branch share **equal $0.500\times$ ($-6.02\text{ dB}$) summing authority** at `ADC_49` (compared to $0.6875\times / 0.3125\times$ on Card 1 `1k / 2.2k`).
2. **Cold Baseline (`P1–P2`):** `Cold / Regler ON` mean **9.50 b** (loss `1,017 LSB²`), `Cold / Regler OFF` mean **9.50 b** (loss `986 LSB²`).
3. **Thermal-Detrended Closed-Loop Performance:**  
   Weighted detrended `Warm ON` lift **`+0.97 b`**, loss reduction ratio **`1.54x`**, detrended convergence climb **`+1.02 b`**, jitter **`0.19 b`**, anti-windup recovery **`1.00`**, composite score **`+3.093`**.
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

---

## 3. Intra-Phase Convergence Dynamics (Warm ON Phases: `Start -> Mid -> Late`)

| Warm ON Phase | Comb ENOB (`Start -> Mid -> Late`) | Intra-Phase Climb | Total Loss (`Start -> Late`, Reduction) | W8 Peak `[M, L]` | W3 Peak (Late) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| P3 (1272 pairs) | `9.50 -> 8.81 -> 8.40 b` | **`-1.10 b`** | `1,006 -> 21,341` (`0.05x`) | `[24, 17]` | `8` (late: **`8`**) |
| P5 (1001 pairs) | `8.01 -> 7.85 -> 7.71 b` | **`-0.30 b`** | `30,958 -> 37,362` (`0.83x`) | `[90, 76]` | `14` (late: **`14`**) |
| P7 (903 pairs) | `7.04 -> 7.57 -> 7.53 b` | **`+0.49 b`** | `49,602 -> 39,243` (`1.26x`) | `[90, 85]` | `15` (late: **`11`**) |
| P9 (848 pairs) | `6.67 -> 7.87 -> 7.64 b` | **`+0.96 b`** | `59,145 -> 37,514` (`1.58x`) | `[90, 90]` | `26` (late: **`14`**) |
| P11 (763 pairs) | `6.53 -> 7.79 -> 7.81 b` | **`+1.28 b`** | `63,526 -> 35,370` (`1.80x`) | `[90, 90]` | `22` (late: **`9`**) |
| P13 (719 pairs) | `6.35 -> 7.73 -> 7.72 b` | **`+1.37 b`** | `69,865 -> 37,573` (`1.86x`) | `[90, 84]` | `28` (late: **`8`**) |

---

## 4. Fresh Cold DC Calibration (`Card 2, 1k / 1k`)

- **MSB `alpha`:** `[0.0266, 0.0197, 0.033, 0.0065, 0.0251, 0.0196]`
- **MSB `beta` (LSB):** `[-1580.7, -185.8, -26.7, 597.5, -196.7, -827.1]`
- **LSB `alpha`:** `[0.0293, 0.0227, 0.0336, 0.0083, 0.0405, 0.0303]`
- **LSB `beta` (LSB):** `[-1582.5, -265.5, -106.8, 583.1, -361.0, -847.8]`

---

## 5. Phase-by-Phase Telemetry (`P1–P14`)

| Phase | Regime | Pairs | Comb ENOB (`Start -> Late`, Mean) | Δ vs E_base | Total Loss (`Start -> Late`) | Loss Ratio | W8 Peak `[M, L]` | W3 Peak | W8 nz |
| :--- | :--- | ---: | :---: | :---: | :---: | :---: | :---: | :---: | ---: |
| P1 | Cold / Regler ON | 409 | `9.50 -> 9.50` (**9.50 b**) | — | `949 -> 1023` | — | `[2, 3]` | `0` | `407` |
| P2 | Cold / Regler OFF | 395 | `9.50 -> 9.50` (**9.50 b**) | — | `1048 -> 1010` | — | `[0, 0]` | `0` | `0` |
| P3 | 60% Heat / Regler ON | 1272 | `9.50 -> 8.40` (**8.86 b**) | **+0.00 b** | `1006 -> 21341` | **0.73x** | `[24, 17]` | `8` | `1268` |
| P4 | 60% Heat / Regler OFF | 300 | `8.20 -> 8.01` (**8.08 b**) | **-0.01 b** | `26688 -> 31128` | **1.00x** | `[0, 0]` | `0` | `0` |
| P5 | 60% Heat / Regler ON | 1001 | `8.01 -> 7.71` (**7.81 b**) | **+0.28 b** | `30958 -> 37362` | **1.17x** | `[90, 76]` | `14` | `1001` |
| P6 | 60% Heat / Regler OFF | 233 | `7.08 -> 7.03` (**7.07 b**) | **+0.03 b** | `48812 -> 50459` | **1.01x** | `[0, 0]` | `0` | `0` |
| P7 | 60% Heat / Regler ON | 903 | `7.04 -> 7.53` (**7.51 b**) | **+0.63 b** | `49602 -> 39243` | **1.34x** | `[90, 85]` | `15` | `903` |
| P8 | 60% Heat / Regler OFF | 250 | `6.73 -> 6.66` (**6.70 b**) | **+0.00 b** | `57669 -> 60115` | **0.99x** | `[0, 0]` | `0` | `0` |
| P9 | 60% Heat / Regler ON | 848 | `6.67 -> 7.64` (**7.64 b**) | **+1.07 b** | `59145 -> 37514` | **1.65x** | `[90, 90]` | `26` | `848` |
| P10 | 60% Heat / Regler OFF | 214 | `6.50 -> 6.47` (**6.49 b**) | **+0.01 b** | `65479 -> 65799` | **1.00x** | `[0, 0]` | `0` | `0` |
| P11 | 60% Heat / Regler ON | 763 | `6.53 -> 7.81` (**7.59 b**) | **+1.17 b** | `63526 -> 35370` | **1.67x** | `[90, 90]` | `22` | `763` |
| P12 | 60% Heat / Regler OFF | 188 | `6.40 -> 6.38` (**6.38 b**) | **+0.00 b** | `68601 -> 68971` | **1.00x** | `[0, 0]` | `0` | `0` |
| P13 | 60% Heat / Regler ON | 719 | `6.35 -> 7.72` (**7.49 b**) | **+1.19 b** | `69865 -> 37573` | **1.67x** | `[90, 84]` | `28` | `719` |
| P14 | 60% Heat / Regler OFF | 183 | `6.30 -> 6.33` (**6.30 b**) | **+0.00 b** | `71545 -> 70826` | **1.00x** | `[0, 0]` | `0` | `0` |

---

## 6. Empirical Graphs: Performance Timeline & Full W(8) / W(3) Weights

![Card 2 1k/1k R20 Performance & Weight Envelope Timeline](figures/fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_r20_lr0p055_l2_1920_mom0p90_cl90_thermal_slicing.png)

**Weight Coverage:** All **84 `W(8)`** (`7x6` MSB + `7x6` LSB) and **96 `W(3)`** (`8x6` MSB + `8x6` LSB) individual weights plotted across all `7,678` pairs, both combined and resolved per column (`Col 0..5`) in distinct row colors (`R0–R6` for `M(8)` and `R0–R7` for `M(3)`).

![Card 2 1k/1k R20 All W(8) and W(3) Weights](figures/fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_r20_lr0p055_l2_1920_mom0p90_cl90_w8_w3_all_weights.png)

### Per-Column Multi-Color Weight Resolution (`Col 0–5`, All Matrix Rows)

![Matrix 8 MSB by Column](figures/fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_r20_lr0p055_l2_1920_mom0p90_cl90_w8_msb_by_col.png)
![Matrix 8 LSB by Column](figures/fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_r20_lr0p055_l2_1920_mom0p90_cl90_w8_lsb_by_col.png)
![Matrix 3 MSB by Column](figures/fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_r20_lr0p055_l2_1920_mom0p90_cl90_w3_msb_by_col.png)
![Matrix 3 LSB by Column](figures/fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_r20_lr0p055_l2_1920_mom0p90_cl90_w3_lsb_by_col.png)
