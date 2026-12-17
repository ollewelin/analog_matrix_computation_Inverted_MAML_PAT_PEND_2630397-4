# Inverted MAML Physical Silicon Report (r37): Card 1 (`1k/2.2k`, `0.5x` Half-Swing, `6.5–7.5 ms`) vs Card 2 (`1k/1k`, `1.0x`, `5.0–6.0 ms`, `r33`)

**Date:** 2026-12-17  
**Hardware Under Test:** Card 1 (PCB v1.3.2, **`1kΩ / 2.2kΩ` passive summing attenuator** = 31.25% compensation current authority) vs Reference Card 2 (PCB v1.3.2, **`1kΩ / 1kΩ` symmetric summing** = 50.0% compensation current authority)  
**Firmware:** `T120_SOC_ETH_FW v2.2-MAML (SW Build Dec 11 2026 18:51:19)`, `HW_LOGIC: 0x20261128`, Unified Clamp `±90 LSB`, `C10 Champion` Hyperparameters (`LR=0.035, L2=640, Mom=0.50, K=4, M3 LR=4x, M3 L2=0.125x`)  
**Raw Data:** `FPGA_code/logs/bit_slicing/card1_1k2p2k_r37_halfswing_6p5to7p5ms_5block.json` (`2,891` pairs, 5 blocks, 60% heat) vs `FPGA_code/logs/bit_slicing/card2_r33_60pct_c10_m3clamp90_5block.json` (`6,541` pairs, 5 blocks, 60% heat)

---

## 1. Executive Summary & Core Findings

1. **Strong Board-to-Board Analog Individuality (Why Window Shifting Was Mandatory):**
   - Running Card 1 at Card 2's nominal **`5.0–6.0 ms`** window caused catastrophic failure in both full-swing (`r34`: collapsed to `3.71 bit·ms`, `W3/W8` slammed to `±90 LSB`) and half-swing (`r35`: collapsed to `5.29 bit·ms`, `W3` slammed to `±90 LSB` at `02:17`, with `Col 2` showing negative Cold DC Cal slope `alpha[2] = -0.0023`).
   - A full `1.0 → 9.0 ms` physical hardware sweep on Card 1 exposed the exact root cause: **Card 1 exhibits a deep local `M(8)` transconductance null right at `4.5–5.5 ms`** (`ΔADC49 = +7..+29 LSB` at `5.0 ms`), whereas at **`6.5–7.5 ms`** all 6 columns recover clean positive `MSB alpha` (`[0.0079, 0.0126, 0.0034, 0.0243, 0.0125, 0.0406]`) and strong `M(8)` authority (`+510..+615 LSB` on Cols 0, 1, 2, 4, 5; `+376..+407 LSB` on Col 3 once lifted off the `-1911 LSB` DC rail).
   - This proves that discrete analog PCB individuals have distinct RC discharge & MOSFET threshold operating points — **each board requires its own temporal window characterization** before closed-loop benchmarking.

2. **Effect of Shifting to `6.5–7.5 ms` + `0.5x` Half-Swing `M(33)` on Card 1 (`r37`):**
   - Moving Card 1 to `6.5–7.5 ms` with `0.5x` half-swing `M(33)` immediately eliminated the `5.0 ms` collapse and delivered **consistent positive closed-loop thermal lift across all 4 warm steady-state blocks (`B02–B05`)**:
     - Warm uncompensated `OFF` (`B02–B05` mean): **`7.211 bit·ms`** (drifted down from `8.952 bit·ms` cold in `B01`)
     - Frozen 2-layer `FRZ` (`B02–B05` mean): **`7.767 bit·ms`** raw (**`6.767 bit·ms` signal-relative** after subtracting `-1.0 bit` for `0.5x` payload scaling)
     - Closed-loop thermal lift (`FRZ − OFF`, `B02–B05`): **`+0.556 bit·ms`** (`+0.501 / +0.507 / +0.603 / +0.614 bit·ms`)
     - Refclk staircase drift: **`0 LSB`** across all 5 blocks.

