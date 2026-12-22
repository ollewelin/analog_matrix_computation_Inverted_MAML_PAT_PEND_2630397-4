# R48 — Causal 2-Layer Unlock Experiment (`R38`): `M(8)` Only (`0–5 min`) vs. `M(3) + M(8)` (`5–22 min`)

**Date:** 2026-12-22  
**Status:** **PRELIMINARY EXPERIMENTAL REPORT — CAUSAL 2-LAYER INTERVENTION**  
**Hardware:** Card 1 (`VT / TRIM_REF` patched, `1k/1k` jumpers IN, `Sigmoid(10)` IN / `jumper_mode = 3`, heaters OFF)  
**Calibration Rule:** Strictly ONE single start-up 64-vector calibration (`t = 3.5 ms`, `TRIM_REF = 136`, `DAC_2 = -35 ± 40`, `4×6` R4+R5 DC pedestal, `anchor_l2 = 0`).

---

## 1. Experiment Design & Physical Mismatch in `M(33)` Column 0

In this experiment (`R38`, 22 checkpoints at 1-minute resolution), Card 1 had a **deliberate asymmetric transistor mismatch** in the main matrix `M(33)`:
- **Rows 0 & 1 of Column 0 (`M(33)[0,0]` and `M(33)[1,0]`):** Populated with the **new ROHM `RU1C001UNTCL`** small-signal N-MOSFETs (~2× higher X-multiplier gain, `peak dY/dW = 33.6–38.0 LSB/LSB`).
- **Rows 2 & 3 of Column 0 and all other cells in `M(33)` (plus all of `M(3)` and `M(8)`):** Still populated with the **original `DOX3134A`** power-switch MOSFETs (~1× gain, `peak dY/dW = 14.2–19.5 LSB/LSB`).
- **Why this ruins `4×6` Column 0 `COMP OFF` ENOB:** Because Rows 0–1 have roughly **2× the gain** of Rows 2–3 inside the exact same column while `W_phys_direct` was calibrated for `DOX3134A`, a single linear column scale (`alpha[0]`) cannot compensate the per-row gain mismatch. As a result, Column 0 **`COMP OFF`** collapses to **`-0.05 b` (`corr ≈ 0.70–0.72`)**.

To isolate the causal contribution of **Layer 1 (`M(3)`)** vs. **Layer 2 (`M(8)`)** in the 2-layer nonlinear compensation network (`M(3) → Sigmoid(4) → M(8) → Sigmoid(10)`), we ran a timed intervention:
1. **Phase 1 (`t = 0.0 → 5.0 min`, `CP 1–5`):** **`M(3)` FROZEN** (`subcmd 17`: `freeze_m3 = 1`), training **ONLY `M(8)`**.
2. **Phase 2 (`t = 5.0 → 22.0 min`, `CP 6–22`):** **`M(3)` UNLOCKED** (`subcmd 17`: `freeze_m3 = 0`), training **BOTH `M(3)` + `M(8)`** (`K = 16`, `fhp_avg = 1`, `LR = 0.035`, `Mom = 0.5`, `L2 = 320`, `w_clamp = 45`, `m3_shift = 4`).

---

## 2. Results: Step Jump at `t = 5.0 min` When Layer 1 (`M(3)`) Unlocks

| Metric | **Phase 1: `0–5 min` (`M(8)` ONLY)** | **Phase 2: `5–22 min` (`M(3) + M(8)`)** | **Causal Change After `M(3)` Unlock** |
| :--- | :---: | :---: | :---: |
| **6-Col `COMP OFF` TRUE ENOB** | `+1.057 b` | `+1.035 b` | `-0.022 b` *(baseline unchanged)* |
| **6-Col `COMP ON` TRUE ENOB** | `+1.328 b` | **`+1.723 b`** *(peak `+1.974 b`)* | **`+0.395 b`** |
| **6-Col Lift (`ON − OFF`)** | `+0.271 b` (`+1.63 dB`) | **`+0.688 b` (`+4.14 dB`)** | **`+0.417 b` (`2.5×` larger lift)** |
| **6-Col Pure `AC_RMSE` (`OFF → ON`)** | `30.4 → 25.1 LSB` | **`30.5 → 19.1 LSB`** | **`-6.0 LSB` extra AC reduction** |
| **Col 0 `COMP OFF` ENOB / `corr`** | `-0.010 b` / `0.720` | `-0.054 b` / `0.701` | *unchanged (~0.0 b)* |
| **Col 0 `COMP ON` ENOB / `corr`** | `+0.412 b` / `0.824` | **`+1.416 b` / `0.945`** | **`+1.004 b` (`+6.0 dB`!)** |

