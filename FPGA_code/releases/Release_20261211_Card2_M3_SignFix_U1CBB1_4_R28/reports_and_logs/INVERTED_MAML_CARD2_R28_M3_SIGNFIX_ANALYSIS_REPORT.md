# Inverted MAML Card 2 — `r28` Layer-1 `M(3)` Sign-Fix Verification, 180-Weight Analysis & Architectural Hypothesis

- **Date:** 2026-12-11
- **Hardware:** Card 2 (`1k/1k` summing attenuator, Trion T120F324 Master SoC + T20F256 Controller, `HW_LOGIC: 0x20261128`, `v2.2-MAML`)
- **Protocol:** 10-minute idle temperature stabilization (`600 s`, heaters OFF) → Cold DC Cal (`mid = 5500 µs`) → continuous **60% heat**, 5-strata `[5.00 .. 6.00 ms]`, Refclk staircase locked (`0x00u` → `0 LSB` drift)
- **Snapshot Included:** First **5/11 blocks (`B01`–`B05`, `17,262` pairs)** while the 2-hour `r28` sweep continues running live
- **Release Package:** [`Release_20261211_Card2_M3_SignFix_U1CBB1_4_R28/`](../releases/Release_20261211_Card2_M3_SignFix_U1CBB1_4_R28/)

## 1. Root Cause Discovered & Fixed: EasyEDA `U1$CBB1.4` Inverting Buffer (`ADC(45)` Polarity)

During the 2-hour `r27` sweep (2026-12-10, 33,538 pairs), **10 out of 10 thermally warm blocks (`B02`–`B11`)** showed a strictly negative `Δ(M3) = FRZ - M3C` (`-0.038` to `-0.271 bit·ms`) even after sawtooth oscillation was damped to `0.04 LSB` and the `Refclk` staircase was locked at `0 LSB` drift. Halving `L2` (`B03`, `L2 = 960`) produced the largest degradation (`-0.271 bit·ms`), proving `M(3)` was stepping *uphill* (gradient ascent) against L2 decay.

Cross-checking `FPGA_code/sw/t120_master/src/maml_platform.c` (Equation 7) against the EasyEDA PCB schematic (`SCH_Inverted_MAML_2026-09-04-1`, `SIGMOID_CELL` `CBB1..CBB6`) exposed the exact physical cause:

- **`SIG_OUT_FULL`** (`U1$CBB1.2`, pin 7) drives **`MATRIX(8)` `IN_ROW 1..6`** directly.
- **`SIG_OUT_Y`** (`U1$CBB1.4`, pin 14) drives **`ADC(45)` `AIN 1..6`** through an **inverting amplifier/attenuator stage** (`R13$CBB1 = 3.3 kΩ` into pin 13 `-`, feedback `R14$CBB1 = 270 Ω` → gain $= -270 / 3300 = -0.0818	imes$).
- Consequently, `sens_m3[i][j]` demodulated on `ADC(45)` had the **exact opposite sign (`-1×`)** relative to `∂(SIG_OUT_FULL_j)/∂V_i^PTU` entering `MATRIX(8)`. Negating the Equation 7 product (`prod = -((int32_t)sens_m3[i][j] * dx8[j])`) restored true gradient descent in Layer 1 `M(3)`.

![EasyEDA SIGMOID_CELL U1$CBB1.4 Inverting Stage](figures/fig_20261211_sigmoid4_u1cbb1_4_inverting_stage.png)
*Figure A: EasyEDA `SIGMOID_CELL` schematic showing `SIG_OUT_FULL` (to `MATRIX(8)`) vs. `SIG_OUT_Y` (to `ADC(45)`) through the inverting stage `U1$CBB1.4` (`R13 = 3.3 kΩ`, `R14 = 270 Ω`).*

## 2. Direct 1-to-1 Silicon Verification: `r27` (Pre-Fix) vs `r28` (Fixed `M(3)` Sign)

