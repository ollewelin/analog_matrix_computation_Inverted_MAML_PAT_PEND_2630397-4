# R51 — `2×6` Causal Layer-Isolation Under 30% Thermal Stress (`H03`: `M(3)` Alone vs. `M(8)` Alone)

**Date:** 2026-12-23  
**Hardware:** Card 1 (`VT / TRIM_REF` patched, `1k/1k` jumpers IN, `Sigmoid(10)` IN / `jumper_mode = 3`, `M(33)[0,0]` & `[1,0]` = `RU1C001UNTCL` calibrated `[+21, -6]`, all other cells = `DOX3134A`)  
**Matrix & Calibration:** `2×6` (`row5_pedestal_en = 3`), ONE start-up 64-vector calibration (`alpha = [0.1269, 0.0653, 0.0504, 0.1290, 0.0947, 0.0900]`, `beta = [-253, -303, -302, -327, -313, -324]`, `t = 3.5 ms`, `TRIM_REF = 136`, `DAC_2 = -35 ± 40`).  
**Hyperparameters:** `K = 16`, `fhp_avg = 1`, `LR = 0.04`, `Mom = 0.6`, `L2 = 0`, `anchor_l2 = 0`, `m3_shift = 4`, `w_clamp = 45`, `±3.0 LSB/batch` step guard, `--rand-init 0`, `120` T120 trend bins (`222,272` vectors).

---

## 1. Executive Summary & 7-Phase Results (`30%` Heat vs. `R50` `50%` Heat)

| Phase | Time Window | `M(3)` / `M(8)` State & Heat | `COMP ON` ENOB | `COMP OFF` ENOB | Lift (`ON − OFF`) | `AC_RMSE` (`OFF → ON`) | T120 Trend |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **Phase 1** | `0–5 min` | `M(8)` only (`M(3)` frozen), Heaters OFF | `+1.586 b` | `+1.188 b` | `+0.398 b` (+2.4 dB) | `12.6 → 12.1 LSB` | `+1.634 b` |
| **Phase 2** | `5–10 min` | `M(3) + M(8)` active, Heaters OFF | `+1.857 b` | `+0.892 b` | `+0.965 b` (+5.8 dB) | `13.3 → 12.2 LSB` | `+1.912 b` |
| **Phase 3** | `10–15 min` | **`M(3)` ONLY** (`M(8)` held @`10m`), **30% HEAT** | `+1.598 b` | `+1.432 b` | `+0.166 b` (+1.0 dB) | `15.6 → 13.5 LSB` | `+1.698 b` |
| **Phase 4** | `15–25 min` | `M(3) + M(8)` active, **30% HEAT** | `+1.856 b` | `+0.814 b` | `+1.042 b` (+6.3 dB) | `17.3 → 12.4 LSB` | `+1.918 b` |
| **Phase 5** | `25–30 min` | `M(3)` ONLY from start (`M(8) = 0`), **30% HEAT** | `+0.576 b` | `+0.663 b` | `-0.087 b` (-0.5 dB) | `19.7 → 18.3 LSB` | `+0.610 b` |
| **Phase 6** | `30–35 min` | `M(8)` ONLY from start (`M(3) = diag 20`), **30% HEAT** | `+1.768 b` | `+0.427 b` | `+1.341 b` (+8.1 dB) | `17.4 → 10.9 LSB` | `+1.787 b` |
| **Phase 7** | `35–40 min` | BOTH frozen at start weights, **30% HEAT** | `+0.436 b` | `+0.431 b` | `+0.004 b` (+0.0 dB) | `18.2 → 18.5 LSB` | `+0.449 b` |

![H03 7-Phase Causal Layer-Isolation Under 30% Heat](figures/fig_h03_2x6_layer_iso_phases.png)

---

## 2. Three Key Scientific Findings from `H03` (`30%` Heat) & Comparison to `R50` (`50%` Heat)

1. **Milder Thermal Drift (`30%` vs. `50%`) Leaves `COMP OFF` Positive (`+0.43 b` vs. `-0.75 b`):**
   - At `30%` heater duty (`t = 10.0 min`), `COMP OFF` drifted down from `+1.65 b` (`CP 0`) to `+0.814 b` (Phase 4) and `+0.431 b` (Phase 7) rather than crashing below `0 b` (`-0.754 b` in `R50`). During `10–15 min` (Phase 3, `M(3)`-only while `M(8)` was held at `t=10m`), `M(3)` adapted (`max 31 → 45 LSB`) and held `COMP ON = +1.598 b` (`T120 = +1.698 b`, `AC_RMSE 15.6 → 13.5 LSB`).
