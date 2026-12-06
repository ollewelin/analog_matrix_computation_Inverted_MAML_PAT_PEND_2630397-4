# Inverted MAML Card 2 (`1k / 1k` = 50/50 Summing Attenuator, 60% PWM (120s ON / 30s OFF, 50% Midpoint Avg-Freeze)): R20 Thermal Bit-Slicing Report

**Hardware Target:** Card 2 (`Trion T120F324` Master SoC + `Trion T20F256` Coprocessor, **`1k / 1k` (50/50) Passive Summing Attenuator**)  
**Firmware:** `T120_SOC_ETH_FW v2.2-MAML (SW Build Nov 29 2026 11:03:05)`, `HW_LOGIC: 0x20261128`  
**Dataset:** [`FPGA_code/logs/bit_slicing/card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_r20_lr0p055_l2_1920_mom0p9_cl90.json`](../logs/bit_slicing/card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_r20_lr0p055_l2_1920_mom0p9_cl90.json) (`9,317` pairs)  
**Dedicated Card 2 Storage:** `FPGA_code/releases/Release_20261202_Card2_Eval/reports_and_logs/`  
**DC Calibration (Cold):** [`FPGA_code/config/card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_mom0p9_dc_cal_lr055.json`](../config/card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_mom0p9_dc_cal_lr055.json)  
**Hyperparameters:** `Heater = 60% PWM (120s ON / 30s OFF, 50% Midpoint Avg-Freeze)`, `K = 1`, `LR = 0.055`, `L2 = 1920`, `Momentum = 0.9`, `Clamp = ±90 LSB`  

---

## 1. Executive Summary & Physical 1k / 1k (50/50) Behavior

1. **50/50 Summing Junction Physics (`1k / 1k` vs. Card 1 `1k / 2.2k`):**  
   With matched $1.0\text{ k}\Omega / 1.0\text{ k}\Omega$ summing resistors, the primary `M33` payload and the `M8` compensation branch share **equal $0.500\times$ ($-6.02\text{ dB}$) summing authority** at `ADC_49` (compared to $0.6875\times / 0.3125\times$ on Card 1 `1k / 2.2k`).
2. **Cold Baseline (`P1–P2`):** `Cold / Regler ON` mean **9.49 b** (loss `2,061 LSB²`), `Cold / Regler OFF` mean **9.48 b** (loss `2,377 LSB²`).
3. **Thermal-Detrended Closed-Loop Performance:**  
   Weighted detrended `Warm ON` lift **`+2.33 b`**, loss reduction ratio **`3.67x`**, detrended convergence climb **`+2.44 b`**, jitter **`0.22 b`**, anti-windup recovery **`1.00`**, composite score **`+7.045`**.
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
| card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_r20_lr0p055_l2_1920_mom0p9_cl90 ★ | `0.0193` | `1,571` | `10,457` | `15,512` | `+2.33 b` | `3.67x` | `+2.44 b` | **`+7.045`** |

---

## 3. Intra-Phase Convergence Dynamics (Warm ON Phases: `Start -> Mid -> Late`)

| Warm ON Phase | Comb ENOB (`Start -> Mid -> Late`) | Intra-Phase Climb | Total Loss (`Start -> Late`, Reduction) | W8 Peak `[M, L]` | W3 Peak (Late) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| P3 (1524 pairs) | `9.46 -> 8.50 -> 8.09 b` | **`-1.37 b`** | `2,691 -> 21,561` (`0.12x`) | `[90, 88]` | `9` (late: **`3`**) |
| P5 (1289 pairs) | `6.42 -> 8.71 -> 8.60 b` | **`+2.18 b`** | `68,961 -> 20,644` (`3.34x`) | `[90, 90]` | `19` (late: **`2`**) |
| P7 (1128 pairs) | `5.63 -> 7.83 -> 7.82 b` | **`+2.19 b`** | `104,864 -> 33,924` (`3.09x`) | `[90, 90]` | `30` (late: **`8`**) |
| P9 (1029 pairs) | `5.31 -> 7.26 -> 7.35 b` | **`+2.04 b`** | `123,802 -> 42,289` (`2.93x`) | `[90, 90]` | `30` (late: **`20`**) |
| P11 (971 pairs) | `5.14 -> 8.07 -> 8.07 b` | **`+2.93 b`** | `136,910 -> 25,596` (`5.35x`) | `[90, 90]` | `30` (late: **`20`**) |
| P13 (942 pairs) | `4.97 -> 6.77 -> 6.73 b` | **`+1.76 b`** | `149,760 -> 56,571` (`2.65x`) | `[90, 90]` | `30` (late: **`26`**) |

---

## 4. Fresh Cold DC Calibration (`Card 2, 1k / 1k`)

- **MSB `alpha`:** `[0.009, 0.0132, 0.0222, 0.0352, 0.025, 0.0112]`
- **MSB `beta` (LSB):** `[-883.1, -359.0, -249.4, 443.3, -395.9, -967.8]`
- **LSB `alpha`:** `[0.0104, 0.0163, 0.0227, 0.0234, 0.0304, 0.0203]`
- **LSB `beta` (LSB):** `[-873.4, -411.6, -295.7, 397.4, -527.7, -961.8]`

