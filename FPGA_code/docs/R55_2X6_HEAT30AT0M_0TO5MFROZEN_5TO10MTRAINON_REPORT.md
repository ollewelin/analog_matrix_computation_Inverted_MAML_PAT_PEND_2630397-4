# R55 — `2×6` 2-Layer Thermal Recovery Under 30% Heat From `t = 0` (`PH1` Frozen → `PH2` Training ON)

**Date:** 2026-12-24  
**Hardware:** Card 1 (`2×6` mode, `M(33)[0,0]` & `[1,0]` = `RU1C001UNTCL`, all other cells = `DOX3134A`, `Sigmoid(10)` IN / `jumper_mode = 3`).  
**Calibration (Heaters OFF):** ONE start-up 64-vector calibration (`alpha = [0.1222, 0.0640, 0.0491, 0.1242, 0.0970, 0.0892]`, `beta = [-268, -306, -313, -336, -319, -323]`, `t = 3.5 ms`, `TRIM_REF = 136`, `DAC_2 = -35 ± 40`). `CP 0 OFF = +1.740 b` (`RMSE = 13.6 LSB`).  
**Hyperparameters:** `K = 16`, `fhp_avg = 1`, `LR = 0.04`, `Mom = 0.6`, `L2 = 0`, `m3_shift = 4`, `w_clamp = 45`, `--m3-diag-init 20`, `100` T120 trend bins (`56,256` vectors).

> **Hardware Erratum (discovered & fixed 2026-12-25):** Following the earlier 1-layer `M(3)` bypass restoration (`H06`), **4 of 6 `100 Ω` series resistors on `ADC(45)` (`Col 0, 2, 4, 5`) were open-circuit** during `R55` (and `R54`, `R56–R61`). Thus `ADC(45)[0, 2, 4, 5]` were flat at `-340 .. -346 LSB` and **only `M(3)` `Col 1` and `Col 3` trained** (visible in `M(3) @ PH2` below), while `M(8) → ADC(49)` operated 6/6 normally. All 4 resistors were replaced and verified `6/6` live on `2026-12-25`.

---

## 1. Executive Summary & Phase Results (`PH1` Frozen → `PH2` Training ON)

| Phase | Time Window | `M(3)` / `M(8)` State & Heat | `COMP ON` ENOB | `COMP OFF` ENOB | Lift (`ON − OFF`) | `RMSE` (`OFF → ON`) | T120 Trend |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **PH1** | `0–5 min` | `M(3)+M(8)` **FROZEN** at start (`diag20`/`0`), **30% HEAT** | `+0.951 b` | `+0.991 b` | `-0.040 b` (-0.2 dB) | `23.8 → 24.1 LSB` | `+1.127 b` |
| **PH2** | `5–10 min` | `M(3)+M(8)` **Training ON**, **30% HEAT** | `+1.716 b` | `+0.454 b` | `+1.262 b` (+7.6 dB) | `33.2 → 13.8 LSB` | `+1.707 b` |

![R55 2x6 30% Heat PH1 Frozen to PH2 Training ON](figures/fig_r55_2x6_heat30_ph1_ph2.png)

<div class="pb"></div>

## 2. Weight Transitions (`PH1` Frozen Start → `PH2` Adapted @ `CP 10`) & Reproduce Command

- **`PH1` (`0–5 min`, Frozen under 30% Heat):** Both `ON` and `OFF` collapsed together from `+1.740 b` (`CP 0`) down to **`+0.523 b` (`RMSE = 31.3 LSB`)** at `t = 5.0 min`.
- **`PH2` (`5–10 min`, Training ON under 30% Heat):** Within 1 minute of unlocking (`CP 6`), `ON` jumped to `+1.569 b` (`RMSE = 14.1 LSB`), peaked at **`+2.076 b` (`RMSE = 12.8 LSB`, `corr = 0.969`, `+1.602 b` / `+9.65 dB` lift)** at `CP 7`, and held **`+1.654 b`** at `CP 10` (`+1.240 b` lift over `OFF = +0.414 b`).