3. **Critical Hardware Difference — `1k/2.2k` (Card 1) vs `1k/1k` (Card 2):**
   - Even after halving `M(33)` to `0.5x` and shifting to Card 1's optimal `6.5–7.5 ms` window, **Card 1 (`1k/2.2k`) trails Card 2 (`1k/1k`, `r33`) by `-1.26 bit·ms` raw (`-2.26 bit·ms` signal-relative)** in warm steady state (`7.767` / `6.767` vs `9.023 bit·ms`).
   - Why? Under **`1k/2.2k`**, the compensation branch only commands **`1 / (1 + 2.2) = 31.25%`** of the summing current (vs **`50.0%`** on Card 2's `1k/1k`). Consequently, **`M(8)` still climbs all the way to the `±90 LSB` clamp rail in `B04–B05`** (`M8 max: 50 → 80 → 86 → 90 → 90 LSB`) just fighting Card 1's larger negative DC offset drift (`beta = -750..-1316 LSB`), leaving minimal headroom for Layer-1 `M(3)` non-linear refinement (`Δ(M3) = -0.022 bit·ms` mean across `B02–B05`, peak `+0.109 bit·ms` in `B04`, compared to **`+2.953 bit·ms`** on Card 2 `r33` where both `M(3)` and `M(8)` stayed comfortably unclamped at `≤35 LSB`!).

---

## 2. Block-by-Block Comparison: Card 1 `r37` (`1k/2.2k`, `0.5x`) vs Card 2 `r33` (`1k/1k`, `1.0x`)

### Card 1 (`1k/2.2k`, `0.5x` Half-Swing `M(33)`, `6.5–7.5 ms`, `r37`)
| Block | `OFF` (bit·ms) | `FRZ` Raw (bit·ms) | `SigRel` (`FRZ−1`) | `Lift` (`FRZ−OFF`) | `M3C` (bit·ms) | `Δ(M3)` | `M3 max` | `M8 max` | `ClkDr` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B01 | 8.952 | 8.500 | 7.500 | -0.452 | 8.401 | +0.099 | 30 | 50 | 0 |
| B02 | 7.547 | 8.048 | 7.048 | +0.501 | 8.220 | -0.173 | 44 | 80 | 0 |
| B03 | 7.246 | 7.753 | 6.753 | +0.507 | 7.785 | -0.032 | 61 | 86 | 0 |
| B04 | 7.057 | 7.660 | 6.660 | +0.603 | 7.550 | +0.109 | 67 | 90 | 0 |
| B05 | 6.993 | 7.608 | 6.608 | +0.614 | 7.601 | +0.007 | 67 | 90 | 0 |

### Reference: Card 2 (`1k/1k`, `1.0x` Full-Swing `M(33)`, `5.0–6.0 ms`, `r33`)
| Block | `OFF` (bit·ms) | `FRZ` Raw (bit·ms) | `SigRel` (`FRZ`) | `Lift` (`FRZ−OFF`) | `M3C` (bit·ms) | `Δ(M3)` | `M3 max` | `M8 max` | `ClkDr` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B01 | 7.932 | 9.025 | 9.025 | +1.093 | 6.915 | +2.110 | 32 | 32 | 0 |
| B02 | 6.700 | 9.033 | 9.033 | +2.333 | 6.480 | +2.553 | 34 | 31 | 0 |
| B03 | 6.290 | 9.032 | 9.032 | +2.742 | 6.276 | +2.756 | 35 | 31 | 0 |
| B04 | 6.088 | 9.034 | 9.034 | +2.946 | 6.151 | +2.883 | 35 | 33 | 0 |
| B05 | 5.963 | 8.993 | 8.993 | +3.030 | 6.040 | +2.953 | 34 | 35 | 0 |

---

## 3. Figures

![Card 1 r37 5-Block Timeline](../temporal_5strata/reports_card1_r37_vs_card2_r33/fig1_r37_timeline_enob.png)

![Card 1 Temporal Sweep & Card 2 Comparison](../temporal_5strata/reports_card1_r37_vs_card2_r33/fig2_card1_temporal_sweep_and_comparison.png)

![Card 1 r37 Matrix 3 MSB Weights](../temporal_5strata/reports_card1_r37_vs_card2_r33/fig3_r37_m3_msb_weights.png)

![Card 1 r37 Matrix 8 MSB Weights](../temporal_5strata/reports_card1_r37_vs_card2_r33/fig4_r37_m8_msb_weights.png)