2. **Exact Reproduction of Eq. 4 (`dx8 = W_m8 · σ2' · err49 = 0` when `M(8) = 0`) at `25–30 min`:**
   - Resetting both layers (`M(8) = 0`) and enabling only `M(3)` froze `M(3)` at `diag(+20)` (`cos = 1.00/0.00`), yielding `ON = +0.576 b` vs. `OFF = +0.663 b` (`-0.087 b` lift).
3. **Rapid 1-Minute `M(8)`-Only Recovery Under `30%` Heat (`30–35 min`):**
   - Unlocking `M(8)` from `0` at `30.0 min` (with `M(3) = diag(+20)`) lifted `ON` to `+1.536 b` in 1 minute, averaging **`+1.768 b`** (peak **`+2.106 b`**, `+1.608 b` / `+9.68 dB` lift, `RMSE = 13.0 LSB`, `corr = 0.979`, `AC_RMSE 17.4 → 10.9 LSB`), before collapsing back to `+0.436 b` (`= OFF`) when frozen at `35–40 min`.

<div class="pb"></div>

## 3. Weight Trajectories & Exact Matrices (`M(3)` & `M(8)`)

![H03 Weight Trajectories All 6 Columns](figures/fig_h03_weight_trajectories_all6cols.png)

**`CP 10` (`t = 10.0 min`, Before Heat) vs. `CP 15` (`t = 15.0 min`, End of `M(3)`-Only Heat Phase — `M(8)` Held Exact!):**

```text
M(8) [7x6] stayed 100% IDENTICAL between CP 10 and CP 15:
  R0: [-14, -14,  +5,  -7, +12, -40]      R1: [-22,  -2, -13,  -8,  +9, +12]
  R2: [+28, +20,  +9,  +2,  +3,  -2]      R3: [-14, +11,  -5,  +3, -11,  +9]
  R4: [-11, +11, +19,  -5,  -7, -12]      R5: [ -3, -10,  +8,  -5, +10,  -7]
  R6: [ +4,  -9,  -6, -10,  -7,  -2]

Meanwhile M(3) [6x6] adapted under 30% heat from CP 10 -> CP 15:
M(3) @ CP 10 (pre-heat):                M(3) @ CP 15 (after 5m M3-only @ 30% heat):
  R0: [+17,  +2,  -6, +18,  +1,  -8]      R0: [+45, -45,  -8, +18,  +6, -15]
  R1: [+31, +22,  +0, -17,  +3, +13]      R1: [+33,  +8, -14,  +2, +19, -12]
  R2: [ -1,  +0, +20,  +0,  +0,  +0]      R2: [ -1, -13, +20,  +0,  -8,  +0]
  R3: [ -1,  +0,  +0, +20,  +0,  +0]      R3: [ +1,  -8,  +0, +20,  -8,  +0]
  R4: [+13, +21, +12, +15, +31,  +7]      R4: [-13, +41, +18,  -7, +45,  +7]
  R5: [+14, +16,  +9, +12, +13, +30]      R5: [ +1, +42, +12,  -9, +45, +36]
```

**`CP 25` (`t = 25.0 min`, `M(3)+M(8)` Under 30% Heat) & `CP 35` (`t = 35.0 min`, `M(8)`-Only Under 30% Heat):**

```text
M(3) @ CP 25 (M3+M8):                   M(8) @ CP 25 (M3+M8):
  R0: [+45, -42, -21, +45, +18, -45]      R0: [-45, -10,  -1,  -8,  +0, -45]
  R1: [+30,  +0, +16, -45, +18, +15]      R1: [ -4,  -8, -10,  +6,  -3,  +6]
  R2: [ -8, -13, +20,  +1,  -8,  +0]      R2: [+21, +23,  +7,  +1,  -9, +14]
  R3: [ -4,  -8,  +0, +20,  -6,  +0]      R3: [-42, +11,  -7,  +9,  -6,  -6]
  R4: [ +2, +25, +26, +13, +25,  -4]      R4: [-14, +11, +10,  -6, -15,  +0]
  R5: [+39, +33, +16,  +9, +38, +24]      R5: [ +0, -18,  +9, -12, +12, -33]
                                          R6: [+26, -20,  +6, -13,  -4,  -8]

M(8) @ CP 35 (M8-only, M3=diag20):
  R0: [-25,  -7,  +2,  -6,  -7,  -3]      R1: [ -5,  -7,  +0, -13, -45, -45]
  R2: [+35,  +2,  +3, -11, +25, +24]      R3: [-37, +15, -26, +30, -44, -43]
  R4: [-23, +10,  +3,  +1,  -1,  +9]      R5: [ +1,  -9,  +2, -10, -38, -15]
  R6: [ -6,  +4,  -1,  -1, -44,  -8]
```