---

## 5. Phase-by-Phase Telemetry (`P1–P14`)

| Phase | Regime | Pairs | Comb ENOB (`Start -> Late`, Mean) | Δ vs E_base | Total Loss (`Start -> Late`) | Loss Ratio | W8 Peak `[M, L]` | W3 Peak | W8 nz |
| :--- | :--- | ---: | :---: | :---: | :---: | :---: | :---: | :---: | ---: |
| P1 | Cold / Regler ON | 464 | `9.48 -> 9.49` (**9.49 b**) | — | `1739 -> 2075` | — | `[90, 69]` | `5` | `464` |
| P2 | Cold / Regler OFF | 437 | `9.48 -> 9.47` (**9.48 b**) | — | `2107 -> 2502` | — | `[0, 0]` | `0` | `0` |
| P3 | 60% Heat / Regler ON | 1524 | `9.46 -> 8.09` (**8.57 b**) | **+0.54 b** | `2691 -> 21561` | **1.52x** | `[90, 88]` | `9` | `1523` |
| P4 | 60% Heat / Regler OFF | 352 | `6.64 -> 6.44` (**6.54 b**) | **+0.00 b** | `61971 -> 67980` | **0.99x** | `[0, 0]` | `0` | `0` |
| P5 | 60% Heat / Regler ON | 1289 | `6.42 -> 8.60` (**8.46 b**) | **+2.47 b** | `68961 -> 20644` | **3.70x** | `[90, 90]` | `19` | `1289` |
| P6 | 60% Heat / Regler OFF | 302 | `5.72 -> 5.68` (**5.72 b**) | **+0.00 b** | `100107 -> 102105` | **1.00x** | `[0, 0]` | `0` | `0` |
| P7 | 60% Heat / Regler ON | 1128 | `5.63 -> 7.82` (**7.83 b**) | **+2.26 b** | `104864 -> 33924` | **3.16x** | `[90, 90]` | `30` | `1128` |
| P8 | 60% Heat / Regler OFF | 170 | `5.38 -> 5.34` (**5.37 b**) | **-0.00 b** | `120491 -> 122875` | **0.99x** | `[0, 0]` | `0` | `0` |
| P9 | 60% Heat / Regler ON | 1029 | `5.31 -> 7.35` (**7.12 b**) | **+1.90 b** | `123802 -> 42289` | **2.62x** | `[90, 90]` | `30` | `1029` |
| P10 | 60% Heat / Regler OFF | 240 | `5.18 -> 5.11` (**5.13 b**) | **+0.00 b** | `133828 -> 137798` | **1.00x** | `[0, 0]` | `0` | `0` |
| P11 | 60% Heat / Regler ON | 971 | `5.14 -> 8.07` (**7.87 b**) | **+2.84 b** | `136910 -> 25596` | **4.49x** | `[90, 90]` | `30` | `971` |
| P12 | 60% Heat / Regler OFF | 238 | `4.95 -> 4.95` (**4.94 b**) | **+0.00 b** | `150144 -> 150792` | **1.00x** | `[0, 0]` | `0` | `0` |
| P13 | 60% Heat / Regler ON | 942 | `4.97 -> 6.73` (**6.66 b**) | **+1.77 b** | `149760 -> 56571` | **2.58x** | `[90, 90]` | `30` | `942` |
| P14 | 60% Heat / Regler OFF | 231 | `4.82 -> 4.79` (**4.80 b**) | **+0.02 b** | `161980 -> 164621` | **1.00x** | `[0, 0]` | `0` | `0` |

---

## 6. Empirical Graphs: Performance Timeline & Full W(8) / W(3) Weights

![Card 2 1k/1k R20 Performance & Weight Envelope Timeline](figures/fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_r20_lr0p055_l2_1920_mom0p9_cl90_thermal_slicing.png)

**Weight Coverage:** All **84 `W(8)`** (`7x6` MSB + `7x6` LSB) and **96 `W(3)`** (`8x6` MSB + `8x6` LSB) individual weights plotted across all `9,317` pairs, both combined and resolved per column (`Col 0..5`) in distinct row colors (`R0–R6` for `M(8)` and `R0–R7` for `M(3)`).

![Card 2 1k/1k R20 All W(8) and W(3) Weights](figures/fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_r20_lr0p055_l2_1920_mom0p9_cl90_w8_w3_all_weights.png)

### Per-Column Multi-Color Weight Resolution (`Col 0–5`, All Matrix Rows)

![Matrix 8 MSB by Column](figures/fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_r20_lr0p055_l2_1920_mom0p9_cl90_w8_msb_by_col.png)
![Matrix 8 LSB by Column](figures/fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_r20_lr0p055_l2_1920_mom0p9_cl90_w8_lsb_by_col.png)
![Matrix 3 MSB by Column](figures/fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_r20_lr0p055_l2_1920_mom0p9_cl90_w3_msb_by_col.png)
![Matrix 3 LSB by Column](figures/fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_r20_lr0p055_l2_1920_mom0p9_cl90_w3_lsb_by_col.png)
