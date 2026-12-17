# Inverted MAML Physical Silicon Report (r38) & Master Cross-Board Synthesis: Card 1 (`1k/2.2k`) vs Card 2 (`1k/1k`, `r33`)

**Date:** 2026-12-17  
**Campaign `r38`:** Card 1 (`1kΩ / 2.2kΩ` attenuator) with **Restored Original `1.0x` Full-Swing `M(33)` Payload Matrices** at Card 1's **`6.5–7.5 ms`** window (`2,574` pairs, 5 blocks, 60% heat, `T120_SOC_ETH_FW v2.2-MAML Dec 11 2026 18:51:19`, `HW_LOGIC: 0x20261128`, Clamp `±90 LSB`, `C10 Champion` hyperparameters).  
**Raw Data:** `FPGA_code/logs/bit_slicing/card1_1k2p2k_r38_fullswing_6p5to7p5ms_5block.json`

---

## 1. Card 1 `r38` (`1k/2.2k`, Original `1.0x` Full-Swing `M(33)`, `6.5–7.5 ms`) Results

| Block | `OFF` (bit·ms) | `FRZ` (bit·ms) | `Lift` (`FRZ−OFF`) | `M3C` (bit·ms) | `Δ(M3)` | `M3 max` | `M8 max` | `ClkDr` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B01 | 8.081 | 6.737 | -1.344 | 6.788 | -0.051 | 50 | 90 | 0 |
| B02 | 6.071 | 6.371 | +0.299 | 5.980 | +0.391 | 90 | 90 | 0 |
| B03 | 5.749 | 6.224 | +0.475 | 5.491 | +0.733 | 90 | 90 | 0 |
| B04 | 5.662 | 6.171 | +0.509 | 5.454 | +0.717 | 90 | 90 | 0 |
| B05 | 5.614 | 6.185 | +0.571 | 5.446 | +0.739 | 90 | 90 | 0 |
| **B02–B05 Mean (Warm)** | **5.774** | **6.238** | **+0.463** | **5.593** | **+0.645** | **90** | **90** | **0** |

### Key Observations from `r38` (Original `1.0x` Full-Swing on Card 1 `1k/2.2k`)
1. **Strong, Repeatable Causal Layer-1 `M(3)` Contribution on Card 1:** Across all four warm steady-state blocks (`B02–B05`), centering `M(3)` (`M3C`) caused an immediate precision drop of **`-0.391 / -0.733 / -0.717 / -0.739 bit·ms`** (mean **`Δ(M3) = +0.645 bit·ms`**, peak **`+0.739 bit·ms`** in `B05`). This independently confirms on a **second physical PCB** that the `U1$CBB1.4` polarity sign-fix enables true 2-layer analog backpropagation via Forward Hadamard Propagation (FHP).
2. **Severe Rail Clamping Under `1k/2.2k` at Full Swing:** Unlike Card 2 (`1k/1k`, `r33`) where both `M(3)` and `M(8)` converged comfortably at `≤35 LSB`, on Card 1 (`1k/2.2k`) **`M(8)` slammed into `±90 LSB` in all 5 blocks** and **`M(3)` slammed into `±90 LSB` in all 4 warm blocks (`B02–B05`)**. Because `1k/2.2k` only grants `31.25%` current authority (vs `50.0%` on `1k/1k`), the compensation network runs out of analog headroom at `6.238 bit·ms` (`+0.464 bit·ms` lift), compared to **`9.023 bit·ms` (`+3.023 bit·ms` lift)** on Card 2 `r33`.

---

## 2. Master Synthesis: All 5 Physical Silicon Campaigns (Card 2 `r33` vs Card 1 `r34`, `r35`, `r37`, `r38`)