**Reproduce Command:**

```bash
/home/olle/anaconda3/bin/python -u FPGA_code/scripts/run_1stage_k1_true_enob.py \
  --cal-json FPGA_code/config/card1_2x6_4quad_r4r5_pedestal_3p5ms.json \
  --jumper-mode 3 --delay-us 3500 --trim-ref 136 --trim-dac38 0 --dac2-zero -35 --x-span 40 \
  --k-batch 16 --fhp-avg 1 --lr 0.04 --mom 0.6 --l2 0 --anchor-l2 0 \
  --m3-shift 4 --m3-l2-scale 32 --w-clamp 45 --max-clamped-frac 0.25 --rollback-patience-min 0.0 \
  --h02-schedule 1 --heat-on-min 10.0 --heat-pct 30 \
  --m3-diag-init 20 --rand-init 0 --m3-r6-mask 0x00 --m8-r6-mask 0x3F \
  --continue-trend 0 --trend-bins 120 \
  --frz-vecs 60 --off-vecs 40 --checkpoint-sec 60 --checkpoints 40 \
  --out-json FPGA_code/logs/allday_1stage_k1/H03_40m_2x6_LayerIso_Heat30At10m_M8hold10to15_25M3only_30M8only.json
```

<div class="pb"></div>

## 4. Appendix: Real Silicon Matrix Calculations (`spot_checks_1in100` End-of-Phase Samples)

Each sample below is taken directly from the `1/100` T120 telemetry stream (`spot_checks_1in100`) near the end of each test phase. Every column shows the exact integer dot product `x·W`, the calibrated digital truth `z_ac = α·(x·W)` (`z_target − β`), the measured physical silicon output `y_ac = ADC(49) − β`, and the signed residual `Error = y_ac − z_ac`.

```text
2x6 Target Matrix W_m33 (Col 0 = RU1C001UNTCL, Col 1..5 = DOX3134A):
  Row 0: [ +20,  -12,  +16,  -10,  +18,  -14]
  Row 1: [ -12,  +20,  -10,  +16,  -14,  +18]
  alpha = [0.1269, 0.0653, 0.0504, 0.1290, 0.0947, 0.0900]   |   beta = [-253, -303, -302, -327, -313, -324] LSB
```

<div class="spot-card">
<div class="spot-hdr">Phase 1 (<code>t &approx; 4.5 min</code>, <code>epoch 2100</code>) &mdash; M(8) only, Heaters OFF | Input <code>x_in = [-9, -30, 0, 0, 0, 0]</code></div>
<table class="spot-tbl">
<thead><tr><th>Calculation Step</th><th>Col 0 (RU1C)</th><th>Col 1 (DOX)</th><th>Col 2 (DOX)</th><th>Col 3 (DOX)</th><th>Col 4 (DOX)</th><th>Col 5 (DOX)</th></tr></thead>
<tbody>
<tr><td><code>x &middot; W_m33</code> (raw dot)</td><td>+180</td><td>-492</td><td>+156</td><td>-390</td><td>+258</td><td>-414</td></tr>
<tr><td>Digital Truth AC (<code>z_target &minus; &beta;</code>)</td><td>+23</td><td>-33</td><td>+8</td><td>-51</td><td>+24</td><td>-38</td></tr>
<tr><td>Silicon Output AC (<code>ADC49 &minus; &beta;</code>)</td><td><b>+48</b></td><td><b>-41</b></td><td><b>-1</b></td><td><b>-69</b></td><td><b>+30</b></td><td><b>-37</b></td></tr>
<tr><td>Error (<code>Silicon &minus; Truth</code>, LSB)</td><td class="err-ok">+25</td><td class="err-ok">-8</td><td class="err-ok">-9</td><td class="err-ok">-18</td><td class="err-ok">+6</td><td class="err-ok">+1</td></tr>
</tbody>
</table>
<div class="spot-meta"><b>1-Vector:</b> <code>sig_RMS = 32.4 LSB</code>, <code>RMSE = 13.7 LSB</code>, <b>1-Vec ENOB = <code>+1.24 b</code></b> &nbsp;|&nbsp; <b>100-Vec Rolling Window:</b> <code>sig_RMS = 50.7 LSB</code>, <code>RMSE = 13.1 LSB</code>, <b>Window ENOB = <code>+1.95 b</code></b></div>
</div>

