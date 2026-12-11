# Inverted MAML Card 2 — All-Day Master Synthesis Report (`r27` – `r31`)

- **Date:** 2026-12-10 to 2026-12-11
- **Scope:** 5 complete campaigns (`r27`, `r28`, `r29`, `r30`, `r31`), **53 hardware blocks**, **150,546 sample pairs** (~10.5 hours continuous physical silicon on Card 2 `1k/1k`, 10-minute heaters-OFF cooldown before every campaign, `Refclk` staircase locked at `0 LSB` drift in all 53/53 blocks).
- **Strict Thermal Discipline:** Warm-up blocks (`Block 1–2` while PCB climbs from idle to steady-state temperature) are excluded from steady-state hyperparameter rankings.

## 1. Champion Configurations Across All 5 Campaigns

| Campaign | Block | Heat | Window | LR / L2 / Mom / K | M3 LR / L2 | OFF | **FRZ** | **Lift** | **Δ(M3)** | M3 std/max | M8 std/max |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| r27 (Pre-Fix) | B10 (Best) | 60% | [5..6 ms] | 0.055 / 1920 / 0.90 / K=4 | 0.5x / 0.5x | 4.608 | 7.290 | +2.681 | -0.038 | 0.31/11 | 2.89/90 |
| r28 (Sign-Fix) | B11 (Best) | 60% | [5..6 ms] | 0.035 /  960 / 0.50 / K=4 | 0.5x / 0.5x | 4.427 | 7.820 | +3.393 | +0.236 | 0.16/5 | 0.71/70 |
| r29 (M3 Boost) | C10 (RECORD) | 60% | [5..6 ms] | 0.035 /  640 / 0.50 / K=4 | 4x / 0.125x | 5.414 | 8.975 | +3.560 | +3.307 | 0.22/30 | 0.67/31 |
| r29 (M3 Boost) | C07 | 60% | [5..6 ms] | 0.035 /  960 / 0.50 / K=2 | 4x / 0.25x | 5.453 | 8.575 | +3.122 | +2.801 | 0.15/27 | 0.81/29 |
| r30 (80% Heat) | H09 (LIFT REC) | 80% | [5..6 ms] | 0.055 /  960 / 0.75 / K=8 | 2x / 0.25x | 4.609 | 8.334 | +3.725 | +2.408 | 0.36/29 | 0.98/57 |
| r30 (80% Heat) | H07 (Quiet) | 80% | [5..6 ms] | 0.035 /  960 / 0.50 / K=4 | 4x / 0.25x | 4.660 | 8.319 | +3.659 | +2.948 | 0.26/26 | 0.63/45 |
| r31 (Wide 2ms) | W04 (M3 1x) | 60% | [4.5..6.5] | 0.035 /  960 / 0.50 / K=4 | 1x / 1.0x | 5.326 | 5.728 | +0.403 | +0.100 | 0.27/9 | 0.77/67 |
| r31 (Wide 2ms) | W06 (M3 4x!) | 60% | [4.5..6.5] | 0.035 /  960 / 0.50 / K=4 | 4x / 0.25x | 5.286 | 7.747 | +2.461 | +2.547 | 0.18/30 | 0.61/39 |

## 2. Five Major Empirical Breakthroughs

1. **`42 / 42` Blocks Strictly Positive `Δ(M3)` After `U1$CBB1.4` Sign-Fix:** Negating Equation 7 to compensate for the EasyEDA `U1$CBB1.4` inverting stage (`R13 = 3.3 kΩ`, `R14 = 270 Ω` → `-0.0818×`) turned `Δ(M3)` from `10/10` warm blocks negative (`r27`) into **`42/42` blocks strictly positive** across `r28`, `r29`, `r30`, and `r31`.
2. **Compensating `U1$CBB1.4`'s `12.2×` Attenuation Unlocked `8.975 bit·ms` (Almost 9.0 Bits!) in `r29:C10`:** Setting `M3 LR = 4×` (`m3_sh = 4`) and `M3 L2 = 0.125×` (`m3_l2_q8 = 32`) with `LR = 0.035, L2 = 640, Mom = 0.50, K = 4` lifted steady-state 60% heat precision from `OFF = 5.414` to **`FRZ = 8.975 bit·ms` (`+3.560 bit·ms` lift, `Δ(M3) = +3.307 bit·ms`!)**, with both layers balanced at `±30 / ±31 LSB` (1/3 of rail!) and ultra-low oscillation (`M3 std = 0.22`, `M8 std = 0.67 LSB`).
3. **80% High Heat Stress & Exact `K = 1, 2, 4, 8` Scaling Law (`r30`):** Controlled `K = 1, 2, 4, 8` sweeps (`H02`–`H05`) hit **`8.016 / 7.997 / 8.005 / 7.984 bit·ms`** (`±0.015 bit·ms` repeatability across 4 consecutive center restarts!) while `M(8)` oscillation fell monotonically (`0.82 → 0.62 → 0.53 → 0.49 LSB`). Peak 80% heat lift reached **`+3.725 bit·ms`** (`H09`, `FRZ = 8.334 bit·ms`, `M8 max = 57 LSB`).
4. **Smoking-Gun 2-Layer Nonlinear Proof on Wide `2.0 ms` Window `[4.50..6.50 ms]` (`r31`):** On the strongly nonlinear `2.0 ms` leaky-capacitor discharge window, starving `M(3)` at `1×/1×` (`W04`) limited `M(8)` alone to `+0.403 bit·ms` (`FRZ = 5.728`). Unleashing `M(3)` at `4×/0.25×` (`W06`) jumped ENOB to **`FRZ = 7.747 bit·ms` (`+2.461 bit·ms` lift, `Δ(M3) = +2.547 bit·ms`!)** — proving Layer 1 `M(3)` is not merely minor fine-tuning, but essential for nonlinear analog compensation.
5. **Recommended Default Operating Point Going Forward:** `LR = 0.035`, `L2 = 640–960`, `Mom = 0.50`, `K = 4`, `M3 LR = 4×` (`m3_sh = 4`), `M3 L2 = 0.125×–0.25×` (`m3_l2_q8 = 32–64`), `Refclk` locked (`0x00u`).

## 3. Visualizations

![r27 vs r28 Full 11-Block Proof](../temporal_5strata/reports_allday_r27_r31/fig1_r27_vs_r28_full_11blocks.png)
![r29 M3 Boost to 8.975 bit-ms](../temporal_5strata/reports_allday_r27_r31/fig2_r29_m3_boost_breakthrough_9bit.png)
![r30 80% High Heat & K Scaling](../temporal_5strata/reports_allday_r27_r31/fig3_r30_80pct_heat_and_k_scaling.png)
![r31 Wide 2.0 ms Window 2-Layer Proof](../temporal_5strata/reports_allday_r27_r31/fig4_r31_wide_window_2layer_proof.png)
