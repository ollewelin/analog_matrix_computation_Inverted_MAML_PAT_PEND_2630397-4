# Release 2026-12-21 — Card 1: `4×6` Dual-Row Pedestal, `M(3)` Eq. 7 Sign Fix & Underflow Fix (`R35`)

![R35 Live Monitor at t=32 min (Eq. 7 sign fix, R6 locked, LR=0.035, Mom=0.5, L2=0)](figures/r35_live_gui_32m_eq7fix_r6lock.png)

## What We Fixed & Why

During pure-FHP `4×6` testing (`R33`/`R34`), `M(3)` appeared completely frozen (`0/48` cells moved) even when passing `--m3-shift 2`. Investigation of `maml_platform.c` and direct finite-difference testing on Card 1 revealed **three** bugs:

1. **Silent lower clamp on `g_m3_grad_shift` (`subcmd 9`, `maml_platform.c`):**
   - `if (sh < 4u) sh = 4u;` silently forced `--m3-shift 2` back to `4`.
   - **Fix:** Removed lower clamp so `g_m3_grad_shift` accepts `0..10`.
2. **Integer underflow in `dx8` (`Eq. 4`, `maml_platform.c`):**
   - Because `4×6` pedestal mode lowered `|err49|` (`~16 LSB`) and `M(8)` starts small (`±5 LSB`), `dx8 = rshift_rne(sum, 6)` truncated `M(3)` gradients to `0` (especially at `Mom = 0.0`).
   - **Fix:** Changed `rshift_rne(sum, 6)` → `rshift_rne(sum, 2)` (16× finer resolution).
3. **Sign inversion in `Eq. 7` (`grad_m3_out`, `maml_platform.c`):**
   - Once `M(3)` woke up in `R34` (`m3_shift = 4`), constant rows (`R4`, `R5`, `R6`) immediately ran away (`RMSE 18.2 → 79.4 LSB`) until sigmoid saturation froze `M(3)`.
   - A finite-difference sign check on Card 1 proved **5/5** cells were performing **gradient ascent**, while `Eq. 6` (`sigma2_slope`) stayed strictly positive on all 6 columns (`[325, 345, 109, 303, 352, 291]` in Q1.14).
   - **Fix:** Removed the leading minus sign in `Eq. 7`:
     `int32_t prod = (int32_t)sens_m3[i][j] * dx8[j];`

---

## Silicon Verification: Finite-Difference Sign Check (Before vs. After)

Measured on Card 1 (`4×6` R4+R5 pedestal, `jumper_mode = 3`, `TRIM_REF = 136`, `DAC_2 = -35 ± 40`, `t = 3.5 ms`, single start-up 64-vector calibration, `M(8)` frozen during FHP-only `M(3)` steps, `LR = 0.05`, `Mom = 0.0`, `L2 = 0`, `m3_shift = 0`):

| Cell | True Slope `dL_col` (`w+5` − `w-5`) | FHP `dw` **Before** Fix | FHP `dw` **After** Fix | Batch Trajectory (After Fix) | Result |
| :--- | ---: | ---: | ---: | :--- | :--- |
| `M3[5,4]` | `-8 942.7` (lower at `+`) | `-55` (ASCENT) | **`+44`** | `+5 → +16 → +22 → +42 → +47 → +49` | **DESCENT (OK)** |
| `M3[4,4]` | `-11 447.6` (lower at `+`) | `-54` (ASCENT) | **`+42`** | `+19 → +30 → +36 → +54 → +59 → +61` | **DESCENT (OK)** |
| `M3[6,4]` | `+14 972.6` (lower at `-`) | `+41` (ASCENT) | **`-25`** | `+24 → +15 → +11 → +2 → +0 → -1` | **DESCENT (OK)** |
| `M3[5,0]` | `-1 452.0` (lower at `+`) | `-52` (ASCENT) | **`+37`** | `-5 → +2 → +9 → +17 → +22 → +32` | **DESCENT (OK)** |
| `M3[4,0]` | `-6 080.3` (lower at `+`) | `-53` (ASCENT) | **`+66`** | `-5 → +5 → +16 → +32 → +42 → +61` | **DESCENT (OK)** |

- **Global RMSE (6 FHP batches, `M(3)` only):** `79.67 → 49.15 LSB` (**`-30.52 LSB`**).

---

## Live Run Snapshot: `R35` (t = 32.0 min, 16 checkpoints, 608 steps)

