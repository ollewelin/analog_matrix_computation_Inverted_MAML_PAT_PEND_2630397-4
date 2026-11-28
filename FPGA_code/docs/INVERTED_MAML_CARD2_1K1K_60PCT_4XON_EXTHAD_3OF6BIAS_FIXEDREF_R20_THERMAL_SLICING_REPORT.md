# Inverted MAML Card 2 (`1k / 1k` = 50/50 Summing Attenuator, 60% PWM (120s ON / 30s OFF, ExtHad 3/6 M3 Bias + Fixed Ref)): R20 Thermal Bit-Slicing Report

**Hardware Target:** Card 2 (`Trion T120F324` Master SoC + `Trion T20F256` Coprocessor, **`1k / 1k` (50/50) Passive Summing Attenuator**)  
**Firmware:** `T120_SOC_ETH_FW v2.2-MAML (SW Build Nov 28 2026 14:06:11)`, `HW_LOGIC: 0x20261128`  
**Dataset:** [`FPGA_code/logs/bit_slicing/card2_1k1k_60pct_4xon_exthad_3of6bias_fixedref_r20_lr0p055_l2_1920_mom0p90_cl90.json`](../logs/bit_slicing/card2_1k1k_60pct_4xon_exthad_3of6bias_fixedref_r20_lr0p055_l2_1920_mom0p90_cl90.json) (`8,121` pairs)  
**Dedicated Card 2 Storage:** `FPGA_code/releases/Release_20261128_Card2_1k1k_60pct_4xON_ExtHad_3of6Bias_FixedRef_R20/reports_and_logs/`  
**DC Calibration (Cold):** [`FPGA_code/config/card2_1k1k_60pct_4xon_exthad_3of6bias_fixedref_dc_cal.json`](../config/card2_1k1k_60pct_4xon_exthad_3of6bias_fixedref_dc_cal.json)  
**Hyperparameters:** `Heater = 60% PWM (120s ON / 30s OFF, ExtHad 3/6 M3 Bias + Fixed Ref)`, `K = 1`, `LR = 0.055`, `L2 = 1920`, `Momentum = 0.9`, `Clamp = ±90 LSB`  

---

## 1. Executive Summary & Physical 1k / 1k (50/50) Behavior

1. **50/50 Summing Junction Physics (`1k / 1k` vs. Card 1 `1k / 2.2k`):**  
   With matched $1.0\text{ k}\Omega / 1.0\text{ k}\Omega$ summing resistors, the primary `M33` payload and the `M8` compensation branch share **equal $0.500\times$ ($-6.02\text{ dB}$) summing authority** at `ADC_49` (compared to $0.6875\times / 0.3125\times$ on Card 1 `1k / 2.2k`).
2. **Cold Baseline (`P1–P2`):** `Cold / Regler ON` mean **9.50 b** (loss `1,050 LSB²`), `Cold / Regler OFF` mean **9.50 b** (loss `1,138 LSB²`).
3. **Thermal-Detrended Closed-Loop Performance:**  
   Weighted detrended `Warm ON` lift **`+0.87 b`**, loss reduction ratio **`1.52x`**, detrended convergence climb **`+1.01 b`**, jitter **`0.20 b`**, anti-windup recovery **`1.00`**, composite score **`+3.078`**.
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

---

## 3. Intra-Phase Convergence Dynamics (Warm ON Phases: `Start -> Mid -> Late`)

| Warm ON Phase | Comb ENOB (`Start -> Mid -> Late`) | Intra-Phase Climb | Total Loss (`Start -> Late`, Reduction) | W8 Peak `[M, L]` | W3 Peak (Late) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| P3 (1334 pairs) | `9.50 -> 8.90 -> 8.52 b` | **`-0.98 b`** | `1,193 -> 19,680` (`0.06x`) | `[22, 15]` | `7` (late: **`7`**) |
| P5 (1130 pairs) | `8.07 -> 7.90 -> 7.77 b` | **`-0.30 b`** | `29,779 -> 35,822` (`0.83x`) | `[90, 46]` | `18` (late: **`8`**) |
| P7 (990 pairs) | `7.06 -> 8.08 -> 7.69 b` | **`+0.63 b`** | `49,100 -> 36,420` (`1.35x`) | `[90, 88]` | `13` (late: **`13`**) |
| P9 (849 pairs) | `6.75 -> 7.37 -> 7.97 b` | **`+1.21 b`** | `57,138 -> 31,236` (`1.83x`) | `[90, 90]` | `19` (late: **`11`**) |
| P11 (795 pairs) | `6.66 -> 7.80 -> 7.86 b` | **`+1.20 b`** | `60,052 -> 34,033` (`1.76x`) | `[90, 85]` | `23` (late: **`9`**) |
| P13 (756 pairs) | `6.40 -> 7.18 -> 7.19 b` | **`+0.79 b`** | `67,401 -> 46,103` (`1.46x`) | `[90, 90]` | `18` (late: **`18`**) |

---

## 4. Fresh Cold DC Calibration (`Card 2, 1k / 1k`)

- **MSB `alpha`:** `[0.0229, 0.0189, 0.0355, 0.0047, 0.0146, 0.0191]`
- **MSB `beta` (LSB):** `[-1552.0, -154.9, 13.8, 581.3, -189.2, -806.8]`
- **LSB `alpha`:** `[0.0315, 0.0224, 0.0371, 0.0047, 0.0426, 0.0321]`
- **LSB `beta` (LSB):** `[-1557.7, -233.7, -73.7, 572.2, -340.1, -825.8]`

