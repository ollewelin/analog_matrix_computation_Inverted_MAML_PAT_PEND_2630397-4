# Release_20261211_Card2_M3_SignFix_U1CBB1_4_R28

- **Date:** 2026-12-11
- **Hardware:** Card 2 (`1k/1k` summing attenuator, Trion T120F324 Master SoC + T20F256 Controller, `HW_LOGIC: 0x20261128`, `T120_SOC_ETH_FW v2.2-MAML`)
- **Milestone:** Discovery and hardware-verified fix of the Layer-1 `M(3)` gradient polarity inversion caused by the EasyEDA `SIGMOID_CELL` inverting buffer `U1$CBB1.4` (`R13 = 3.3 kΩ`, `R14 = 270 Ω`, gain `-0.0818×` between `SIG_OUT_FULL` and `ADC(45)`).

## Contents

- `firmware_src/maml_platform.c` — Verified T120 C firmware source with:
  - Fixed `Refclk` staircase lock (`g_m3_r6_train_mask = g_m3_r7_train_mask = g_m8_r6_train_mask = 0x00u`)
  - Dynamic `0x1E` `subcmd 9` for independent `M(3)` LR right-shift & L2 scaling
  - Negated Equation 7 product (`prod = -((int32_t)sens_m3[i][j] * dx8[j])`) compensating `U1$CBB1.4` inversion
- `pc_python/` — 2-hour parameter sweep runner (`run_temporal_5strata_2h_sweep.py`), Live GUI (`temporal_5strata_live_gui.py`), report generator (`generate_r28_m3signfix_report.py`), `w3_staircase_pattern.json`, and `card2_temporal_5strata_dc_cal_r28.json`
- `figures/` — EasyEDA `U1$CBB1.4` schematic, live running `r28` GUI capture (`16,721` pairs, `B01`–`B05`), `r27` vs `r28` comparison, and all 180 colored weight trajectories (`M(8)` & `M(3)` MSB/LSB)
- `reports_and_logs/` — Full 7-page English publication report (`INVERTED_MAML_CARD2_R28_M3_SIGNFIX_ANALYSIS_REPORT.pdf` & `.md`)

## Working Hypothesis & Critical Engineering Stance

- **Hypothesis:** Layer 1 `M(3)` now contributes consistent, positive causal lift (`Δ(M3) = +0.149` to `+0.218 bit·ms` across `B01`–`B05`, raising Frozen Hold ENOB by `+0.40` to `+0.76 bit·ms` over `r27`). However, the dominant share of compensation in this 6×6 prototype is likely linear / DC-offset compensation performed by `M(8)` (since dynamic hardware DC-offset calibration is intentionally omitted on this prototype and dedicated analog DC-offset circuitry is planned for the next-generation **16×16 board**), with `M(3)` refining smaller residual details.
- **Skeptical Stance:** Because this is a complex mixed-signal machine and Olle has not yet audited every line of the codebase personally, other subtle pitfalls or assumptions may still exist. Systematic hyperparameter tuning, deeper code review, and continued hardware testing will proceed.

## Reproducing the Run

```bash
# 1. Flash T120 firmware
python FPGA_code/scripts/flash_soc.py

# 2. Launch Live GUI
DISPLAY=:1 python FPGA_code/temporal_5strata/temporal_5strata_live_gui.py &

# 3. Run 10-min idle stabilization + 2-hour 60% heat 11-block parameter sweep
python FPGA_code/temporal_5strata/run_temporal_5strata_2h_sweep.py \
  --duty-pct 60 --cooldown-sec 600 \
  --off-duration-sec 30 --trn-duration-sec 300 \
  --frz-duration-sec 150 --m3c-duration-sec 150 \
  --out-json FPGA_code/logs/bit_slicing/card2_temporal_5strata_2h_sweep_60pct_r28_m3signfix.json
```
