# R54 — Restored 2-Layer `M(3)+M(8)` (`H06`) vs. 1-Layer `M(3)` Direct (`R52`/`H04` & `R53`/`H05`)

**Date:** 2026-12-23  
**Hardware & Firmware Restored:** Removed the six 1 kΩ 1-layer bypass resistors, reinstalled `Sigmoid(10)` jumpers, and reflashed original 2-layer T120 C firmware (`t120_master_BACKUP_2LAYER_WORKING_20261223`, zero diff).  
**Matrix & Calibration:** `2×6` (`M(33)[0,0]` & `[1,0]` = `RU1C001UNTCL`), ONE start-up 64-vector calibration (`alpha = [0.1282, 0.0690, 0.0483, 0.1330, 0.0997, 0.0923]`, `beta = [-240, -301, -306, -336, -319, -329]`, `t = 3.5 ms`, `TRIM_REF = 136`, `DAC_2 = -35 ± 40`).  
**Hyperparameters:** `K = 16`, `fhp_avg = 1`, `LR = 0.04`, `Mom = 0.6`, `L2 = 0`, `w_clamp = 45`, `--m3-diag-init 20`, `83,792` T120 vectors.

> **Hardware Erratum (discovered & fixed 2026-12-25):** During the restoration from the 1-layer bypass (`H04`/`H05`), **4 of 6 `100 Ω` series resistors on `ADC(45)` (`Col 0, 2, 4, 5`) became open-circuit**. Consequently, in `R54` (`H06`) through `R61`, `ADC(45)[0, 2, 4, 5]` were pinned flat at `-340 .. -346 LSB` and **only `M(3)` `Col 1` and `Col 3` received feedback** (noticeable in the `CP 10` matrix below), while `M(8) → ADC(49)` remained 6/6 operational. All 4 resistors were replaced and verified `6/6` live on `2026-12-25`.

---

## 1. Exact 1:1 Comparison: Restored 2-Layer (`R54`/`H06`) vs. 1-Layer (`R52`/`H04` & `R53`/`H05`)

![Exact 1:1 Comparison R54 vs R52 and R53](figures/fig_h06_2layer_vs_h04_h05_1layer_15m.png)

| Run & Architecture | `0–5 min` Cold ON (`OFF`) | `5–10 min` 30% Heat ON (`OFF`) | `5–10m` ON RMSE | `10–15 min` Frozen ON (`OFF`) |
| :--- | :---: | :---: | :---: | :---: |
| **`R52` (`H04`, 1-Layer `M(3)`)** | `+1.456 b` (`+1.225 b`) | `+1.252 b` (`+0.800 b`) | `26.1 LSB` | `+0.212 b` (`+0.250 b`) |
| **`R53` (`H05`, 1-Layer `M(3)` Warm)** | `+1.554 b` (`+1.431 b`) | `+1.378 b` (`+0.654 b`) | `25.5 LSB` | `+0.270 b` (`+0.161 b`) |
| **`R54` (`H06`, 2-Layer Restored)** | **`+1.786 b`** (`+1.347 b`) | **`+1.789 b`** (`+0.978 b`, `CP 10 = +1.929 b`) | **`15.0 LSB`** (`12.8 LSB @ CP10`) | `+0.554 b` (`+0.559 b`) |

<div class="pb"></div>

## 2. `R54` (`H06`) Restored 2-Layer Results & Weight Matrices

| Phase | Time Window | State & Heat | `COMP ON` ENOB | `COMP OFF` ENOB | Lift (`ON − OFF`) | `RMSE` (`OFF → ON`) | T120 Trend |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **Phase 1** | `0–5 min` | 2-Layer `M(3)+M(8)` ON, Heaters OFF | `+1.786 b` | `+1.347 b` | `+0.440 b` (+2.6 dB) | `18.7 → 14.7 LSB` | `+1.758 b` |
| **Phase 2** | `5–10 min` | 2-Layer `M(3)+M(8)` ON, **30% HEAT** | `+1.789 b` | `+0.978 b` | `+0.811 b` (+4.9 dB) | `24.8 → 15.0 LSB` | `+1.820 b` |
| **Phase 3** | `10–15 min` | BOTH reset to start & **FROZEN**, **30% HEAT** | `+0.554 b` | `+0.559 b` | `-0.005 b` (-0.0 dB) | `35.1 → 35.2 LSB` | `+0.435 b` |