With `Eq. 7` fixed, **`R6` locked** (`--m3-r6-mask 0x00`), **`LR = 0.035`**, **`Mom = 0.5`**, **`L2 = 0`**, **`anchor_l2 = 0`**, **`m3_shift = 4`**, **`fhp_avg = 20`**:

- **Stable training — NO runaway, NO clamping:**
  - `M(3)`: **`13 / 48`** cells moved smoothly, `max = 32 LSB`, **`0` clamped** (e.g. `M3[4,2]: +1 → +11`, `M3[5,4]: -2 → +7`, `M3[4,4]: +24 → +32`, `M3[4,1]: +3 → +9`, `M3[5,1]: -1 → +5`, `M3[1,1]: +22 → +27`).
  - `M(8)`: **`32 / 42`** cells moved smoothly, `max = 17 LSB`, **`0` clamped**.
- **Latest checkpoint (CP 16, `t = 32.0 min`):**
  - `COMP ON`: **`+1.859 b`** (peak **`+2.119 b`** at `t = 20 min`, `RMSE = 18.9 LSB`, `corr ≈ 0.96`)
  - `COMP OFF`: `+1.463 b` (**`+2.38 dB` lift**)
  - Single-startup calibration only (`alpha = [0.0551, 0.0544, 0.0517, 0.1181, 0.1011, 0.0964]`, `beta = [-306, -341, -327, -366, -331, -358]`, heaters OFF).

> **Note:** `Eq. 6` (`sigma2_slope`) remained strictly positive (`[325, 345, 109, 303, 352, 291]` Q1.14) but below the `2048` baseline; inspecting `sens_m8[best_k][j]` polarity/scaling is a natural follow-up for optimizing `M(3)` step magnitude.

---

## Hardware & Software Configuration

- **Board:** Card 1 (`VT / TRIM_REF` patched, `1k/1k` jumpers IN, `Sigmoid(10)` IN, `jumper_mode = 3`, heaters OFF)
- **Matrix mode:** `4×6` Dual-Row DC Pedestal (`row5_pedestal_en = 2`, Rows 4 & 5 held at `DAC_2 = -120`)
- **Timing:** `t = 3.5 ms` (`3500 µs`), `TRIM_REF = 136`, `DAC_2 = -35 ± 40`
- **Firmware commit:** `d1d37d7` (flashed via `pc_python/flash_soc.py`)

## Reproduce Command

```bash
/home/olle/anaconda3/bin/python -u FPGA_code/scripts/run_1stage_k1_true_enob.py \
  --cal-json FPGA_code/config/card1_4x6_4quad_r4r5_pedestal_3p5ms.json \
  --jumper-mode 3 --delay-us 3500 --trim-ref 136 --trim-dac38 0 --dac2-zero -35 --x-span 40 \
  --k-batch 16 --fhp-avg 20 --lr 0.035 --mom 0.5 --l2 0 --anchor-l2 0 \
  --m3-shift 4 --m3-l2-scale 32 --w-clamp 65 --max-clamped-frac 0.25 --rollback-patience-min 0.0 \
  --alt-freeze 0 --m3-diag-init 20 --rand-init 5 --m3-r6-mask 0x00 --m8-r6-mask 0x3F \
  --frz-vecs 60 --off-vecs 40 --checkpoint-sec 120 --checkpoints 90 \
  --out-json FPGA_code/logs/allday_1stage_k1/R35_180m_4x6_R4R5ped_FHPavg20_K16_lr0p035_mom0p5_L2_0_m3shift4_eq7fix_r6lock.json
```

## Contents

- `firmware_src/maml_platform.c` — T120 SoC firmware source (Eq. 7 sign fix, `dx8 >> 2`, `m3_grad_shift 0..10`, `4×6` pedestal, `fhp_avg` support)
- `pc_python/run_1stage_k1_true_enob.py` — 1-stage cumulative TRUE-ENOB training script
- `pc_python/diag_m3_sign_check.py` — finite-difference sign verification script
- `pc_python/watch_m3_changes.py` — live `M(3)`/`M(8)` terminal watcher
- `pc_python/show_weights.py` — formatted matrix printer
- `pc_python/flash_soc.py` — T120 C compile, BRAM patch & JTAG flash script
- `pc_python/live_gui_1stage_true_enob.py` — live monitor GUI
- `pc_python/card1_4x6_4quad_r4r5_pedestal_3p5ms.json` — calibrated `4×6` reference config
- `figures/r35_live_gui_32m_eq7fix_r6lock.png` — live monitor screenshot at `t = 32 min`
