# Release 2026-12-20: Card 1 VT-Patched 5x6 4-Quadrant Pedestal & Clamp-Guarded Mode A

## Hardware State (Card 1)
- **VT / `TRIM_REF` Patch:** `U2$CBB20.4` pin 14 (`DAC_W_ROW8` / `TRIM_REF`) patched to `C84` (`VT`), `R148` (`0 Ω`) removed, `R135$CBB20` (`4.7 kΩ`) and `R136$CBB20` (`51 kΩ`) removed for full `0.0–3.2 V` swing.
- **Jumpers:** `1k/1k` summing jumpers **IN** (`M(33) + M(8)` connected).
- **Heaters:** OFF (ambient).

## Firmware (`firmware_src/maml_platform.c`)
- `0x1E subcmd 12/13`: On-chip 10-sample `best_weights` checkpoint + `anchor_l2` regularization.
- `0x1E subcmd 14`: Per-column `R6/R7` training masks (`M3 R6`, `M3 R7`, `M8 R6`).
- `0x1E subcmd 15`: Persistent `TRIM_REF` DAC code (`w34[7]`, `0..255`).
- `0x1E subcmd 16`: Persistent `DAC_2` center offset (`int8`), `x_span` override (`uint8`), and **`5×6` Row-5 DC pedestal mode** (`row5_pedestal_en`, `row5_pedestal_dac2`).

## Pre-Calibration & Operating Point (`pc_python/card1_5x6_4quad_pedestal_3p5ms.json`)
- **Single start-up calibration only** (strict `single-startup-calibration-guard`, zero sample-by-sample recalibration).
- `TRIM_REF = 136`, `DAC_2 = -35 ± 40` (`[-75 .. +5]`), `t = 3.5 ms`.
- **Row 5 DC Pedestal:** `DAC_2[5] = -120`, `W_phys[5] = [-45, -25, -40, -35, -40, -35]` (`x_ref[5] = 0`) to lift single-supply `M(33)` ColTIA off the `-990 LSB` bottom rail.
- **30-cell 4-quadrant baseline (COMP OFF):** `ÄKTA ENOB ≈ +1.50 .. +1.60 bits` (`corr ≈ 0.92–0.94`).

## Active Training Parameters (`R14`, `pc_python/run_1stage_k1_true_enob.py`)
- `K = 16`, `LR = 0.020`, `Mom = 0.50`
- `L2 = 64`, `anchor_l2 = 1` (anti-forgetting anchor toward `g_best`)
- `m3_shift = 4` (`4x` LR boost), `m3_l2_scale = 32` (`0.125x`)
- `w_clamp = ±65 LSB`, `max_clamped_frac = 0.25` (2-checkpoint clamp guard)
- `m3_r6_mask = 0x15`, `m8_r6_mask = 0x3F`, `m3_diag_init = 20`, `rand_init = ±5 LSB`