| Campaign | Board & Summing | `M(33)` Swing | Window | Warm `OFF` | `FRZ` Raw | **Signal-Rel ENOB** | **Warm Lift** | **Causal `Δ(M3)`** | `M3 / M8 max` | Verdict |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---|
| **`r33`** | **Card 2 (`1k/1k`, 50%)** | `1.0x` Full | `5.0–6.0 ms` | `6.000` | **`9.023`** | **`9.023`** | **`+3.023`** | **`+2.953`** | **`≤35 / ≤35`** | **9-Bit Champion (Unclamped)** |
| `r34` | Card 1 (`1k/2.2k`, 31%) | `1.0x` Full | `5.0–6.0 ms` | `5.27` | `3.71` | `3.71` | `-1.56` | — | `90 / 90` | Collapsed in Card 1 `5.0 ms` null |
| `r35` | Card 1 (`1k/2.2k`, 31%) | `0.5x` Half | `5.0–6.0 ms` | `8.22` | `5.32` | `4.32` | `-2.90` | — | `90 / 52` | Collapsed in Card 1 `5.0 ms` null |
| **`r37`** | **Card 1 (`1k/2.2k`, 31%)** | **`0.5x` Half** | **`6.5–7.5 ms`** | `7.211` | `7.767` | **`6.767`** | **`+0.556`** | `-0.022` *(+0.11 pk)* | `67 / 90` | **Best on `1k/2.2k` (+0.53 b over `r38`)** |
| **`r38`** | **Card 1 (`1k/2.2k`, 31%)** | **`1.0x` Full** | **`6.5–7.5 ms`** | `5.774` | `6.238` | `6.238` | **`+0.464`** | **`+0.645`** *(+0.74 pk)* | `90 / 90` | **Proves `Δ(M3)` on Card 1, rail-limited** |

### Overall Technical Conclusions
1. **Board-to-Board Analog Individuality Is Real and Measurable:** Card 1 and Card 2 are electrically identical PCB v1.3.2 designs running the exact same FPGA bitstream and C firmware, yet Card 1's optimal `M(8)` operating window sits **`+1.5 ms` later (`6.5–7.5 ms`)** than Card 2's (`5.0–6.0 ms`). Running Card 1 in Card 2's window (`r34`, `r35`) hit a local `M(8)` gain null (`+7..+29 LSB`) and caused collapse; shifting to `6.5–7.5 ms` (`r37`, `r38`) immediately restored clean positive `MSB alpha` on all 6 columns and positive closed-loop lift in all warm blocks.
2. **Olle's `0.5x` Half-Swing Hypothesis (`r37` vs `r38`) Is Confirmed:** On the under-powered `1k/2.2k` attenuator, halving `M(33)` (`r37`) **outperformed full-swing `r38` by `+0.529 bit·ms` even after subtracting the honest `-1.0 bit` signal-relative penalty (`6.767` vs `6.238 bit·ms`)**, because it kept `M(3)` unclamped (`≤67 LSB`) and relieved `ColTIA(49)` saturation.
3. **Why `1k/1k` (50% Authority) Is Essential for 9-Bit Performance:** Comparing `r38` (`Card 1, 1k/2.2k, 1.0x`) directly against `r33` (`Card 2, 1k/1k, 1.0x`) — both starting from nearly identical warm uncompensated baselines (`5.774` vs `6.000 bit·ms`) — shows a **`-2.785 bit·ms` performance gap (`6.238` vs `9.023 bit·ms`)** caused directly by `1k/2.2k` forcing both `M(3)` and `M(8)` into `±90 LSB` saturation.
4. **Next Hardware Step:** Card 1 has **all 6 columns verified healthy** (`M(3)`, `Sigmoid 4`, `M(8)`, `Sigmoid 10`, `M(33)`, and `2.2k` resistors). Replacing Card 1's `2.2kΩ` summing resistors with **`1kΩ` (`1k/1k` symmetric summing)** and re-testing with the restored original `1.0x` full-swing `M(33)` matrices in Card 1's `6.5–7.5 ms` window is directly predicted to unlock Card 1's unclamped `~8.5–9.0 bit·ms` regime.

---

## 3. Figures

![Card 1 r38 Full-Swing Timeline](../temporal_5strata/reports_card1_r38_fullswing_master/fig1_r38_timeline_enob.png)

![Master 5-Campaign Comparison](../temporal_5strata/reports_card1_r38_fullswing_master/fig2_master_5run_comparison.png)

![Card 1 r38 Matrix 3 MSB Weights](../temporal_5strata/reports_card1_r38_fullswing_master/fig3_r38_m3_msb_weights.png)

![Card 1 r38 Matrix 8 MSB Weights](../temporal_5strata/reports_card1_r38_fullswing_master/fig4_r38_m8_msb_weights.png)
