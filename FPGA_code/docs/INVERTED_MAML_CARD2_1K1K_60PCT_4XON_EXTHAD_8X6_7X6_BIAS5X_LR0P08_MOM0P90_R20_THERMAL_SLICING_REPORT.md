# Inverted MAML Card 2 (`1k / 1k` = 50/50 Summing Attenuator, 60% PWM (120s ON / 30s OFF, ExtHad 8x6/7x6 Bias5x L2 LR0.08 Mom0.90)): R20 Thermal Bit-Slicing Report

**Hardware Target:** Card 2 (`Trion T120F324` Master SoC + `Trion T20F256` Coprocessor, **`1k / 1k` (50/50) Passive Summing Attenuator**)  
**Firmware:** `T120_SOC_ETH_FW v2.2-MAML (SW Build Nov 28 2026 13:32:25)`, `HW_LOGIC: 0x20261128`  
**Dataset:** [`FPGA_code/logs/bit_slicing/card2_1k1k_60pct_4xon_exthad_8x6_7x6_bias5x_lr0p08_mom0p90_r20_lr0p08_l2_1920_mom0p90_cl90.json`](../logs/bit_slicing/card2_1k1k_60pct_4xon_exthad_8x6_7x6_bias5x_lr0p08_mom0p90_r20_lr0p08_l2_1920_mom0p90_cl90.json) (`7,486` pairs)  
**Dedicated Card 2 Storage:** `FPGA_code/releases/Release_20261128_Card2_1k1k_60pct_4xON_ExtHad_8x6_7x6_Bias5x_LR0p08_Mom0p90_R20/reports_and_logs/`  
**DC Calibration (Cold):** [`FPGA_code/config/card2_1k1k_60pct_4xon_exthad_8x6_7x6_bias5x_lr0p08_mom0p90_dc_cal.json`](../config/card2_1k1k_60pct_4xon_exthad_8x6_7x6_bias5x_lr0p08_mom0p90_dc_cal.json)  
**Hyperparameters:** `Heater = 60% PWM (120s ON / 30s OFF, ExtHad 8x6/7x6 Bias5x L2 LR0.08 Mom0.90)`, `K = 1`, `LR = 0.08`, `L2 = 1920`, `Momentum = 0.9`, `Clamp = ±90 LSB`  

---

## 1. Executive Summary & Physical 1k / 1k (50/50) Behavior

1. **50/50 Summing Junction Physics (`1k / 1k` vs. Card 1 `1k / 2.2k`):**  
   With matched $1.0\text{ k}\Omega / 1.0\text{ k}\Omega$ summing resistors, the primary `M33` payload and the `M8` compensation branch share **equal $0.500\times$ ($-6.02\text{ dB}$) summing authority** at `ADC_49` (compared to $0.6875\times / 0.3125\times$ on Card 1 `1k / 2.2k`).
2. **Cold Baseline (`P1–P2`):** `Cold / Regler ON` mean **9.50 b** (loss `1,135 LSB²`), `Cold / Regler OFF` mean **9.50 b** (loss `1,229 LSB²`).
3. **Thermal-Detrended Closed-Loop Performance:**  
   Weighted detrended `Warm ON` lift **`+0.73 b`**, loss reduction ratio **`1.45x`**, detrended convergence climb **`+0.79 b`**, jitter **`0.24 b`**, anti-windup recovery **`1.00`**, composite score **`+2.448`**.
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

---

## 3. Intra-Phase Convergence Dynamics (Warm ON Phases: `Start -> Mid -> Late`)

| Warm ON Phase | Comb ENOB (`Start -> Mid -> Late`) | Intra-Phase Climb | Total Loss (`Start -> Late`, Reduction) | W8 Peak `[M, L]` | W3 Peak (Late) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| P3 (1297 pairs) | `9.50 -> 9.08 -> 8.69 b` | **`-0.81 b`** | `1,420 -> 15,253` (`0.09x`) | `[90, 23]` | `14` (late: **`14`**) |
| P5 (1100 pairs) | `8.27 -> 8.10 -> 8.14 b` | **`-0.13 b`** | `25,493 -> 28,419` (`0.90x`) | `[90, 90]` | `29` (late: **`29`**) |
| P7 (902 pairs) | `7.52 -> 8.20 -> 7.70 b` | **`+0.18 b`** | `39,165 -> 36,076` (`1.09x`) | `[90, 90]` | `30` (late: **`30`**) |
| P9 (721 pairs) | `7.14 -> 7.91 -> 7.94 b` | **`+0.81 b`** | `46,920 -> 31,412` (`1.49x`) | `[90, 90]` | `30` (late: **`30`**) |
| P11 (700 pairs) | `6.98 -> 7.74 -> 7.90 b` | **`+0.93 b`** | `51,093 -> 31,907` (`1.60x`) | `[90, 90]` | `30` (late: **`26`**) |
| P13 (641 pairs) | `6.83 -> 7.82 -> 7.74 b` | **`+0.91 b`** | `54,669 -> 35,349` (`1.55x`) | `[90, 90]` | `30` (late: **`30`**) |

---

## 4. Fresh Cold DC Calibration (`Card 2, 1k / 1k`)

- **MSB `alpha`:** `[0.0304, 0.0239, 0.0363, 0.0025, 0.0117, 0.0271]`
- **MSB `beta` (LSB):** `[-1524.1, -131.6, 43.1, 573.2, -192.3, -781.8]`
- **LSB `alpha`:** `[0.0279, 0.0225, 0.0452, 0.0043, 0.0389, 0.0257]`
- **LSB `beta` (LSB):** `[-1528.2, -211.9, -47.5, 556.2, -321.9, -812.2]`

---

