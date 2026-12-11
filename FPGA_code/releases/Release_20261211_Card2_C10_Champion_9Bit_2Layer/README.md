# Release_20261211_Card2_C10_Champion_9Bit_2Layer

- **Date:** 2026-12-11 (Evening Release)
- **Hardware:** Card 2 (`1k/1k` summing attenuator, Trion T120F324 Master SoC + T20F256 Controller, `HW_LOGIC: 0x20261128`, `T120_SOC_ETH_FW v2.2-MAML`)
- **Milestone:** **`8.975 bit·ms` Frozen ENOB (`+3.560 bit·ms` lift, `Δ(M3) = +3.307 bit·ms`)** achieved by compensating **both** the `-1×` polarity inversion AND the **`12.2×` amplitude attenuation** of the EasyEDA `SIGMOID_CELL` buffer `U1$CBB1.4` (`R13 = 3.3 kΩ`, `R14 = 270 Ω`, gain `-0.0818×`), unlocking full balanced 2-layer analog neural network compensation (`M(3)` `±30 LSB` vs `M(8)` `±31 LSB`, zero rail clamping, `0 LSB` Refclk drift).

## Selected `C10` (RECORD) Champion Hyperparameters

| Parameter | Value | Physical Role |
| :--- | :---: | :--- |
| `LR` (Base `M(8)`) | `0.035` | Fast convergence without rail overshoot |
| `L2` (Base `M(8)`) | `640` | Balanced decay far below `±90 LSB` rail |
| `Momentum` | `0.50` | Suppresses sawtooth oscillation (`4–6×` quieter) |
| `K` (Mini-Batch) | `4` (`K=1` eval) | Reduces gradient noise during `TRN`; identical `K=1` evaluation in `OFF`/`FRZ`/`M3C` |
| `M(3) LR Boost` | `4×` (`m3_grad_shift = 4`) | Compensates `12.2×` hardware attenuation of `U1$CBB1.4` |
| `M(3) L2 Scale` | `0.125×` (`m3_l2_scale_q8 = 32`) | Restores 1:1 headroom balance between `M(3)` and `M(8)` |
| `Clamp / Refclk` | `±90 LSB` / Locked (`0x00u`) | Zero rail saturation and `0 LSB` Refclk staircase drift |

## Contents

- `firmware_src/maml_platform.c` — T120 C firmware with Eq. 7 sign-fix (`-(sens_m3 * dx8)`), locked `Refclk` masks (`0x00u`), and dynamic `0x1E` `subcmd 9` (`m3_grad_shift`, `reg_m3_scale_q8`)
- `pc_python/` — `run_r32_c10_champion.py`, `generate_r32_c10_report.py`, `generate_allday_master_report.py`, `temporal_5strata_live_gui.py`, `w3_staircase_pattern.json`
- `figures/` — Live `r32` ~9-bit GUI capture, EasyEDA `U1$CBB1.4` schematic, and all 4 `r27`–`r31` Master Report figures
- `reports_and_logs/` — All-Day Master Synthesis Report (`INVERTED_MAML_CARD2_ALLDAY_R27_TO_R31_MASTER_REPORT.pdf` & `.md`)

## Quick Reproduce (`r32` 5-Block C10 Champion Run)

```bash
# 1. Flash T120 firmware
python FPGA_code/scripts/flash_soc.py

# 2. Start Live GUI
DISPLAY=:1 python FPGA_code/temporal_5strata/temporal_5strata_live_gui.py &

# 3. Run C10 Champion 5-block verification (3-min cooldown + 2.5m TRN / 1m FRZ / 1m M3C)
python FPGA_code/temporal_5strata/run_r32_c10_champion.py
```