<div class="spot-card">
<div class="spot-hdr">Phase 2 (<code>t &approx; 9.5 min</code>, <code>epoch 4300</code>) &mdash; M(3)+M(8), Heaters OFF | Input <code>x_in = [+36, -8, 0, 0, 0, 0]</code></div>
<table class="spot-tbl">
<thead><tr><th>Calculation Step</th><th>Col 0 (RU1C)</th><th>Col 1 (DOX)</th><th>Col 2 (DOX)</th><th>Col 3 (DOX)</th><th>Col 4 (DOX)</th><th>Col 5 (DOX)</th></tr></thead>
<tbody>
<tr><td><code>x &middot; W_m33</code> (raw dot)</td><td>+816</td><td>-592</td><td>+656</td><td>-488</td><td>+760</td><td>-648</td></tr>
<tr><td>Digital Truth AC (<code>z_target &minus; &beta;</code>)</td><td>+104</td><td>-40</td><td>+33</td><td>-64</td><td>+72</td><td>-59</td></tr>
<tr><td>Silicon Output AC (<code>ADC49 &minus; &beta;</code>)</td><td><b>+88</b></td><td><b>-11</b></td><td><b>+17</b></td><td><b>-29</b></td><td><b>+56</b></td><td><b>-34</b></td></tr>
<tr><td>Error (<code>Silicon &minus; Truth</code>, LSB)</td><td class="err-ok">-16</td><td class="err-ok">+29</td><td class="err-ok">-16</td><td class="err-bad">+35</td><td class="err-ok">-16</td><td class="err-ok">+25</td></tr>
</tbody>
</table>
<div class="spot-meta"><b>1-Vector:</b> <code>sig_RMS = 66.2 LSB</code>, <code>RMSE = 24.0 LSB</code>, <b>1-Vec ENOB = <code>+1.46 b</code></b> &nbsp;|&nbsp; <b>100-Vec Rolling Window:</b> <code>sig_RMS = 45.5 LSB</code>, <code>RMSE = 12.8 LSB</code>, <b>Window ENOB = <code>+1.83 b</code></b></div>
</div>

<div class="spot-card">
<div class="spot-hdr">Phase 3 (<code>t &approx; 14.8 min</code>, <code>epoch 6600</code>) &mdash; M(3) ONLY (M8 held @10m), 30% HEAT | Input <code>x_in = [+16, -15, 0, 0, 0, 0]</code></div>
<table class="spot-tbl">
<thead><tr><th>Calculation Step</th><th>Col 0 (RU1C)</th><th>Col 1 (DOX)</th><th>Col 2 (DOX)</th><th>Col 3 (DOX)</th><th>Col 4 (DOX)</th><th>Col 5 (DOX)</th></tr></thead>
<tbody>
<tr><td><code>x &middot; W_m33</code> (raw dot)</td><td>+500</td><td>-492</td><td>+406</td><td>-400</td><td>+498</td><td>-494</td></tr>
<tr><td>Digital Truth AC (<code>z_target &minus; &beta;</code>)</td><td>+63</td><td>-33</td><td>+20</td><td>-53</td><td>+47</td><td>-45</td></tr>
<tr><td>Silicon Output AC (<code>ADC49 &minus; &beta;</code>)</td><td><b>+50</b></td><td><b>-32</b></td><td><b>+27</b></td><td><b>-83</b></td><td><b>+35</b></td><td><b>-23</b></td></tr>
<tr><td>Error (<code>Silicon &minus; Truth</code>, LSB)</td><td class="err-ok">-13</td><td class="err-ok">+1</td><td class="err-ok">+7</td><td class="err-ok">-30</td><td class="err-ok">-12</td><td class="err-ok">+22</td></tr>
</tbody>
</table>
<div class="spot-meta"><b>1-Vector:</b> <code>sig_RMS = 45.6 LSB</code>, <code>RMSE = 17.1 LSB</code>, <b>1-Vec ENOB = <code>+1.42 b</code></b> &nbsp;|&nbsp; <b>100-Vec Rolling Window:</b> <code>sig_RMS = 55.1 LSB</code>, <code>RMSE = 18.0 LSB</code>, <b>Window ENOB = <code>+1.61 b</code></b></div>
</div>

