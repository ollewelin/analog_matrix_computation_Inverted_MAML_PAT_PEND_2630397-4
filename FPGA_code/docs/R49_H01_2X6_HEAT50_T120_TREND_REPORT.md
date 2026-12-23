# R49 — `2×6` Matrix 50% Thermal Stress & 5-Phase Ablation (`H01`) with T120 120-Bin Fine Trend

**Date:** 2026-12-23  
**Hardware:** Card 1 (`VT / TRIM_REF` patched, `1k/1k` jumpers IN, `Sigmoid(10)` IN / `jumper_mode = 3`, `M(33)[0,0]` & `[1,0]` = `RU1C001UNTCL` calibrated `[+21, -6]`, all other cells = `DOX3134A`)  
**Matrix & Calibration:** `2×6` (`row5_pedestal_en = 3`: Rows 0–1 active, Rows 2–3 held at `X_cross = -35` with `x_ref = 0`, Rows 4–5 held at `DAC_2 = -120` DC pedestal). Strictly ONE start-up 64-vector calibration (`alpha = [0.1214, 0.0688, 0.0488, 0.1335, 0.1015, 0.1003]`, `beta = [-307, -328, -342, -367, -337, -330]`, `t = 3.5 ms`, `TRIM_REF = 136`).  
**Hyperparameters:** `K = 16`, `fhp_avg = 1`, `LR = 0.04`, `Mom = 0.6`, `L2 = 0`, `anchor_l2 = 0`, `m3_shift = 4`, `w_clamp = 45`, `±3.0 LSB/batch` step guard, `--rand-init 0` (`M3 = diag(+20)`, `M8 = 0`), `120` T120 trend bins (20 s/bin).

---

## 1. Executive Summary & 5-Phase Results (`222,896` Training Vectors)

| Phase | Time Window | Active Configuration | `COMP ON` ENOB | `COMP OFF` ENOB | Lift (`ON − OFF`) | `AC_RMSE` (`OFF → ON`) | T120 Fine Trend |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **Phase 1** | `0–5 min` | `M(8)` only (`M(3)` frozen), Heaters OFF | `+1.607 b` | `+2.015 b` | `-0.408 b` | `12.1 → 11.8 LSB` | `+1.701 b` |
| **Phase 2** | `5–10 min` | `M(3) + M(8)` active, Heaters OFF | `+1.957 b` | `+1.963 b` | `-0.006 b` | `12.4 → 12.3 LSB` | `+1.964 b` |
| **Phase 3** | `10–20 min` | `M(3) + M(8)` active, **50% HEAT ON** | **`+1.911 b`** | `-0.411 b` | **`+2.322 b`** | `18.9 → 12.3 LSB` | **`+1.993 b`** |
| **Phase 4** | `20–35 min` | `M(3)` reset/frozen, `M(8)` active, **50% HEAT ON** | **`+2.045 b`** | `-0.860 b` | **`+2.905 b` (+17.5 dB)** | **`23.4 → 10.9 LSB`** | **`+1.958 b`** |
| **Phase 5** | `35–40 min` | **BOTH `M(3)` & `M(8)` reset/frozen**, **50% HEAT ON** | **`-0.996 b`** | `-0.938 b` | `-0.058 b` | `24.5 → 24.3 LSB` | `-0.913 b` |

![H01 5-Phase Thermal Compensation & T120 Fine Trend Overview](figures/fig_h01_2x6_heat50_phases.png)

---

## 2. System Architecture & Test Protocol

- **Patent Fig. 1 & Fig. 8 (FHP):** During every training vector, `T120` injects orthogonal Walsh-Hadamard perturbations on `M(3)` and `M(8)` rows and demodulates column sensitivities on `ADC(45)` and `ADC(49)` to update `M(8)` (Eq. 2) and `M(3)` (Eq. 7) purely from analog silicon responses.
- **T120 On-Chip 120-Bin Trend Accumulator:** Every single physical training vector (`222,896` vectors over 40 min, ~5,600/min) is accumulated into 120 RAM bins (`sig_sum`, `loss_sum`, `cnt`) and plotted as the yellow `T120 Fine Trend` curve (`0.5 * log2(sig_sum / loss_sum)`), eliminating 60-vector eval sampling noise.
- **5-Phase Causal Protocol:**
  1. **`0–5 min`:** Cold baseline with `M(8)` only (`M(3)` frozen at `diag(+20)`). `COMP OFF` is already high (`+2.015 b`), leaving little residual error.
  2. **`5–10 min`:** `M(3)` unlocked alongside `M(8)`; `ON` reaches `+1.957 b` (`T120 = +1.964 b`).
  3. **`10–20 min` (`50%` Heaters ON at `t = 10.0 min`):** Thermal drift collapses `COMP OFF` from `+1.96 b → -0.411 b` (`AC_RMSE` rises `12.4 → 18.9 LSB`). `M(3) + M(8)` actively tracks the thermal disturbance, holding **`+1.911 b`** (`T120 = +1.993 b`, **`+2.322 b` lift**).
  4. **`20–35 min` (`M(3)` reset to `diag(+20)` & frozen, `M(8)` active, `50%` HEAT ON):** `COMP OFF` sinks further to `-0.860 b` (`AC_RMSE = 23.4 LSB`), while `M(8)` re-adapts and lifts `COMP ON` to **`+2.045 b`** (`+2.905 b` / `+17.5 dB` lift, cutting pure `AC_RMSE` in half: **`23.4 → 10.9 LSB`**).
  5. **`35–40 min` (BOTH `M(3)` & `M(8)` reset to start weights & frozen, `50%` HEAT ON):** `COMP ON` immediately collapses to **`-0.996 b`** (`T120 = -0.913 b`), matching `COMP OFF` (`-0.938 b`) and proving the `+2.905 b` / `-53% AC_RMSE` gain came 100% from the trained analog weights.

