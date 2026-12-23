# Release 2026-12-23 — Card 1: `2×6` Matrix, `±3 LSB` Step Guard & T120 On-Chip 120-Bin Fine Trend Curve

**Date:** 2026-12-23  
**Hardware:** Card 1 (`VT / TRIM_REF` patched, `1k/1k` jumpers IN, `Sigmoid(10)` IN / `jumper_mode = 3`, heaters OFF, `M(33)[0,0]` & `[1,0]` = `RU1C001UNTCL`, all remaining cells = `DOX3134A`)  
**Matrix Mode:** `2×6` (`row5_pedestal_en = 3`: Rows 0–1 active, Rows 2–3 held at `X_cross = -35` with `x_ref = 0`, Rows 4–5 held at `DAC_2 = -120` DC pedestal)

![T120 Fine Trend Curve (120 bins, 216,080 physical vectors)](figures/t01_t02_t120_fine_trend_216k_vecs.png)

---

## What Changed in This Release

1. **T120 On-Chip 120-Bin Fine-Grained Trend Accumulator (`firmware_src/maml_platform.c`):**
   - Added a 2.4 KB RAM accumulator (`g_trend_sig_sum[120]`, `g_trend_loss_sum[120]`, `g_trend_cnt[120]`) inside `maml_execute_strata_batch` that records **every individual physical training vector** (~5,600 vectors/min inside T120).
   - Added `0x1E subcmd 18` (`continue_trend = 0` resets RAM for Run 1; `continue_trend = 1` preserves and averages across subsequent runs) and `0x1E subcmd 19` (reads 20 bins/packet in <5 ms).
2. **`±3.0 LSB/batch` Step Guard (`firmware_src/maml_platform.c`):**
   - Raised `step_w` and `v_new` clamp in `maml_momentum_step_antiwindup` from `±1.0 / ±2.0 LSB` to `±3.0 LSB/batch` (`±384` Q1.14) to allow freer exploration when `L2 = 0` while still blocking `±60 LSB` transient glitches.
3. **Host Script & Live GUI (`pc_python/run_1stage_k1_true_enob.py`, `pc_python/live_gui_1stage_true_enob.py`):**
   - Added `--continue-trend 0/1` and `--trend-bins 120` to `run_1stage_k1_true_enob.py`.
   - Added the yellow **`T120 Fine Trend`** curve to the top-left `TRUE ENOB` panel of `live_gui_1stage_true_enob.py`.

---

## Key Observation (`T01` + `T02`, 216,080 Vectors)

- **`0–5 min` (`M(8)` ONLY):** Yellow T120 trend climbs gently from `~1.75 b → ~1.88 b`.
- **`5–20 min` (`M(3)` UNLOCKED + `M(8)`):** Climbs steadily up to **`~2.08 b`**.
- **At `t = 20.0 min` (`M(3)` reset to start weights):** Sharp cliff drop from **`~2.08 b → ~1.54 b`** (`-0.54 bits`), followed by gradual recovery toward `~1.94 b` under `M(8)` alone.

---

## Contents

- `firmware_src/maml_platform.c` — T120 SoC firmware source (flashed via `pc_python/flash_soc.py`)
- `pc_python/` — `run_1stage_k1_true_enob.py`, `live_gui_1stage_true_enob.py`, `flash_soc.py`, `watch_m3_changes.py`, `show_weights.py`, `card1_2x6_4quad_r4r5_pedestal_3p5ms.json`
- `figures/t01_t02_t120_fine_trend_216k_vecs.png` — Live GUI screenshot showing the 216,080-vector yellow T120 trend curve