![H06 Restored 2-Layer Phases](figures/fig_h06_2layer_restored_phases.png)

**Exact 2-Layer Matrices at `CP 10` (`t = 10.0 min`, End of 30% Heat Phase — `ON = +1.929 b`, `RMSE = 12.8 LSB`):**

```text
M(3) [6x6] @ CP 10:                     M(8) [7x6] @ CP 10:
  R0: [+20, +37,  +0, +33,  +0,  +0]      R0: [-24, -22,  -6,  -6, -33, -45]
  R1: [ +0, +32,  +0, -16,  +0,  +0]      R1: [ -5,  -1,  -6,  +0, -18,  -8]
  R2: [ +0,  +0, +20,  +0,  +0,  +0]      R2: [+36,  +9,  +9,  -9, -43,  +6]
  R3: [ +0,  +0,  +0, +20,  +0,  +0]      R3: [ +6, +10, -13, +12, -22,  +0]
  R4: [ +0,  -2,  +0,  +8, +20,  +0]      R4: [-42,  +9,  -1,  +6, +36,  +4]
  R5: [ +0,  +6,  +0,  +5,  +0, +20]      R5: [ +0, -18, +15, -17, -43, -16]
                                          R6: [ -3,  -2,  +9,  -7,  -1, -16]
```

<div class="pb"></div>

## 3. Appendix: Real Silicon Matrix Calculations (`spot_checks_1in100` End-of-Phase Samples)

```text
2x6 Target Matrix W_m33 (Col 0 = RU1C001UNTCL, Col 1..5 = DOX3134A):
  Row 0: [ +20,  -12,  +16,  -10,  +18,  -14]
  Row 1: [ -12,  +20,  -10,  +16,  -14,  +18]
  alpha = [0.1282, 0.0690, 0.0483, 0.1330, 0.0997, 0.0923]   |   beta = [-240, -301, -306, -336, -319, -329] LSB
```

<div class="spot-card">
<div class="spot-hdr">Phase 1 (<code>t &approx; 3.0 min</code>, <code>epoch 1400</code>) &mdash; 2-Layer M(3)+M(8) ON, Heaters OFF | Input <code>x_in = [+28, -35, 0, 0, 0, 0]</code></div>
<table class="spot-tbl">
<thead><tr><th>Calculation Step</th><th>Col 0 (RU1C)</th><th>Col 1 (DOX)</th><th>Col 2 (DOX)</th><th>Col 3 (DOX)</th><th>Col 4 (DOX)</th><th>Col 5 (DOX)</th></tr></thead>
<tbody>
<tr><td><code>x &middot; W_m33</code> (raw dot)</td><td>+980</td><td>-1036</td><td>+798</td><td>-840</td><td>+994</td><td>-1022</td></tr>
<tr><td>Digital Truth AC (<code>z_target &minus; &beta;</code>)</td><td>+126</td><td>-73</td><td>+39</td><td>-113</td><td>+99</td><td>-95</td></tr>
<tr><td>Silicon Output AC (<code>ADC49 &minus; &beta;</code>)</td><td><b>+143</b></td><td><b>-84</b></td><td><b>+46</b></td><td><b>-145</b></td><td><b>+125</b></td><td><b>-106</b></td></tr>
<tr><td>Error (<code>Silicon &minus; Truth</code>, LSB)</td><td class="err-ok">+17</td><td class="err-ok">-11</td><td class="err-ok">+7</td><td class="err-bad">-32</td><td class="err-ok">+26</td><td class="err-ok">-11</td></tr>
</tbody>
</table>
<div class="spot-meta"><b>1-Vector:</b> <code>sig_RMS = 95.1 LSB</code>, <code>RMSE = 19.5 LSB</code>, <b>1-Vec ENOB = <code>+2.29 b</code></b> &nbsp;|&nbsp; <b>100-Vec Rolling Window:</b> <code>sig_RMS = 44.0 LSB</code>, <code>RMSE = 19.7 LSB</code>, <b>Window ENOB = <code>+1.16 b</code></b></div>
</div>