<div class="pb"></div>

### 4.1 R51 (H03) Real Silicon Matrix Calculations (Continued)

<div class="spot-card">
<div class="spot-hdr">Phase 4 (<code>t &approx; 24.8 min</code>, <code>epoch 11000</code>) &mdash; M(3)+M(8), 30% HEAT | Input <code>x_in = [-33, +18, 0, 0, 0, 0]</code></div>
<table class="spot-tbl">
<thead><tr><th>Calculation Step</th><th>Col 0 (RU1C)</th><th>Col 1 (DOX)</th><th>Col 2 (DOX)</th><th>Col 3 (DOX)</th><th>Col 4 (DOX)</th><th>Col 5 (DOX)</th></tr></thead>
<tbody>
<tr><td><code>x &middot; W_m33</code> (raw dot)</td><td>-876</td><td>+756</td><td>-708</td><td>+618</td><td>-846</td><td>+786</td></tr>
<tr><td>Digital Truth AC (<code>z_target &minus; &beta;</code>)</td><td>-112</td><td>+49</td><td>-37</td><td>+80</td><td>-81</td><td>+71</td></tr>
<tr><td>Silicon Output AC (<code>ADC49 &minus; &beta;</code>)</td><td><b>-105</b></td><td><b>+67</b></td><td><b>-49</b></td><td><b>+90</b></td><td><b>-86</b></td><td><b>+72</b></td></tr>
<tr><td>Error (<code>Silicon &minus; Truth</code>, LSB)</td><td class="err-ok">+7</td><td class="err-ok">+18</td><td class="err-ok">-12</td><td class="err-ok">+10</td><td class="err-ok">-5</td><td class="err-ok">+1</td></tr>
</tbody>
</table>
<div class="spot-meta"><b>1-Vector:</b> <code>sig_RMS = 75.6 LSB</code>, <code>RMSE = 10.4 LSB</code>, <b>1-Vec ENOB = <code>+2.87 b</code></b> &nbsp;|&nbsp; <b>100-Vec Rolling Window:</b> <code>sig_RMS = 54.3 LSB</code>, <code>RMSE = 12.9 LSB</code>, <b>Window ENOB = <code>+2.07 b</code></b></div>
</div>

<div class="spot-card">
<div class="spot-hdr">Phase 5 (<code>t &approx; 29.8 min</code>, <code>epoch 13200</code>) &mdash; M(3) ONLY from start (M8=0), 30% HEAT | Input <code>x_in = [-19, +11, 0, 0, 0, 0]</code></div>
<table class="spot-tbl">
<thead><tr><th>Calculation Step</th><th>Col 0 (RU1C)</th><th>Col 1 (DOX)</th><th>Col 2 (DOX)</th><th>Col 3 (DOX)</th><th>Col 4 (DOX)</th><th>Col 5 (DOX)</th></tr></thead>
<tbody>
<tr><td><code>x &middot; W_m33</code> (raw dot)</td><td>-512</td><td>+448</td><td>-414</td><td>+366</td><td>-496</td><td>+464</td></tr>
<tr><td>Digital Truth AC (<code>z_target &minus; &beta;</code>)</td><td>-66</td><td>+29</td><td>-22</td><td>+47</td><td>-48</td><td>+42</td></tr>
<tr><td>Silicon Output AC (<code>ADC49 &minus; &beta;</code>)</td><td><b>-4</b></td><td><b>+56</b></td><td><b>-7</b></td><td><b>+80</b></td><td><b>-34</b></td><td><b>+35</b></td></tr>
<tr><td>Error (<code>Silicon &minus; Truth</code>, LSB)</td><td class="err-bad">+62</td><td class="err-ok">+27</td><td class="err-ok">+15</td><td class="err-bad">+33</td><td class="err-ok">+14</td><td class="err-ok">-7</td></tr>
</tbody>
</table>
<div class="spot-meta"><b>1-Vector:</b> <code>sig_RMS = 44.6 LSB</code>, <code>RMSE = 32.0 LSB</code>, <b>1-Vec ENOB = <code>+0.48 b</code></b> &nbsp;|&nbsp; <b>100-Vec Rolling Window:</b> <code>sig_RMS = 46.8 LSB</code>, <code>RMSE = 33.4 LSB</code>, <b>Window ENOB = <code>+0.49 b</code></b></div>
</div>

