# Inverted MAML Physical Silicon Report (r39): Card 1 (`1k/1k` Symmetric Summing) Breaks 9.20+ bit·ms in 5/5 Consecutive Blocks!

**Date:** 2026-12-17  
**Hardware Under Test:** **Card 1 (PCB v1.3.2, Upgraded from `1k/2.2k` → `1kΩ / 1kΩ` Symmetric Passive Summing)** — Second Independent Physical PCB Validating 9-Bit 2-Layer Analog Compensation!  
**Firmware:** `T120_SOC_ETH_FW v2.2-MAML (SW Build Dec 17 2026 17:53:56)`, `HW_LOGIC: 0x20261128`, Unified Clamp `±90 LSB`, `C10 Champion` Hyperparameters (`LR=0.035, L2=640, Mom=0.50, K=4, M3 LR=4x, M3 L2=0.125x`), Original `1.0x` Full-Swing `M(33)` Bit-Slicing Matrices  
**Temporal Window:** `[6.50..7.50 ms]` (5 strata, Card 1's individual analog sweet spot) | **Thermal Stress:** 60% Duty (4 on-board heaters)  
**Raw Data:** `FPGA_code/logs/bit_slicing/card1_1k1k_r39_c10_6p5to7p5ms_5block.json` (`3,938` pairs, 5 blocks)

---

## 1. Executive Summary — Second Independent PCB Surpasses Card 2 (`r33`)!

1. **5/5 Consecutive Restarts Break 9.20+ bit·ms (New Hardware Record):**
   - **5-Block Frozen Mean (`B01–B05`, `LR=0`):** **`9.255 ± 0.065 bit·ms`** (**Peak `9.378 bit·ms`** in `B02`!)
   - **Warm Steady-State Mean (`B02–B05`, 60% heat):** **`FRZ = 9.253 bit·ms`** vs **`OFF = 6.704 bit·ms`** → **Closed-Loop Thermal Lift = `+2.548 bit·ms`** (Peak `+2.820 bit·ms` in `B04`!).
   - **Causal Layer-1 `M(3)` Contribution (`B02–B05`):** **`Δ(M3) = +0.969 bit·ms`** (Peak **`+1.085 bit·ms`** in `B02`, consistent `+0.920..+1.085 bit·ms` across all 4 warm blocks!).
   - **Completely Unclamped & Zero Drift:** `M(3)` stayed within **`≤21 LSB`** (vs `±90 LSB` rail), `M(8)` stayed within **`≤30 LSB`** (vs `±90 LSB` rail), and Refclk staircase drift was **`0 LSB`** across all `3,938` pairs!

2. **Direct Before/After Proof on the Exact Same PCB (`1k/2.2k` vs `1k/1k`):**
   - Replacing only the 6 summing resistors on Card 1 from **`1k/2.2k`** (`r38`, 31.25% comp authority) to **`1k/1k`** (`r39`, 50.0% comp authority) — keeping the exact same PCB, firmware, `1.0x` full-swing `M(33)` matrices, hyperparameters, and `[6.50..7.50 ms]` window — jumped steady-state warm `FRZ` from **`6.238 bit·ms` (hard-clamped at `±90 LSB`)** straight to **`9.253 bit·ms` (unclamped `≤28 LSB`)** — a **`+3.015 bit·ms` hardware improvement!**

---

## 2. Block-by-Block Results (`r39`, Card 1 `1k/1k`, `[6.50..7.50 ms]`)

| Block | `OFF` (bit·ms) | `TRN` (last 60s) | **`FRZ` (`LR=0`)** | `Lift` (`FRZ−OFF`) | `M3C` (`M8` only) | **`Δ(M3)`** | `M3 max` | `M8 max` | `ClkDr` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B01 | 8.916 | 9.305 | **9.263** | +0.347 | 8.708 | **+0.555** | 10 | 30 | 0 |
| B02 | 7.295 | 9.327 | **9.378** | +2.083 | 8.294 | **+1.085** | 21 | 28 | 0 |
| B03 | 6.690 | 9.154 | **9.222** | +2.532 | 8.280 | **+0.942** | 20 | 27 | 0 |
| B04 | 6.389 | 9.129 | **9.209** | +2.820 | 8.289 | **+0.920** | 20 | 27 | 0 |
| B05 | 6.444 | 9.102 | **9.202** | +2.757 | 8.275 | **+0.927** | 20 | 27 | 0 |
| **B02–B05 Warm Mean** | **6.704** | — | **9.253** | **+2.548** | **8.284** | **+0.969** | **21** | **28** | **0** |
| **Card 2 `r33` (`1k/1k`, 5–6 ms)** | **6.000** | — | **9.023** | **+3.023** | **6.070** | **+2.953** | **≤35** | **≤35** | **0** |

---

## 3. Figures (Timeline, Comparison & Colored Weights)

![Card 1 r39 5-Block Timeline](../temporal_5strata/reports_card1_1k1k_r39_9bit/fig1_r39_5block_timeline.png)

![Card 1 1k/1k vs 1k/2.2k & Waterfall](../temporal_5strata/reports_card1_1k1k_r39_9bit/fig2_r39_1k1k_vs_1k2p2k_and_waterfall.png)

![Card 1 r39 M3 MSB Weights](../temporal_5strata/reports_card1_1k1k_r39_9bit/fig3_r39_m3_msb_weights.png)

![Card 1 r39 M3 LSB Weights](../temporal_5strata/reports_card1_1k1k_r39_9bit/fig4_r39_m3_lsb_weights.png)

![Card 1 r39 M8 MSB Weights](../temporal_5strata/reports_card1_1k1k_r39_9bit/fig5_r39_m8_msb_weights.png)

![Card 1 r39 M8 LSB Weights](../temporal_5strata/reports_card1_1k1k_r39_9bit/fig6_r39_m8_lsb_weights.png)

---

## 4. Final Verification Page: 2-Stage Bit-Slicing Live Calculation Examples & `1k/1k` vs `1k/2.2k` Hardware Verdict

### 4.1 How the 2-Stage Bit-Slicing Method Works
Each `6×6` full-precision matrix-vector multiplication is split into two physical analog slices executed sequentially on the same hardware (`M_msb` carrying the upper 4-bit dynamic range and `M_lsb` carrying the 0.75-scaled lower refinement slice), each with its own independent Cold DC linear calibration `(alpha, beta)` mapping the ideal deterministic product `z_ideal = x @ M` to the 12-bit differential `ADC(49)` (`±2048 LSB = 2^11` full scale):
- Single-slice ENOB: `ENOB_slice = 11.0 − log2(max(RMSE_LSB, 1.0))` where `RMSE_LSB = sqrt(mean((ADC49_meas − y_target)^2))`
- 2-stage combined ENOB: `ENOB_comb = min(9.5, min(4.0, ENOB_MSB) + ENOB_LSB × min(1.0, ENOB_MSB / 4.0))`

#### Live Spot-Check Example 1 (`t = 7.0 ms`, Physical Card 1 `1k/1k`)
- **Stage 1 (MSB Slice, `M_msb`):**
  - Input vector `x` = `[31, -16, 4, 31, 6, -7]`
  - Ideal digital product `z_ideal = x @ M_msb` = `[1884.0, -611.0, 792.0, 605.0, 1002.0, -562.0]`
  - Calibrated digital target `y_target = z_ideal * alpha + beta` = `[-812.7, -585.8, -804.0, -485.9, -382.2, -323.0]`
  - **Actual Physical `ADC(49)` (`FRZ` compensated):** `[-820, -618, -799, -509, -411, -385]`
  - **Per-column error (`ADC49 − y_target`):** `[-7.3, -32.2, 5.0, -23.1, -28.8, -62.0]` LSB → **`RMSE = 32.47 LSB`** → **`ENOB_MSB = 11 − log2(32.47) = 5.979 bits`** *(vs uncomp `OFF`: `RMSE = 108.8 LSB`, `4.234 bits`)*
- **Stage 2 (LSB Slice, `M_lsb`):**
  - Input vector `x` = `[19, 32, -38, -33, -8, -12]`
  - Ideal digital product `z_ideal = x @ M_lsb` = `[-188.0, 399.0, -1229.0, -326.0, -275.0, -788.0]`
  - Calibrated digital target `y_target = z_ideal * alpha + beta` = `[-830.7, -637.5, -843.9, -551.1, -539.7, -411.9]`
  - **Actual Physical `ADC(49)` (`FRZ` compensated):** `[-851, -666, -857, -552, -573, -452]`
  - **Per-column error (`ADC49 − y_target`):** `[-20.3, -28.5, -13.1, -0.9, -33.3, -40.1]` LSB → **`RMSE = 26.18 LSB`** → **`ENOB_LSB = 11 − log2(26.18) = 6.290 bits`** *(vs uncomp `OFF`: `RMSE = 99.63 LSB`, `4.362 bits`)*
- **2-Stage Bit-Slicing Recombination:** `Comb = min(9.5, min(4.0, 5.979) + 6.290) = 9.500 bits` *(vs uncomp `OFF`: `8.362 bits`)*


#### Live Spot-Check Example 2 (`t = 7.0 ms`, Physical Card 1 `1k/1k`)
- **Stage 1 (MSB Slice, `M_msb`):**
  - Input vector `x` = `[-15, -16, -3, -9, 30, -5]`
  - Ideal digital product `z_ideal = x @ M_msb` = `[337.0, -1135.0, 278.0, -1073.0, 1023.0, -644.0]`
  - Calibrated digital target `y_target = z_ideal * alpha + beta` = `[-824.6, -590.0, -805.1, -502.0, -381.8, -324.9]`
  - **Actual Physical `ADC(49)` (`FRZ` compensated):** `[-813, -620, -808, -517, -452, -352]`
  - **Per-column error (`ADC49 − y_target`):** `[11.6, -30.0, -2.9, -15.0, -70.2, -27.1]` LSB → **`RMSE = 33.97 LSB`** → **`ENOB_MSB = 11 − log2(33.97) = 5.914 bits`** *(vs uncomp `OFF`: `RMSE = 108.44 LSB`, `4.239 bits`)*
- **Stage 2 (LSB Slice, `M_lsb`):**
  - Input vector `x` = `[-5, 17, 1, 29, -29, 8]`
  - Ideal digital product `z_ideal = x @ M_lsb` = `[-1049.0, 1468.0, -623.0, 1559.0, -1283.0, 1342.0]`
  - Calibrated digital target `y_target = z_ideal * alpha + beta` = `[-837.1, -629.4, -840.7, -532.0, -549.9, -366.0]`
  - **Actual Physical `ADC(49)` (`FRZ` compensated):** `[-829, -655, -845, -540, -580, -410]`
  - **Per-column error (`ADC49 − y_target`):** `[8.1, -25.6, -4.3, -8.0, -30.1, -44.0]` LSB → **`RMSE = 24.67 LSB`** → **`ENOB_LSB = 11 − log2(24.67) = 6.376 bits`** *(vs uncomp `OFF`: `RMSE = 96.96 LSB`, `4.401 bits`)*
- **2-Stage Bit-Slicing Recombination:** `Comb = min(9.5, min(4.0, 5.914) + 6.376) = 9.500 bits` *(vs uncomp `OFF`: `8.401 bits`)*


### 4.2 Hardware Verdict: Why `1k/1k` Summing Resistors Are the Optimal Balance
- **Under `1k/2.2k` (`r34/r35/r37/r38`, 31.25% authority):** Even in Card 1's optimal `[6.50..7.50 ms]` window, `1.0x` full-swing (`r38`) slammed both `M(3)` and `M(8)` into the `±90 LSB` clamp rails (`6.238 bit·ms`, lift `+0.464`). Halving `M(33)` to `0.5x` (`r37`) improved signal-relative ENOB to `6.767 bit·ms` by relieving `M(3)`, but `M(8)` still hit `±90 LSB`.
- **Under `1k/1k` (`r39` on Card 1 & `r33` on Card 2, 50.0% symmetric authority):** Both independent PCBs immediately drop from `±90 LSB` saturation down to **`≤21–35 LSB`** unclamped operating points and break **`9.0–9.38 bit·ms`** across consecutive restarts. **`1k/1k` symmetric summing is therefore confirmed as the right physical design balance** — giving the 2-layer analog compensation branch enough current authority to cancel full thermal & quadratic drift without sacrificing `ADC(49)` headroom.