![Patent Fig. 1 Architecture & Fig. 8 FHP Injection](figures/fig_patent_fig1_architecture.jpg)
![Patent Fig. 8 Forward Hadamard Propagation Carrier Injection](figures/fig_patent_fig8_fhp_circuit.jpg)

---

## 3. Weight Trajectories & Exact Matrices (`M(3)` & `M(8)`)

![H01 Weight Trajectories Across All 6 Columns](figures/fig_h01_weight_trajectories_all6cols.png)

### `CP 5` (`t = 5.0 min`, End of `M(8)`-Only Cold Phase)
`M(3)` frozen at `diag(+20)` (`R6/R7 = ±[40, 24, 8, -8, -24, -40]`). `M(8)` `[7×6]` (`R0..R5` + `R6` bias):

```text
R0: [  -9, -10,  -2,   0,   3, -44]
R1: [ -11,  +4,  -8, +14, +14, +10]
R2: [ +45, +10, +11,  -5,  -5,  -5]
R3: [ -36,  -1,  -7,  -2,  -4,  +9]
R4: [ -11,  +1,  +5,   0,   0,  -1]
R5: [  -1, -11,  +9,  -7,  -3,  -3]
R6: [ -15,  -2, +12, -12, -11, -16]
```

### `CP 20` (`t = 20.0 min`, End of `M(3) + M(8)` Under `50%` Heat — `ON = +1.911 b`, `T120 = +1.993 b`)
`M(3)` `[8×6]` (`R0..R5` trained, `R6/R7` locked) and `M(8)` `[7×6]`:

```text
M(3) R0: [ +34,  +6,  +5, +22, +17, -28]   |   M(8) R0: [ -45, -10,  +1, -12,  +3, -45]
M(3) R1: [ +44, -35, +45, -45, +10, +39]   |   M(8) R1: [ +45,  +1,  -2,  +9,  +4,  +2]
M(3) R2: [  -7,   0, +19,   0,   0,   0]   |   M(8) R2: [ +45, +45,  +2, +16, -12, +33]
M(3) R3: [  -4,   0,  -1, +20,  +7,  +3]   |   M(8) R3: [ -44,  +3,  -6, +11,  -8,   0]
M(3) R4: [   0, +45, +27,  +1, +35,  +9]   |   M(8) R4: [  -2,  -2, +17,  -8, -14, -19]
M(3) R5: [ +37, +45, +35,  -7, +38, +25]   |   M(8) R5: [  +2, -11, +12, -12,  -4, -22]
                                           |   M(8) R6: [ +45, -10, +11,  -4,  -6, -15]
```

### `CP 35` (`t = 35.0 min`, End of `M(3)`-Reset / `M(8)`-Active Under `50%` Heat — `ON = +2.045 b`, `AC_RMSE = 10.9 LSB`)
`M(3)` frozen at `diag(+20)`; `M(8)` `[7×6]` adapted to:

```text
R0: [ -45, -34, -33, -43,  -6, -18]
R1: [ +13,  +1,  -4, +20, -45, -34]
R2: [ +44,  +8, +27, -21, +12, +23]
R3: [ -45, +31, -44, +44, -43, -22]
R4: [ -44,  +5,  +4, +44,  +2,  -2]
R5: [ -23, -39, +25, -44, -15,  -6]
R6: [ +11,  -3, +17,   0, -45, -45]
```

**Reproduce Command:**

```bash
/home/olle/anaconda3/bin/python -u FPGA_code/scripts/run_1stage_k1_true_enob.py \
  --cal-json FPGA_code/config/card1_2x6_4quad_r4r5_pedestal_3p5ms.json \
  --jumper-mode 3 --delay-us 3500 --trim-ref 136 --trim-dac38 0 --dac2-zero -35 --x-span 40 \
  --k-batch 16 --fhp-avg 1 --lr 0.04 --mom 0.6 --l2 0 --anchor-l2 0 \
  --m3-shift 4 --m3-l2-scale 32 --w-clamp 45 --max-clamped-frac 0.25 --rollback-patience-min 0.0 \
  --alt-freeze 0 --m3-unlock-min 5.0 --m3-reset-min 20.0 --m3-restore-min 35.0 --both-reset-freeze-min 35.0 \
  --heat-on-min 10.0 --heat-pct 50 \
  --m3-diag-init 20 --rand-init 0 --m3-r6-mask 0x00 --m8-r6-mask 0x3F \
  --continue-trend 0 --trend-bins 120 \
  --frz-vecs 60 --off-vecs 40 --checkpoint-sec 60 --checkpoints 40 \
  --out-json FPGA_code/logs/allday_1stage_k1/H01_40m_2x6_T120Trend_Heat50pctAt10m_lr0p04_mom0p6_L2_0_Step3.json
```