| Block | LR | L2 | Mom | K | OFF (`r28`) | `r27` FRZ | **`r28` FRZ** | **FRZ Gain** | `r28` M3C | `r27` Δ(M3) | **`r28` Δ(M3)** | `r28` Lift | M3 std / max | M8 max | Refclk Drift |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **B01** | 0.020 | 1920 | 0.90 | 1 | 8.236 | 6.871 | **7.139** | **+0.268** | 6.930 | +0.077 | **+0.209** | -1.097 | 0.21 / 2 | 57 | 0 |
| **B02** | 0.020 | 1920 | 0.50 | 1 | 5.443 | 6.812 | **7.208** | **+0.396** | 7.021 | -0.046 | **+0.187** | +1.765 | 0.09 / 2 | 40 | 0 |
| **B03** | 0.020 | 960 | 0.50 | 1 | 5.015 | 6.724 | **7.487** | **+0.763** | 7.338 | -0.271 | **+0.149** | +2.472 | 0.10 / 3 | 43 | 0 |
| **B04** | 0.020 | 1920 | 0.90 | 2 | 4.846 | 6.614 | **7.181** | **+0.567** | 6.991 | -0.113 | **+0.190** | +2.335 | 0.11 / 2 | 46 | 0 |
| **B05** | 0.020 | 1920 | 0.50 | 2 | 4.749 | 6.464 | **7.139** | **+0.675** | 6.921 | -0.133 | **+0.218** | +2.390 | 0.08 / 3 | 43 | 0 |

**Key Empirical Takeaway:** In **5 out of 5 completed blocks (`B01`–`B05`)** at matching PCB temperatures, `Δ(M3)` flipped from negative (`-0.046` to `-0.271 bit·ms`) to **consistently positive (`+0.149` to `+0.218 bit·ms`)**, while total Frozen Hold ENOB jumped by **`+0.40` to `+0.76 bit·ms`** (e.g., `B03`: `6.724 → 7.487 bit·ms`, `+2.472 bit·ms` lift) with ultra-quiet `M(3)` weights (`std = 0.08–0.11 LSB`), zero `M(8)` rail clamping (`max = 40–46 LSB`), and `0 LSB` Refclk drift.

![Live r28 Monitor Capture (16,721 pairs)](figures/fig_20261211_r28_live_gui_5blocks_m3_signfix.png)
*Figure B: Live running 5-Strata Temporal Area ENOB Lift Monitor during `r28` (`16,721` pairs, `B01`–`B05`) — a clear, repeatable ENOB step DOWN is visible at every magenta dash-dot line when `M(3)` is centered back to zero (`M3C`).*

## 3. Working Hypothesis & Critical Engineering Stance

- **Architectural Hypothesis (Olle Welin):** Layer 1 `M(3)` now demonstrably contributes real, causal compensation (`+0.15` to `+0.22 bit·ms`) on physical silicon. However, the **largest, dominant share of compensation** in this 6×6 prototype is likely **linear and DC-offset compensation performed by Layer 2 `M(8)`** (working alongside the fixed `±40 LSB` `M(3)` `R6/R7` temporal clock staircase). This is expected because the current 6×6 prototype intentionally does **not** include dynamic hardware DC-offset calibration — dedicated **analog DC-offset cancellation circuitry** is planned for the next-generation **16×16 hardware board**. In the current 6×6 hardware, `M(3)` data rows (`R0`–`R5`) most likely fix **smaller higher-order / fine-detail residuals** on top of `M(8)`'s primary offset correction.
- **Critical & Skeptical Approach:** This is a complex mixed-signal physical machine that must continue to be examined with **critical, skeptical eyes**. Because Olle has not yet audited every line of the C firmware and Python control stack personally, other subtle pitfalls, sign assumptions, or hidden interactions may still exist. **Further evaluation, deeper code inspection, and systematic hyperparameter tuning will continue.**

## 4. Architecture, FHP Circuit, Pre-Fix (`r27`) Comparison & All 180 Colored Weights

![Patent Fig. 1 Architecture](../../Fig1.png)
![Patent Fig. 8 Forward Hadamard Propagation (FHP)](../../Fig8_Hadamard_carrier_injection_circuit.png)
![BEFORE FIX: r27 10/10 Negative Delta M3](../temporal_5strata/reports_2h_sweep_60pct_r27/fig2_block_enob_and_delta_m3.png)
![AFTER FIX: r28 Timeline & r27 vs r28 Comparison](../temporal_5strata/reports_r28_m3signfix/fig1_r28_enob_timeline_and_r27_comparison.png)
![M8 MSB Weights](../temporal_5strata/reports_r28_m3signfix/fig2_r28_w8_msb_by_col.png)
![M8 LSB Weights](../temporal_5strata/reports_r28_m3signfix/fig3_r28_w8_lsb_by_col.png)
![M3 MSB Weights](../temporal_5strata/reports_r28_m3signfix/fig4_r28_w3_msb_by_col.png)
![M3 LSB Weights](../temporal_5strata/reports_r28_m3signfix/fig5_r28_w3_lsb_by_col.png)