<div class="spot-card">
<div class="spot-hdr">Phase 2 (<code>t &approx; 9.7 min</code>, <code>epoch 4300</code>) &mdash; 2-Layer M(3)+M(8) ON, 30% HEAT | Input <code>x_in = [-37, +19, 0, 0, 0, 0]</code></div>
<table class="spot-tbl">
<thead><tr><th>Calculation Step</th><th>Col 0 (RU1C)</th><th>Col 1 (DOX)</th><th>Col 2 (DOX)</th><th>Col 3 (DOX)</th><th>Col 4 (DOX)</th><th>Col 5 (DOX)</th></tr></thead>
<tbody>
<tr><td><code>x &middot; W_m33</code> (raw dot)</td><td>-968</td><td>+824</td><td>-782</td><td>+674</td><td>-932</td><td>+860</td></tr>
<tr><td>Digital Truth AC (<code>z_target &minus; &beta;</code>)</td><td>-125</td><td>+57</td><td>-39</td><td>+90</td><td>-94</td><td>+79</td></tr>
<tr><td>Silicon Output AC (<code>ADC49 &minus; &beta;</code>)</td><td><b>-135</b></td><td><b>+66</b></td><td><b>-51</b></td><td><b>+108</b></td><td><b>-99</b></td><td><b>+83</b></td></tr>
<tr><td>Error (<code>Silicon &minus; Truth</code>, LSB)</td><td class="err-ok">-10</td><td class="err-ok">+9</td><td class="err-ok">-12</td><td class="err-ok">+18</td><td class="err-ok">-5</td><td class="err-ok">+4</td></tr>
</tbody>
</table>
<div class="spot-meta"><b>1-Vector:</b> <code>sig_RMS = 85.2 LSB</code>, <code>RMSE = 10.7 LSB</code>, <b>1-Vec ENOB = <code>+2.99 b</code></b> &nbsp;|&nbsp; <b>100-Vec Rolling Window:</b> <code>sig_RMS = 50.3 LSB</code>, <code>RMSE = 11.4 LSB</code>, <b>Window ENOB = <code>+2.15 b</code></b></div>
</div>

<div class="spot-card">
<div class="spot-hdr">Phase 3 (<code>t &approx; 15.0 min</code>, <code>epoch 6600</code>) &mdash; BOTH Reset & FROZEN, 30% HEAT | Input <code>x_in = [+32, -40, 0, 0, 0, 0]</code></div>
<table class="spot-tbl">
<thead><tr><th>Calculation Step</th><th>Col 0 (RU1C)</th><th>Col 1 (DOX)</th><th>Col 2 (DOX)</th><th>Col 3 (DOX)</th><th>Col 4 (DOX)</th><th>Col 5 (DOX)</th></tr></thead>
<tbody>
<tr><td><code>x &middot; W_m33</code> (raw dot)</td><td>+1120</td><td>-1184</td><td>+912</td><td>-960</td><td>+1136</td><td>-1168</td></tr>
<tr><td>Digital Truth AC (<code>z_target &minus; &beta;</code>)</td><td>+144</td><td>-83</td><td>+44</td><td>-129</td><td>+113</td><td>-109</td></tr>
<tr><td>Silicon Output AC (<code>ADC49 &minus; &beta;</code>)</td><td><b>+197</b></td><td><b>-88</b></td><td><b>+74</b></td><td><b>-136</b></td><td><b>+114</b></td><td><b>-130</b></td></tr>
<tr><td>Error (<code>Silicon &minus; Truth</code>, LSB)</td><td class="err-bad">+53</td><td class="err-ok">-5</td><td class="err-ok">+30</td><td class="err-ok">-7</td><td class="err-ok">+1</td><td class="err-ok">-21</td></tr>
</tbody>
</table>
<div class="spot-meta"><b>1-Vector:</b> <code>sig_RMS = 108.7 LSB</code>, <code>RMSE = 26.5 LSB</code>, <b>1-Vec ENOB = <code>+2.03 b</code></b> &nbsp;|&nbsp; <b>100-Vec Rolling Window:</b> <code>sig_RMS = 57.1 LSB</code>, <code>RMSE = 38.0 LSB</code>, <b>Window ENOB = <code>+0.59 b</code></b></div>
</div>
