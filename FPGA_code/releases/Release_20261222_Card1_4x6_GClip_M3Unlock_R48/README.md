# Release 2026-12-22 — Card 1: `4×6` Pedestal, Glitch-Clipped FHP, `LR = 0.0` Null Control & Causal `M(3)` 5-Min Unlock (`R48`)

**Date:** 2026-12-22  
**Matched Reports:** `R46`, `R47`, and `R48` (included in `reports/`)  
**Firmware & Software Baseline:** Matches `main` commit `e6095c3` (flashed on Card 1 T120 SoC)

![R38 Causal 2-Layer Test with Vertical Line at t=5.0 min](figures/fig_r38_m8_only_vs_m3_unlock_5m.png)

---

## What Changed Since `Release_20261221_Card1_4x6_Eq7SignFix_R6Lock`

1. **Firmware (`firmware_src/maml_platform.c`) — Gradient / Step Glitch Guard:**
   - Added `step_w` clamping (`±128` Q1.14 = `±1.0 LSB/batch`) and `v_new` clamping (`±256` Q1.14 = `±2.0 LSB/batch`) inside `maml_momentum_step_antiwindup()` to prevent single transient ADC/ColTIA spikes from throwing the entire matrix `±60 LSB` in one window (as seen at CP 26 in `R35`).
2. **Host Training Script (`pc_python/run_1stage_k1_true_enob.py`):**
   - Fixed `--lr 0.0` so it sends `lr_q10 = 0` (previously clamped up to `1`), enabling exact matched null-control runs (`R47`).
   - Added `--m3-unlock-min <N>` to freeze `M(3)` (`subcmd 17`: `freeze_m3 = 1`) and train **only `M(8)`** for the first `N` minutes, then unlock `M(3)` (`R48` / `R38`).
3. **Transistor Characterization Scripts & Reports (`R46`, `R47`, `R48`):**
   - Added `compare_ru1c001_vs_dox3134a_xcross.py` and `sweep_ru1c001_comprehensive.py` comparing `RU1C001UNTCL` (`M(33)[0,0]`, `[1,0]`) vs. `DOX3134A` (`M(33)[0,1]`, `[1,1]`).

---

## Key Experimental Results (`R38` / `R48`, 2026-12-22)

- **Hardware State:** Card 1 (`VT / TRIM_REF` patched, `1k/1k` jumpers IN, `Sigmoid(10)` IN / `jumper_mode = 3`, heaters OFF). `M(33)[0,0]` & `[1,0]` use `RU1C001UNTCL` (~2× X-gain), while all remaining cells of `M(33)`, `M(3)`, and `M(8)` use `DOX3134A`.
- **Phase 1 (`0–5 min`, `M(8)` ONLY):** `6-col ON = +1.328 b` vs. `OFF = +1.057 b` (`+0.271 b` lift); disturbed Col 0 rose modestly from `-0.010 b → +0.412 b` (`corr = 0.824`).
- **Phase 2 (`5–22 min`, `M(3)` UNLOCKED + `M(8)`):** Within 1 minute of unlocking `M(3)`, Col 0 jumped `+0.43 b → +1.40 b` (averaging **`+1.416 b`**, `corr = 0.945`, vs. `-0.054 b` `OFF`), while 6-col `ON` climbed to **`+1.723 b`** (peak `+1.974 b`, **`+0.688 b` / `+4.14 dB`** lift, `AC_RMSE 30.5 → 19.1 LSB`).

---

## Reproduce Commands

```bash
# 1. R38 Causal 2-Layer Test (0-5m M(8) only, 5-30m M(3)+M(8))
/home/olle/anaconda3/bin/python -u pc_python/run_1stage_k1_true_enob.py \
  --cal-json pc_python/card1_4x6_4quad_r4r5_pedestal_3p5ms.json \
  --jumper-mode 3 --delay-us 3500 --trim-ref 136 --trim-dac38 0 --dac2-zero -35 --x-span 40 \
  --k-batch 16 --fhp-avg 1 --lr 0.035 --mom 0.5 --l2 320 --anchor-l2 0 \
  --m3-shift 4 --m3-l2-scale 32 --w-clamp 45 --max-clamped-frac 0.25 --rollback-patience-min 0.0 \
  --alt-freeze 0 --m3-unlock-min 5.0 --m3-diag-init 20 --rand-init 5 --m3-r6-mask 0x00 --m8-r6-mask 0x3F \
  --frz-vecs 60 --off-vecs 40 --checkpoint-sec 60 --checkpoints 30 \
  --out-json FPGA_code/logs/allday_1stage_k1/R38_30m_M8first5m_then_M3M8_4x6_K16_lr0p035_mom0p5_L2_320_m3shift4.json

# 2. Flash T120 firmware from this package (if needed)
python3 pc_python/flash_soc.py
```

## Contents

- `firmware_src/maml_platform.c` — T120 SoC firmware source (Eq. 7 sign fix, `dx8 >> 2`, `m3_grad_shift 0..10`, `4×6` pedestal, `fhp_avg`, glitch-clipping guard)
- `pc_python/` — `run_1stage_k1_true_enob.py`, `compare_ru1c001_vs_dox3134a_xcross.py`, `sweep_ru1c001_comprehensive.py`, `diag_m3_sign_check.py`, `watch_m3_changes.py`, `show_weights.py`, `flash_soc.py`, `live_gui_1stage_true_enob.py`, `card1_4x6_4quad_r4r5_pedestal_3p5ms.json`
- `reports/` — `R46`, `R47`, and `R48` PDF reports
- `figures/` — `fig_r38_*`, `fig_r37_*`, and `fig_ru1c001_*` PNG plots