<div class="spot-card">
<div class="spot-hdr">Phase 6 (<code>t &approx; 34.8 min</code>, <code>epoch 15400</code>) &mdash; M(8) ONLY from start (M3=diag20), 30% HEAT | Input <code>x_in = [+28, +6, 0, 0, 0, 0]</code></div>
<table class="spot-tbl">
<thead><tr><th>Calculation Step</th><th>Col 0 (RU1C)</th><th>Col 1 (DOX)</th><th>Col 2 (DOX)</th><th>Col 3 (DOX)</th><th>Col 4 (DOX)</th><th>Col 5 (DOX)</th></tr></thead>
<tbody>
<tr><td><code>x &middot; W_m33</code> (raw dot)</td><td>+488</td><td>-216</td><td>+388</td><td>-184</td><td>+420</td><td>-284</td></tr>
<tr><td>Digital Truth AC (<code>z_target &minus; &beta;</code>)</td><td>+62</td><td>-15</td><td>+20</td><td>-25</td><td>+40</td><td>-27</td></tr>
<tr><td>Silicon Output AC (<code>ADC49 &minus; &beta;</code>)</td><td><b>+66</b></td><td><b>+4</b></td><td><b>+6</b></td><td><b>-20</b></td><td><b>+30</b></td><td><b>-18</b></td></tr>
<tr><td>Error (<code>Silicon &minus; Truth</code>, LSB)</td><td class="err-ok">+4</td><td class="err-ok">+19</td><td class="err-ok">-14</td><td class="err-ok">+5</td><td class="err-ok">-10</td><td class="err-ok">+9</td></tr>
</tbody>
</table>
<div class="spot-meta"><b>1-Vector:</b> <code>sig_RMS = 35.2 LSB</code>, <code>RMSE = 11.4 LSB</code>, <b>1-Vec ENOB = <code>+1.63 b</code></b> &nbsp;|&nbsp; <b>100-Vec Rolling Window:</b> <code>sig_RMS = 37.5 LSB</code>, <code>RMSE = 10.8 LSB</code>, <b>Window ENOB = <code>+1.80 b</code></b></div>
</div>

<div class="spot-card">
<div class="spot-hdr">Phase 7 (<code>t &approx; 39.8 min</code>, <code>epoch 17600</code>) &mdash; BOTH frozen at start, 30% HEAT | Input <code>x_in = [-38, -13, 0, 0, 0, 0]</code></div>
<table class="spot-tbl">
<thead><tr><th>Calculation Step</th><th>Col 0 (RU1C)</th><th>Col 1 (DOX)</th><th>Col 2 (DOX)</th><th>Col 3 (DOX)</th><th>Col 4 (DOX)</th><th>Col 5 (DOX)</th></tr></thead>
<tbody>
<tr><td><code>x &middot; W_m33</code> (raw dot)</td><td>-604</td><td>+196</td><td>-478</td><td>+172</td><td>-502</td><td>+298</td></tr>
<tr><td>Digital Truth AC (<code>z_target &minus; &beta;</code>)</td><td>-78</td><td>+13</td><td>-25</td><td>+22</td><td>-49</td><td>+27</td></tr>
<tr><td>Silicon Output AC (<code>ADC49 &minus; &beta;</code>)</td><td><b>-54</b></td><td><b>+42</b></td><td><b>-17</b></td><td><b>+48</b></td><td><b>-118</b></td><td><b>-13</b></td></tr>
<tr><td>Error (<code>Silicon &minus; Truth</code>, LSB)</td><td class="err-ok">+24</td><td class="err-ok">+29</td><td class="err-ok">+8</td><td class="err-ok">+26</td><td class="err-bad">-69</td><td class="err-bad">-40</td></tr>
</tbody>
</table>
<div class="spot-meta"><b>1-Vector:</b> <code>sig_RMS = 41.8 LSB</code>, <code>RMSE = 37.7 LSB</code>, <b>1-Vec ENOB = <code>+0.15 b</code></b> &nbsp;|&nbsp; <b>100-Vec Rolling Window:</b> <code>sig_RMS = 50.0 LSB</code>, <code>RMSE = 35.6 LSB</code>, <b>Window ENOB = <code>+0.49 b</code></b></div>
</div>