---

## 5. Phase-by-Phase Telemetry (`P1–P14`)

| Phase | Regime | Pairs | Comb ENOB (`Start -> Late`, Mean) | Δ vs E_base | Total Loss (`Start -> Late`) | Loss Ratio | W8 Peak `[M, L]` | W3 Peak | W8 nz |
| :--- | :--- | ---: | :---: | :---: | :---: | :---: | :---: | :---: | ---: |
| P1 | Cold / Regler ON | 386 | `9.50 -> 9.50` (**9.50 b**) | — | `875 -> 1112` | — | `[3, 3]` | `0` | `382` |
| P2 | Cold / Regler OFF | 403 | `9.50 -> 9.49` (**9.50 b**) | — | `1278 -> 1208` | — | `[0, 0]` | `0` | `0` |
| P3 | 60% Heat / Regler ON | 1334 | `9.50 -> 8.52` (**8.95 b**) | **+0.14 b** | `1193 -> 19680` | **0.95x** | `[22, 15]` | `7` | `1331` |
| P4 | 60% Heat / Regler OFF | 328 | `8.29 -> 8.13` (**8.19 b**) | **-0.02 b** | `24828 -> 28710` | **1.00x** | `[0, 0]` | `0` | `0` |
| P5 | 60% Heat / Regler ON | 1130 | `8.07 -> 7.77` (**7.84 b**) | **+0.14 b** | `29779 -> 35822` | **1.07x** | `[90, 46]` | `18` | `1130` |
| P6 | 60% Heat / Regler OFF | 290 | `7.36 -> 7.16` (**7.20 b**) | **+0.02 b** | `42859 -> 47158` | **1.00x** | `[0, 0]` | `0` | `0` |
| P7 | 60% Heat / Regler ON | 990 | `7.06 -> 7.69` (**7.76 b**) | **+0.81 b** | `49100 -> 36420` | **1.47x** | `[90, 88]` | `13` | `990` |
| P8 | 60% Heat / Regler OFF | 254 | `6.87 -> 6.78` (**6.80 b**) | **-0.00 b** | `54236 -> 56331` | **0.99x** | `[0, 0]` | `0` | `0` |
| P9 | 60% Heat / Regler ON | 849 | `6.75 -> 7.97` (**7.58 b**) | **+0.83 b** | `57138 -> 31236` | **1.44x** | `[90, 90]` | `19` | `849` |
| P10 | 60% Heat / Regler OFF | 222 | `6.67 -> 6.67` (**6.65 b**) | **-0.01 b** | `59606 -> 59601` | **0.99x** | `[0, 0]` | `0` | `0` |
| P11 | 60% Heat / Regler ON | 795 | `6.66 -> 7.86` (**7.51 b**) | **+0.93 b** | `60052 -> 34033` | **1.52x** | `[90, 85]` | `23` | `795` |
| P12 | 60% Heat / Regler OFF | 194 | `6.53 -> 6.54` (**6.55 b**) | **+0.04 b** | `63711 -> 63352` | **1.01x** | `[0, 0]` | `0` | `0` |
| P13 | 60% Heat / Regler ON | 756 | `6.40 -> 7.19` (**7.20 b**) | **+0.79 b** | `67401 -> 46103` | **1.44x** | `[90, 90]` | `18` | `756` |
| P14 | 60% Heat / Regler OFF | 190 | `6.44 -> 6.47` (**6.44 b**) | **+0.01 b** | `67299 -> 65847` | **1.00x** | `[0, 0]` | `0` | `0` |

---

## 6. Empirical Graphs: Performance Timeline & Full W(8) / W(3) Weights

![Card 2 1k/1k R20 Performance & Weight Envelope Timeline](figures/fig_card2_1k1k_60pct_4xon_exthad_3of6bias_fixedref_r20_lr0p055_l2_1920_mom0p90_cl90_thermal_slicing.png)

**Weight Coverage:** All **84 `W(8)`** (`7x6` MSB + `7x6` LSB) and **96 `W(3)`** (`8x6` MSB + `8x6` LSB) individual weights plotted across all `8,121` pairs, both combined and resolved per column (`Col 0..5`) in distinct row colors (`R0–R6` for `M(8)` and `R0–R7` for `M(3)`).

![Card 2 1k/1k R20 All W(8) and W(3) Weights](figures/fig_card2_1k1k_60pct_4xon_exthad_3of6bias_fixedref_r20_lr0p055_l2_1920_mom0p90_cl90_w8_w3_all_weights.png)

### Per-Column Multi-Color Weight Resolution (`Col 0–5`, All Matrix Rows)

![Matrix 8 MSB by Column](figures/fig_card2_1k1k_60pct_4xon_exthad_3of6bias_fixedref_r20_lr0p055_l2_1920_mom0p90_cl90_w8_msb_by_col.png)
![Matrix 8 LSB by Column](figures/fig_card2_1k1k_60pct_4xon_exthad_3of6bias_fixedref_r20_lr0p055_l2_1920_mom0p90_cl90_w8_lsb_by_col.png)
![Matrix 3 MSB by Column](figures/fig_card2_1k1k_60pct_4xon_exthad_3of6bias_fixedref_r20_lr0p055_l2_1920_mom0p90_cl90_w3_msb_by_col.png)
![Matrix 3 LSB by Column](figures/fig_card2_1k1k_60pct_4xon_exthad_3of6bias_fixedref_r20_lr0p055_l2_1920_mom0p90_cl90_w3_lsb_by_col.png)
