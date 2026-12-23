# R50 — `2×6` Causal Layer-Isolation Under 50% Thermal Stress (`H02`: `M(3)` Alone vs. `M(8)` Alone)

**Date:** 2026-12-23  
**Hardware:** Card 1 (`VT / TRIM_REF` patched, `1k/1k` jumpers IN, `Sigmoid(10)` IN / `jumper_mode = 3`, `M(33)[0,0]` & `[1,0]` = `RU1C001UNTCL` calibrated `[+21, -6]`, all other cells = `DOX3134A`)  
**Matrix & Calibration:** `2×6` (`row5_pedestal_en = 3`), ONE start-up 64-vector calibration (`alpha = [0.1259, 0.0701, 0.0491, 0.1344, 0.1007, 0.0928]`, `beta = [-273, -313, -322, -348, -324, -330]`, `t = 3.5 ms`, `TRIM_REF = 136`, `DAC_2 = -35 ± 40`).  
**Hyperparameters:** `K = 16`, `fhp_avg = 1`, `LR = 0.04`, `Mom = 0.6`, `L2 = 0`, `anchor_l2 = 0`, `m3_shift = 4`, `w_clamp = 45`, `±3.0 LSB/batch` step guard, `--rand-init 0`, `120` T120 trend bins (`221,968` vectors).

---

## 1. Executive Summary & 7-Phase Results

| Phase | Time Window | `M(3)` / `M(8)` State & Heat | `COMP ON` ENOB | `COMP OFF` ENOB | Lift (`ON − OFF`) | `AC_RMSE` (`OFF → ON`) | T120 Trend |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **Phase 1** | `0–5 min` | `M(8)` only (`M(3)` frozen), Heaters OFF | `+1.853 b` | `+1.766 b` | `+0.086 b` | `13.1 → 12.4 LSB` | `+1.698 b` |
| **Phase 2** | `5–10 min` | `M(3) + M(8)` active, Heaters OFF | `+2.032 b` | `+1.645 b` | `+0.387 b` | `12.7 → 11.8 LSB` | `+1.948 b` |
| **Phase 3** | `10–15 min` | **`M(3)` ONLY** (`M(8)` held @`10m`), **50% HEAT** | **`+1.955 b`** | `+0.282 b` | **`+1.673 b` (+10.1 dB)** | `19.2 → 13.4 LSB` | **`+1.897 b`** |
| **Phase 4** | `15–25 min` | `M(3) + M(8)` active, **50% HEAT** | **`+1.947 b`** | `-0.527 b` | **`+2.473 b` (+14.9 dB)** | `22.0 → 11.9 LSB` | **`+1.995 b`** |
| **Phase 5** | `25–30 min` | `M(3)` ONLY from start (`M(8) = 0`), **50% HEAT** | `-0.703 b` | `-0.638 b` | `-0.066 b` | `25.6 → 24.5 LSB` | `-0.658 b` |
| **Phase 6** | `30–35 min` | `M(8)` ONLY from start (`M(3) = diag 20`), **50% HEAT** | **`+1.851 b`** | `-0.672 b` | **`+2.523 b` (+15.2 dB)** | **`24.0 → 11.0 LSB`** | **`+1.828 b`** |
| **Phase 7** | `35–40 min` | BOTH frozen at start weights, **50% HEAT** | `-0.754 b` | `-0.725 b` | `-0.029 b` | `25.4 → 24.8 LSB` | `-0.754 b` |

![H02 7-Phase Causal Layer-Isolation Overview](figures/fig_h02_2x6_layer_iso_phases.png)

---

## 2. Three Key Scientific Findings from `H02`

1. **Layer 1 (`M(3)`) Alone Compensates Incoming 50% Heat When `M(8)` Is Held Nonzero (`10–15 min`):**
   - At `t = 10.0 min`, 50% heat turned ON while `M(8)` was **frozen at its `t = 10m` weights** (`max = 29 LSB`).
   - While `COMP OFF` collapsed `+1.834 → -0.078 → +0.084 b`, **`M(3)` alone adapted (`max 35 → 45 LSB`) and held `COMP ON` at `+1.955 b` (`+1.673 b` / `+10.1 dB` lift, `AC_RMSE 19.2 → 13.4 LSB`, `T120 = +1.897 b`)**.
2. **Mathematical Proof of Eq. 4 (`dx8 = W_m8 · σ2' · err49`) at `25–30 min`:**
   - When both `M(3)` and `M(8)` were reset to start weights (`M(8) = 0`) and `M(8)` was frozen, `dx8 = 0`, so **`M(3)` could not move (`max = 20 LSB`, `ON = -0.703 b` = `OFF`)**. Layer 1 strictly requires a nonzero Layer 2 (`M(8) ≠ 0`) to propagate error sensitivity back through `Sigmoid(4)`.
3. **Rapid Single-Minute Recovery by `M(8)` Alone (`30–35 min`):**
   - Unlocking `M(8)` from `0` at `30.0 min` (with `M(3)` frozen at `diag(+20)`) recovered `ENOB` in **1 minute** (`-0.736 → +1.628 b`), peaking at **`+2.343 b` (`+3.147 b` / `+18.95 dB` lift, `RMSE = 11.0 LSB`, `corr = 0.983`)** at `35 min`, before collapsing back to `-0.754 b` (`= OFF`) when both layers were frozen at `35–40 min`.