```text
M(3) @ PH1 (CP 5, Frozen Start):        M(3) @ PH2 (CP 10, Adapted):
  R0: [+20,  +0,  +0,  +0,  +0,  +0]      R0: [+20, +10,  +0, +45,  +0,  +0]
  R1: [ +0, +20,  +0,  +0,  +0,  +0]      R1: [ +0, +42,  +0, -40,  +0,  +0]
  R2: [ +0,  +0, +20,  +0,  +0,  +0]      R2: [ +0,  +0, +20,  +0,  +0,  +0]
  R3: [ +0,  +0,  +0, +20,  +0,  +0]      R3: [ +0,  -1,  +0, +20,  +0,  +0]
  R4: [ +0,  +0,  +0,  +0, +20,  +0]      R4: [ +0,  +5,  +0, +14, +20,  +0]
  R5: [ +0,  +0,  +0,  +0,  +0, +20]      R5: [ +0, +11,  +0, +10,  +0, +20]

M(8) @ PH1 (CP 5, Frozen Start): All Zeros [0, 0, 0, 0, 0, 0]
M(8) @ PH2 (CP 10, Adapted):
  R0: [-27,  -9,  -5,  -1, -45, -18]      R1: [ -7,  -1,  -4,  -4, -45,  -4]
  R2: [+26,  -1,  -2, -12, +22, -45]      R3: [ -9, +16,  -9, +17, -15, -10]
  R4: [-45, +10,  +1,  +8,  +7, +43]      R5: [ +8, -11, +11, -18, -45,  -8]
  R6: [ +6,  -3, +10,  -6, +10,  -7]
```

**Reproduce Command:**

```bash
/home/olle/anaconda3/bin/python -u FPGA_code/scripts/run_1stage_k1_true_enob.py \
  --cal-json FPGA_code/config/card1_2x6_4quad_r4r5_pedestal_3p5ms.json \
  --jumper-mode 3 --delay-us 3500 --trim-ref 136 --trim-dac38 0 --dac2-zero -35 --x-span 40 \
  --k-batch 16 --fhp-avg 1 --lr 0.04 --mom 0.6 --l2 0 --anchor-l2 0 \
  --m3-shift 4 --m3-l2-scale 32 --w-clamp 45 --max-clamped-frac 0.25 --rollback-patience-min 0.0 \
  --heat-on-min 0.0 --heat-pct 30 --both-freeze-until-min 5.0 \
  --m3-diag-init 20 --rand-init 0 --m3-r6-mask 0x00 --m8-r6-mask 0x3F \
  --continue-trend 0 --trend-bins 100 \
  --frz-vecs 60 --off-vecs 40 --checkpoint-sec 60 --checkpoints 10 \
  --out-json FPGA_code/logs/allday_1stage_k1/R55_10m_2x6_2Layer_Heat30At0m_0to5mFrozen_5to10mTrainON.json
```

<div class="pb"></div>

## 3. Appendix: Real Silicon Matrix Calculations (`spot_checks_1in100` End-of-Phase Samples)

```text
2x6 Target Matrix W_m33 (Col 0 = RU1C001UNTCL, Col 1..5 = DOX3134A):
  Row 0: [ +20,  -12,  +16,  -10,  +18,  -14]
  Row 1: [ -12,  +20,  -10,  +16,  -14,  +18]
  alpha = [0.1222, 0.0640, 0.0491, 0.1242, 0.0970, 0.0892]   |   beta = [-268, -306, -313, -336, -319, -323] LSB
```