![R38 Causal 2-Layer Test with Vertical Line at t=5.0 min](figures/fig_r38_m8_only_vs_m3_unlock_5m.png)

### Key Observations
- **Phase 1 (`M(8)` alone, `0–5 min`):** With `M(3)` frozen at its random init (`[15, 3, 3, 4, 2, 5]`), `M(8)` alone improves Col 0 slightly (`-0.01 b → +0.41 b`) and plateaus quickly around `~1.33–1.37 b` total (`M8[1,0]` hits `-45`).
- **Exact moment `M(3)` unlocks (`t = 5.0 min → CP 6 at 6.0 min`):** Within **1 minute**, Col 0 jumps from **`+0.43 b → +1.40 b`** (`+0.97 b` step!), and stabilizes around **`+1.42 b`** (`~1.2 b` cumulative across all 20 min in the Live GUI, `corr = 0.945`), while 6-col `ON` climbs to **`+1.72–1.97 b`**.
- **2-Layer Co-Adaptation:** As `M(3)[:, 0]` moves from `[15, 3, 3, 4, 2, 5]` → `[27, -1, -1, -3, -16, -7]`, `M(8)[:, 0]` immediately re-adapts (`M8[2,0]: +2 → -26`, `M8[4,0]: +4 → -14`, and `M8[1,0]` backs off the `-45` clamp to `-33`). This indicates the 2-layer network is actively cooperating to linearize the gross per-row mismatch in `M(33)` Column 0.

![R38 Live GUI Monitor at t = 20 min](figures/fig_r38_live_gui_20m.png)

---

## 3. Inventor's Note & Next Steps

- While these results show a clear, repeatable step improvement at `t = 5.0 min` when `M(3)` is unlocked, **Olle Welin** continues to treat this as preliminary evidence and plans to:
  1. Replace the remaining `DOX3134A` transistors in **`M(3)`** and **`M(8)`** (and then **`M(33)`**) with **`RU1C001UNTCL`** (plus test alternative transistors such as `2SK3018`).
  2. Re-run clean 2-layer ON/OFF and timed-unlock ablations on the uniform, upgraded silicon to confirm whether the 2-layer nonlinear network delivers consistent `2.0–2.5 bit` lift.
- **Reproduce Command:**
  ```bash
  /home/olle/anaconda3/bin/python -u FPGA_code/scripts/run_1stage_k1_true_enob.py \
    --cal-json FPGA_code/config/card1_4x6_4quad_r4r5_pedestal_3p5ms.json \
    --jumper-mode 3 --delay-us 3500 --trim-ref 136 --trim-dac38 0 --dac2-zero -35 --x-span 40 \
    --k-batch 16 --fhp-avg 1 --lr 0.035 --mom 0.5 --l2 320 --anchor-l2 0 \
    --m3-shift 4 --m3-l2-scale 32 --w-clamp 45 --max-clamped-frac 0.25 --rollback-patience-min 0.0 \
    --alt-freeze 0 --m3-unlock-min 5.0 --m3-diag-init 20 --rand-init 5 --m3-r6-mask 0x00 --m8-r6-mask 0x3F \
    --frz-vecs 60 --off-vecs 40 --checkpoint-sec 60 --checkpoints 30 \
    --out-json FPGA_code/logs/allday_1stage_k1/R38_30m_M8first5m_then_M3M8_4x6_K16_lr0p035_mom0p5_L2_320_m3shift4.json
  ```
