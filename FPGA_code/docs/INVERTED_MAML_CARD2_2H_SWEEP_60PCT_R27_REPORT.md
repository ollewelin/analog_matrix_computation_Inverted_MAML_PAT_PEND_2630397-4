# Inverted MAML Card 2 — 2-Hour 60% Heat Parameter Sweep & Oscillation Study (`r27`)

- **Date:** 2026-12-10
- **Hardware:** Card 2 (`1k/1k` attenuator, Trion T120F324 + T20F256, `HW_LOGIC: 0x20261128`, `v2.2-MAML`)
- **Window & Heat:** 5-Strata `[5.00 .. 6.00 ms]`, continuous **60% heater duty**, **11 blocks × 10.5 min** (`33,538` pairs, `1h 56m`)
- **Refclk Staircase (`M3` R6 & R7):** Strictly locked (`0x00u` train masks) — **0 LSB drift** verified across all 11 blocks
- **Raw Data:** `FPGA_code/logs/bit_slicing/card2_temporal_5strata_2h_sweep_60pct_r27.json`

## 1. Summary Table (All 11 Parameter Sets)

| Block | LR | L2 | Mom | K | M3 Scale | OFF | TRN (last 60s) | FRZ (M3+M8) | Lift (FRZ-OFF) | M3C (M8 Only) | Δ(M3) | M3 std / p2p (LSB) | M8 std / p2p (LSB) | M8 max | Refclk Drift |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **B01** | 0.020 | 1920 | 0.90 | 1 | 1.0x | 8.141 | 7.094 | **6.871** | **-1.270** | 6.794 | **+0.077** | 0.18 / 0.83 | 1.89 / 11.15 | 54 | 0 |
| **B02** | 0.020 | 1920 | 0.50 | 1 | 1.0x | 5.443 | 6.880 | **6.812** | **+1.369** | 6.858 | **-0.046** | 0.09 / 0.61 | 0.88 / 7.19 | 64 | 0 |
| **B03** | 0.020 | 960 | 0.50 | 1 | 1.0x | 5.006 | 6.932 | **6.724** | **+1.719** | 6.995 | **-0.271** | 0.08 / 0.43 | 0.94 / 5.57 | 49 | 0 |
| **B04** | 0.020 | 1920 | 0.90 | 2 | 1.0x | 4.805 | 6.595 | **6.614** | **+1.809** | 6.727 | **-0.113** | 0.06 / 0.22 | 0.91 / 4.57 | 51 | 0 |
| **B05** | 0.020 | 1920 | 0.50 | 2 | 1.0x | 4.715 | 6.460 | **6.464** | **+1.749** | 6.598 | **-0.133** | 0.05 / 0.18 | 0.46 / 2.56 | 49 | 0 |
| **B06** | 0.035 | 1920 | 0.50 | 2 | 1.0x | 4.658 | 6.532 | **6.426** | **+1.768** | 6.603 | **-0.177** | 0.04 / 0.15 | 0.65 / 3.38 | 53 | 0 |
| **B07** | 0.055 | 1920 | 0.50 | 2 | 0.5x | 4.623 | 6.901 | **6.902** | **+2.279** | 7.032 | **-0.131** | 0.08 / 0.33 | 1.14 / 5.93 | 59 | 0 |
| **B08** | 0.055 | 1920 | 0.90 | 2 | 0.25x | 4.613 | 7.153 | **7.180** | **+2.567** | 7.339 | **-0.159** | 0.33 / 1.24 | 3.84 / 22.21 | 90 | 0 |
| **B09** | 0.035 | 1920 | 0.50 | 4 | 1.0x | 4.607 | 6.478 | **6.485** | **+1.878** | 6.578 | **-0.093** | 0.04 / 0.12 | 0.48 / 2.17 | 53 | 0 |
| **B10** | 0.055 | 1920 | 0.90 | 4 | 0.5x | 4.608 | 7.208 | **7.290** | **+2.681** | 7.328 | **-0.038** | 0.31 / 1.17 | 2.89 / 17.28 | 90 | 0 |
| **B11** | 0.035 | 960 | 0.50 | 4 | 0.5x | 4.574 | 6.798 | **6.817** | **+2.243** | 6.875 | **-0.058** | 0.13 / 0.40 | 0.66 / 2.86 | 61 | 0 |

## 2. Key Conclusions

1. **Oscillation Damping Confirmed:** Switching from `Mom=0.90, K=1` to `Mom=0.50` and `K=2, 4` cut `M(3)` oscillation from `0.18 / 0.83 LSB` down to `0.04 / 0.12 LSB` (`B09`) and `M(8)` oscillation from `1.89 / 11.15 LSB` down to `0.46 / 2.56 LSB` (`B05`).
2. **Best Peak ENOB (`B10`):** `LR=0.055, L2=1920, Mom=0.90, K=4, M3=0.5x` achieved **`FRZ = 7.290 bit-ms` (`+2.681 bit-ms` lift over `OFF = 4.608`)**, outperforming `K=2` (`B08`) in both ENOB (`+0.110 bit-ms`) and stability (`-25%` lower `M8` oscillation).
3. **Best Quiet / Unclamped Operating Point (`B11`):** `LR=0.035, L2=960, Mom=0.50, K=4, M3=0.5x` achieved **`FRZ = 6.817 bit-ms` (`+2.243 bit-ms` lift)** with ultra-low oscillation (`M3 std = 0.13`, `M8 std = 0.66 LSB`) and `M8 max = 61 LSB` (never touching the `±90 LSB` rail).
4. **Critical Layer-1 `M(3)` Polarity Clue (`10/10` Warm Blocks Have `Δ(M3) < 0`):** Every single thermally equilibrated block (`B02..B11`) improved when `M(3)` was reset to Center (`M3C > FRZ`, `Δ(M3) = -0.038` to `-0.271 bit-ms`), even with `0.04 LSB` oscillation and `0 LSB` Refclk drift. Furthermore, allowing `M(3)` to move more (`B03`, `L2=960`) produced the largest degradation (`-0.271 bit-ms`). This strongly points to a **sign inversion in the Layer-1 `dx8 -> grad_m3` chain rule** (e.g., inverting polarity of Sigmoid 4 / `W8` path into `ADC_49`), causing `M(3)` to step *uphill* instead of downhill.

## 3. Figures

![2-Hour ENOB Timeline](../temporal_5strata/reports_2h_sweep_60pct_r27/fig1_2h_enob_timeline.png)
![Block ENOB and Delta M3](../temporal_5strata/reports_2h_sweep_60pct_r27/fig2_block_enob_and_delta_m3.png)
![Oscillation Comparison](../temporal_5strata/reports_2h_sweep_60pct_r27/fig3_oscillation_comparison.png)
![Weight Envelopes](../temporal_5strata/reports_2h_sweep_60pct_r27/fig4_weight_envelopes_2h.png)