<div class="spot-card">
<div class="spot-hdr">PH1 (End of Frozen Start) (<code>t &approx; 4.7 min</code>, <code>epoch 2100</code>) &mdash; M(3)+M(8) FROZEN at start, 30% HEAT | Input <code>x_in = [-9, -30, 0, 0, 0, 0]</code></div>
<table class="spot-tbl">
<thead><tr><th>Calculation Step</th><th>Col 0 (RU1C)</th><th>Col 1 (DOX)</th><th>Col 2 (DOX)</th><th>Col 3 (DOX)</th><th>Col 4 (DOX)</th><th>Col 5 (DOX)</th></tr></thead>
<tbody>
<tr><td><code>x &middot; W_m33</code> (raw dot)</td><td>+180</td><td>-492</td><td>+156</td><td>-390</td><td>+258</td><td>-414</td></tr>
<tr><td>Digital Truth AC (<code>z_target &minus; &beta;</code>)</td><td>+22</td><td>-32</td><td>+8</td><td>-49</td><td>+25</td><td>-38</td></tr>
<tr><td>Silicon Output AC (<code>ADC49 &minus; &beta;</code>)</td><td><b>+53</b></td><td><b>-45</b></td><td><b>+40</b></td><td><b>-59</b></td><td><b>+31</b></td><td><b>-68</b></td></tr>
<tr><td>Error (<code>Silicon &minus; Truth</code>, LSB)</td><td class="err-bad">+31</td><td class="err-ok">-13</td><td class="err-bad">+32</td><td class="err-ok">-10</td><td class="err-ok">+6</td><td class="err-ok">-30</td></tr>
</tbody>
</table>
<div class="spot-meta"><b>1-Vector:</b> <code>sig_RMS = 31.7 LSB</code>, <code>RMSE = 23.1 LSB</code>, <b>1-Vec ENOB = <code>+0.46 b</code></b> &nbsp;|&nbsp; <b>100-Vec Rolling Window:</b> <code>sig_RMS = 49.7 LSB</code>, <code>RMSE = 28.4 LSB</code>, <b>Window ENOB = <code>+0.81 b</code></b></div>
</div>

<div class="spot-card">
<div class="spot-hdr">PH2 (End of Training ON) (<code>t &approx; 10.0 min</code>, <code>epoch 4400</code>) &mdash; M(3)+M(8) Training ON, 30% HEAT | Input <code>x_in = [+22, -19, 0, 0, 0, 0]</code></div>
<table class="spot-tbl">
<thead><tr><th>Calculation Step</th><th>Col 0 (RU1C)</th><th>Col 1 (DOX)</th><th>Col 2 (DOX)</th><th>Col 3 (DOX)</th><th>Col 4 (DOX)</th><th>Col 5 (DOX)</th></tr></thead>
<tbody>
<tr><td><code>x &middot; W_m33</code> (raw dot)</td><td>+668</td><td>-644</td><td>+542</td><td>-524</td><td>+662</td><td>-650</td></tr>
<tr><td>Digital Truth AC (<code>z_target &minus; &beta;</code>)</td><td>+82</td><td>-42</td><td>+27</td><td>-66</td><td>+64</td><td>-59</td></tr>
<tr><td>Silicon Output AC (<code>ADC49 &minus; &beta;</code>)</td><td><b>+87</b></td><td><b>-34</b></td><td><b>+24</b></td><td><b>-76</b></td><td><b>+78</b></td><td><b>-61</b></td></tr>
<tr><td>Error (<code>Silicon &minus; Truth</code>, LSB)</td><td class="err-ok">+5</td><td class="err-ok">+8</td><td class="err-ok">-3</td><td class="err-ok">-10</td><td class="err-ok">+14</td><td class="err-ok">-2</td></tr>
</tbody>
</table>
<div class="spot-meta"><b>1-Vector:</b> <code>sig_RMS = 59.4 LSB</code>, <code>RMSE = 8.1 LSB</code>, <b>1-Vec ENOB = <code>+2.87 b</code></b> &nbsp;|&nbsp; <b>100-Vec Rolling Window:</b> <code>sig_RMS = 49.9 LSB</code>, <code>RMSE = 15.1 LSB</code>, <b>Window ENOB = <code>+1.72 b</code></b></div>
</div>