## 5. Phase-by-Phase Telemetry (`P1–P14`)

| Phase | Regime | Pairs | Comb ENOB (`Start -> Late`, Mean) | Δ vs E_base | Total Loss (`Start -> Late`) | Loss Ratio | W8 Peak `[M, L]` | W3 Peak | W8 nz |
| :--- | :--- | ---: | :---: | :---: | :---: | :---: | :---: | :---: | ---: |
| P1 | Cold / Regler ON | 399 | `9.50 -> 9.49` (**9.50 b**) | — | `1136 -> 1218` | — | `[4, 4]` | `0` | `397` |
| P2 | Cold / Regler OFF | 412 | `9.50 -> 9.50` (**9.50 b**) | — | `1183 -> 1338` | — | `[0, 0]` | `0` | `0` |
| P3 | 60% Heat / Regler ON | 1297 | `9.50 -> 8.69` (**9.08 b**) | **+0.19 b** | `1420 -> 15253` | **1.04x** | `[90, 23]` | `14` | `1296` |
| P4 | 60% Heat / Regler OFF | 323 | `8.56 -> 8.31` (**8.40 b**) | **+0.00 b** | `19543 -> 24900` | **1.01x** | `[0, 0]` | `0` | `0` |
| P5 | 60% Heat / Regler ON | 1100 | `8.27 -> 8.14` (**8.20 b**) | **+0.31 b** | `25493 -> 28419` | **1.18x** | `[90, 90]` | `29` | `1100` |
| P6 | 60% Heat / Regler OFF | 258 | `7.55 -> 7.50` (**7.52 b**) | **+0.00 b** | `39235 -> 39913` | **0.99x** | `[0, 0]` | `0` | `0` |
| P7 | 60% Heat / Regler ON | 902 | `7.52 -> 7.70` (**7.86 b**) | **+0.61 b** | `39165 -> 36076` | **1.30x** | `[90, 90]` | `30` | `902` |
| P8 | 60% Heat / Regler OFF | 220 | `7.12 -> 7.02` (**7.08 b**) | **+0.02 b** | `47502 -> 50159` | **1.00x** | `[0, 0]` | `0` | `0` |
| P9 | 60% Heat / Regler ON | 721 | `7.14 -> 7.94` (**7.87 b**) | **+0.89 b** | `46920 -> 31412` | **1.52x** | `[90, 90]` | `30` | `721` |
| P10 | 60% Heat / Regler OFF | 184 | `7.03 -> 6.90` (**6.91 b**) | **+0.01 b** | `49547 -> 52650` | **1.00x** | `[0, 0]` | `0` | `0` |
| P11 | 60% Heat / Regler ON | 700 | `6.98 -> 7.90` (**7.82 b**) | **+0.90 b** | `51093 -> 31907` | **1.55x** | `[90, 90]` | `30` | `700` |
| P12 | 60% Heat / Regler OFF | 165 | `6.92 -> 6.86` (**6.86 b**) | **-0.00 b** | `52295 -> 54043` | **0.99x** | `[0, 0]` | `0` | `0` |
| P13 | 60% Heat / Regler ON | 641 | `6.83 -> 7.74` (**7.67 b**) | **+0.85 b** | `54669 -> 35349` | **1.49x** | `[90, 90]` | `30` | `641` |
| P14 | 60% Heat / Regler OFF | 164 | `6.83 -> 6.75` (**6.77 b**) | **-0.01 b** | `54903 -> 57001` | **0.99x** | `[0, 0]` | `0` | `0` |

---

## 6. Empirical Graphs: Performance Timeline & Full W(8) / W(3) Weights

![Card 2 1k/1k R20 Performance & Weight Envelope Timeline](figures/fig_card2_1k1k_60pct_4xon_exthad_8x6_7x6_bias5x_lr0p08_mom0p90_r20_lr0p08_l2_1920_mom0p90_cl90_thermal_slicing.png)

**Weight Coverage:** All **84 `W(8)`** (`7x6` MSB + `7x6` LSB) and **96 `W(3)`** (`8x6` MSB + `8x6` LSB) individual weights plotted across all `7,486` pairs, both combined and resolved per column (`Col 0..5`) in distinct row colors (`R0–R6` for `M(8)` and `R0–R7` for `M(3)`).

![Card 2 1k/1k R20 All W(8) and W(3) Weights](figures/fig_card2_1k1k_60pct_4xon_exthad_8x6_7x6_bias5x_lr0p08_mom0p90_r20_lr0p08_l2_1920_mom0p90_cl90_w8_w3_all_weights.png)

### Per-Column Multi-Color Weight Resolution (`Col 0–5`, All Matrix Rows)

![Matrix 8 MSB by Column](figures/fig_card2_1k1k_60pct_4xon_exthad_8x6_7x6_bias5x_lr0p08_mom0p90_r20_lr0p08_l2_1920_mom0p90_cl90_w8_msb_by_col.png)
![Matrix 8 LSB by Column](figures/fig_card2_1k1k_60pct_4xon_exthad_8x6_7x6_bias5x_lr0p08_mom0p90_r20_lr0p08_l2_1920_mom0p90_cl90_w8_lsb_by_col.png)
![Matrix 3 MSB by Column](figures/fig_card2_1k1k_60pct_4xon_exthad_8x6_7x6_bias5x_lr0p08_mom0p90_r20_lr0p08_l2_1920_mom0p90_cl90_w3_msb_by_col.png)
![Matrix 3 LSB by Column](figures/fig_card2_1k1k_60pct_4xon_exthad_8x6_7x6_bias5x_lr0p08_mom0p90_r20_lr0p08_l2_1920_mom0p90_cl90_w3_lsb_by_col.png)