---

## 3. Weight Trajectories & Exact Matrices (`M(3)` & `M(8)`)

![H02 Weight Trajectories Across All 6 Columns](figures/fig_h02_weight_trajectories_all6cols.png)

### `CP 10` (`t = 10.0 min`, Before Heat) vs. `CP 15` (`t = 15.0 min`, End of `M(3)`-Only Heat Phase — `M(8)` Held Exact!)
`M(8)` `[7×6]` stayed **100% identical** between `CP 10` and `CP 15`:

```text
M(8) @ CP10=CP15:
  R0: [ -16, -20,  +1,  +4,  +1, -29]   R1: [ -19,  +1, -21, +16, +19, +22]
  R2: [ +28, +23, +12,  -2,   0,  -8]   R3: [ -29,  +6,  -5,  -6,  -1,  +4]
  R4: [ -19,  +8, +13,  -9, -12, -15]   R5: [  -8, -10, +23,  -6,  +8,  +1]
  R6: [  +7,  -6,  +4, -16,  -9,  -8]
```

Meanwhile **`M(3)` `[6×6]`** adapted under 50% heat from `CP 10` → `CP 15`:

```text
M(3) @ CP 10 (pre-heat):                  M(3) @ CP 15 (after 5m M3-only @ 50% heat):
  R0: [ +21,  +8,  -5, +10,  +3, -10]       R0: [ +24, -10, -17,  -1, +13, -45]
  R1: [ +12, +17,  +5,  -9,   0, +11]       R1: [  +5, -45, -16,  -1, +33, +22]
  R2: [  -1,  +1, +20,   0,   0,   0]       R2: [  -1,  +7, +20,   0,  +1,  -8]
  R3: [   0,   0,   0, +20,   0,   0]       R3: [  +1,  +6,   0, +20,   0, -10]
  R4: [ +24, +28, +12, +12, +35,  +3]       R4: [  -3, +44, +24, -10, +26, +45]
  R5: [ +19, +17, +10, +11, +16, +24]       R5: [  +7, -44, +14,  -8, +16, +45]
```

### `CP 25` (`t = 25.0 min`, `M(3)+M(8)` Under Heat) & `CP 35` (`t = 35.0 min`, `M(8)`-Only Under Heat)

```text
M(3) @ CP 25 (M3+M8):                     M(8) @ CP 25 (M3+M8):
  R0: [ +37, +27, +11, -16, +21, -45]       R0: [ -37, -17,  -3, -16,  -9, -44]
  R1: [ +45, -43, +19, -15, +35, +31]       R1: [ -21,  +3, -26,  +8, -22,  -4]
  R2: [  -7, +10, +20,   0,  +1,  -7]       R2: [ +45, +45,  +2,  +5,  -6, +11]
  R3: [  -4, +18,   0, +20,  +4, -10]       R3: [ -45,  -3,  -4,   0, +17, -12]
  R4: [ +10, +12, +38,  +8, +28, +18]       R4: [ +14,  +4, +15, -15,  -5, -11]
  R5: [ +44, -44, +25,   0, +40, +15]       R5: [ -10, -10,  +9,  -4,  -7, -12]
                                            R6: [ +45, -16, +14,  -1,  -3, -15]

M(8) @ CP 35 (M8-only, M3=diag20):
  R0: [ -37, -11,  -4,  +4,  -5,  -3]       R1: [ +10,  -2,  -1,  -2, -45, -37]
  R2: [ +21,  +2,  +3, -44, +10, +19]       R3: [ -45,   0, -38, +44, -44, -23]
  R4: [ -45,  +2,  -2,  -1,  +4,   0]       R5: [  -4, -15, +16, -15, -16,  -8]
  R6: [  +7,  -8,  +7,  +1, -45, -45]
```

**Reproduce Command:**

```bash
/home/olle/anaconda3/bin/python -u FPGA_code/scripts/run_1stage_k1_true_enob.py \
  --cal-json FPGA_code/config/card1_2x6_4quad_r4r5_pedestal_3p5ms.json \
  --jumper-mode 3 --delay-us 3500 --trim-ref 136 --trim-dac38 0 --dac2-zero -35 --x-span 40 \
  --k-batch 16 --fhp-avg 1 --lr 0.04 --mom 0.6 --l2 0 --anchor-l2 0 \
  --m3-shift 4 --m3-l2-scale 32 --w-clamp 45 --max-clamped-frac 0.25 --rollback-patience-min 0.0 \
  --h02-schedule 1 --heat-on-min 10.0 --heat-pct 50 \
  --m3-diag-init 20 --rand-init 0 --m3-r6-mask 0x00 --m8-r6-mask 0x3F \
  --continue-trend 0 --trend-bins 120 \
  --frz-vecs 60 --off-vecs 40 --checkpoint-sec 60 --checkpoints 40 \
  --out-json FPGA_code/logs/allday_1stage_k1/H02_40m_2x6_LayerIso_Heat50At10m_M8hold10to15_25M3only_30M8only.json
```
