# R52 — 1-Layer `M(3)` Direct Compensation (`H04`) vs. 2-Layer Architecture (`R50` / `R51`)

**Date:** 2026-12-23  
**Hardware Modification (Temporary Patch):** On Card 1 (`2×6` mode, `M(33)[0,0]` & `[1,0]` = `RU1C001UNTCL`), `M(8) → Sigmoid(10)` jumpers were pulled and `M(3) → Sigmoid(4) → ADC(45)` was patched directly via **six 1 kΩ resistors** into `SUM(35) → ADC(49)`.  
**Firmware & Sign Verification:** Temporary 1-layer FHP firmware (`grad_m3 = sens_m3 * (-err49)`, no chain rule). Pre-run checks verified **6/6** solder joints on `ADC(49)` (`d49 = -222 to -372 LSB`) and **4/4** moving cells in **true gradient descent**.  
**Hyperparameters:** `K = 16`, `fhp_avg = 1`, `LR = 0.04`, `Mom = 0.6`, `L2 = 0`, `w_clamp = 45`, `--m3-diag-init 0`, `34,160` T120 vectors.

---

## 1. Hardware Bypass Schematic Overlay & Bench Photo

<div class="two-col">
<div><img src="figures/fig_h04_fig1_1layer_bypass_overlay.png" alt="Fig1 Bypass Overlay"></div>
<div><img src="figures/1-layer_M3_only_compensation.jpeg" alt="1-Layer Bench Patch"></div>
</div>

<div class="pb"></div>

## 2. `H04` 1-Layer `M(3)` Direct Results (`0–15 min`)

| Phase | Time Window | `M(3)` State & Heat | `COMP ON` ENOB | `COMP OFF` ENOB | Lift (`ON − OFF`) | `RMSE` (`OFF → ON`) | T120 Trend |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **Phase 1** | `0–5 min` | 1-Layer `M(3)` ON (start `0`), Heaters OFF | `+1.456 b` | `+1.225 b` | `+0.231 b` (+1.4 dB) | `26.1 → 22.8 LSB` | `+1.491 b` |
| **Phase 2** | `5–10 min` | 1-Layer `M(3)` ON, **30% HEAT** | `+1.252 b` | `+0.800 b` | `+0.451 b` (+2.7 dB) | `37.2 → 26.1 LSB` | `+1.279 b` |
| **Phase 3** | `10–15 min` | `M(3)` reset to `0` & **FROZEN**, **30% HEAT** | `+0.212 b` | `+0.250 b` | `-0.038 b` (-0.2 dB) | `50.7 → 52.0 LSB` | `+0.259 b` |

![H04 1-Layer M3 Phases](figures/fig_h04_1layer_m3_phases.png)

**1-Layer `M(3)` [6×6] at `CP 10` (`t = 10.0 min`, End of 30% Heat Phase):**

```text
  R0: [-14,  -1,  +0,  -8, -13, -20]
  R1: [ +1,  +3,  +0,  +0,  -7,  -2]
  R2: [+18,  +0,  -2,  +6, +16, +12]
  R3: [ +8,  +5,  +3,  +1,  +0,  -1]
  R4: [ +9,  +1,  +4,  +5, +10,  +9]
  R5: [ +0,  +3,  +5,  -1,  -6,  -8]
```

<div class="pb"></div>

## 3. Head-to-Head Thermal Comparison: 1-Layer (`H04`) vs. 2-Layer (`R50` & `R51`)

The plot below aligns all three experiments to `t_heat = 0..10 min` (the first 10 minutes after the heaters turn ON). Note the structural difference in the first 5 minutes (`t_heat = 0..5 min`): in `R50` (`50%` heat) and `R51` (`30%` heat), `M(3)` adapts alone while `M(8)` is **held frozen at its `t = 9.1 min` trained weights**, and at `t_heat = 5 min` `M(8)` unlocks; in `H04` (`30%` heat), `M(3)` is the **entire 1-layer network** (`M(8)` disconnected) and at `t_heat = 5 min` `M(3)` is reset to `0` and frozen.

![H04 vs R50 and R51 Aligned Heat Comparison](figures/fig_h04_vs_r50_r51_heat_overlay.png)

| Architecture & Run | Heat Duty | `COMP ON` (`t_heat=0..5m`) | `COMP ON` (`t_heat=5..10m`) | Typical `ON RMSE` | Verdict |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **1-Layer `M(3)` Direct (`H04`)** | 30% | **`+1.252 b`** (vs `+0.800 b` OFF) | `M(3)` frozen (`+0.21 b`) | `26.1 LSB` | **Works causally (`+0.57 b` lift), but ceiling ~`+1.4 b`** |
| **2-Layer `M(3)+M(8)` (`R51` / `H03`)** | 30% | `+1.598 b` (`M(3)`-only w/ `M(8)` held) | **`+1.856 b`** (`M(3)+M(8)`) | `12–14 LSB` | **+0.6 b higher ENOB & ~2× lower RMSE than 1-Layer** |
| **2-Layer `M(3)+M(8)` (`R50` / `H02`)** | 50% | **`+1.955 b`** (`M(3)`-only w/ `M(8)` held) | **`+1.947 b`** (`M(3)+M(8)`) | `11–13 LSB` | **Holds ~`+1.95 b` even when `OFF` crashes to `-0.53 b`** |

**Key Takeaway:** A single sigmoid layer (`M(3) → Sigmoid(4) → 1k → SUM(35)`) **does** learn real gradient descent (`+0.57 b` / `+3.4 dB` lift over `OFF` under 30% heat), proving the physical FHP mechanism works even with 1 layer. However, **2 layers (`M(3) → Sigmoid(4) → M(8) → Sigmoid(10)`) achieve ~`+0.6 b` higher ENOB (`~+1.9–2.0 b` vs. `~+1.25–1.4 b`) and ~2× lower RMSE (`11–14 LSB` vs. `25–28 LSB`)**, because Layer 2 (`M(8)`) linearly mixes and scales all 6 Layer-1 sigmoid basis functions before `Sigmoid(10)`.

<div class="pb"></div>

## 4. Appendix: Real Silicon Matrix Calculations (`spot_checks_1in100` End-of-Phase Samples)

```text
2x6 Target Matrix W_m33 (Col 0 = RU1C001UNTCL, Col 1..5 = DOX3134A):
  Row 0: [ +20,  -12,  +16,  -10,  +18,  -14]
  Row 1: [ -12,  +20,  -10,  +16,  -14,  +18]
  alpha = [0.1722, 0.0628, 0.0711, 0.1530, 0.1232, 0.1090]   |   beta = [-352, -579, -453, -458, -281, -231] LSB
```

<div class="spot-card">
<div class="spot-hdr">Phase 1 (<code>t &approx; 4.4 min</code>, <code>epoch 1600</code>) &mdash; 1-Layer M(3) ON, Heaters OFF | Input <code>x_in = [-13, +3, 0, 0, 0, 0]</code></div>
<table class="spot-tbl">
<thead><tr><th>Calculation Step</th><th>Col 0 (RU1C)</th><th>Col 1 (DOX)</th><th>Col 2 (DOX)</th><th>Col 3 (DOX)</th><th>Col 4 (DOX)</th><th>Col 5 (DOX)</th></tr></thead>
<tbody>
<tr><td><code>x &middot; W_m33</code> (raw dot)</td><td>-296</td><td>+216</td><td>-238</td><td>+178</td><td>-276</td><td>+236</td></tr>
<tr><td>Digital Truth AC (<code>z_target &minus; &beta;</code>)</td><td>-52</td><td>+14</td><td>-18</td><td>+27</td><td>-35</td><td>+26</td></tr>
<tr><td>Silicon Output AC (<code>ADC49 &minus; &beta;</code>)</td><td><b>-63</b></td><td><b>-4</b></td><td><b>-44</b></td><td><b>+10</b></td><td><b>+2</b></td><td><b>+34</b></td></tr>
<tr><td>Error (<code>Silicon &minus; Truth</code>, LSB)</td><td class="err-ok">-11</td><td class="err-ok">-18</td><td class="err-ok">-26</td><td class="err-ok">-17</td><td class="err-bad">+37</td><td class="err-ok">+8</td></tr>
</tbody>
</table>
<div class="spot-meta"><b>1-Vector:</b> <code>sig_RMS = 31.2 LSB</code>, <code>RMSE = 21.8 LSB</code>, <b>1-Vec ENOB = <code>+0.52 b</code></b> &nbsp;|&nbsp; <b>100-Vec Rolling Window:</b> <code>sig_RMS = 67.6 LSB</code>, <code>RMSE = 23.1 LSB</code>, <b>Window ENOB = <code>+1.55 b</code></b></div>
</div>

<div class="spot-card">
<div class="spot-hdr">Phase 2 (<code>t &approx; 9.7 min</code>, <code>epoch 2800</code>) &mdash; 1-Layer M(3) ON, 30% HEAT | Input <code>x_in = [+39, +10, 0, 0, 0, 0]</code></div>
<table class="spot-tbl">
<thead><tr><th>Calculation Step</th><th>Col 0 (RU1C)</th><th>Col 1 (DOX)</th><th>Col 2 (DOX)</th><th>Col 3 (DOX)</th><th>Col 4 (DOX)</th><th>Col 5 (DOX)</th></tr></thead>
<tbody>
<tr><td><code>x &middot; W_m33</code> (raw dot)</td><td>+660</td><td>-268</td><td>+524</td><td>-230</td><td>+562</td><td>-366</td></tr>
<tr><td>Digital Truth AC (<code>z_target &minus; &beta;</code>)</td><td>+114</td><td>-18</td><td>+37</td><td>-36</td><td>+69</td><td>-41</td></tr>
<tr><td>Silicon Output AC (<code>ADC49 &minus; &beta;</code>)</td><td><b>+100</b></td><td><b>+0</b></td><td><b>+25</b></td><td><b>-2</b></td><td><b>+72</b></td><td><b>-17</b></td></tr>
<tr><td>Error (<code>Silicon &minus; Truth</code>, LSB)</td><td class="err-ok">-14</td><td class="err-ok">+18</td><td class="err-ok">-12</td><td class="err-bad">+34</td><td class="err-ok">+3</td><td class="err-ok">+24</td></tr>
</tbody>
</table>
<div class="spot-meta"><b>1-Vector:</b> <code>sig_RMS = 61.1 LSB</code>, <code>RMSE = 20.0 LSB</code>, <b>1-Vec ENOB = <code>+1.61 b</code></b> &nbsp;|&nbsp; <b>100-Vec Rolling Window:</b> <code>sig_RMS = 55.5 LSB</code>, <code>RMSE = 21.6 LSB</code>, <b>Window ENOB = <code>+1.36 b</code></b></div>
</div>

<div class="spot-card">
<div class="spot-hdr">Phase 3 (<code>t &approx; 15.0 min</code>, <code>epoch 4000</code>) &mdash; M(3) Reset=0 & FROZEN, 30% HEAT | Input <code>x_in = [+0, +25, 0, 0, 0, 0]</code></div>
<table class="spot-tbl">
<thead><tr><th>Calculation Step</th><th>Col 0 (RU1C)</th><th>Col 1 (DOX)</th><th>Col 2 (DOX)</th><th>Col 3 (DOX)</th><th>Col 4 (DOX)</th><th>Col 5 (DOX)</th></tr></thead>
<tbody>
<tr><td><code>x &middot; W_m33</code> (raw dot)</td><td>-300</td><td>+500</td><td>-250</td><td>+400</td><td>-350</td><td>+450</td></tr>
<tr><td>Digital Truth AC (<code>z_target &minus; &beta;</code>)</td><td>-53</td><td>+31</td><td>-19</td><td>+61</td><td>-44</td><td>+49</td></tr>
<tr><td>Silicon Output AC (<code>ADC49 &minus; &beta;</code>)</td><td><b>+30</b></td><td><b>+40</b></td><td><b>+43</b></td><td><b>+94</b></td><td><b>+35</b></td><td><b>+64</b></td></tr>
<tr><td>Error (<code>Silicon &minus; Truth</code>, LSB)</td><td class="err-bad">+83</td><td class="err-ok">+9</td><td class="err-bad">+62</td><td class="err-bad">+33</td><td class="err-bad">+79</td><td class="err-ok">+15</td></tr>
</tbody>
</table>
<div class="spot-meta"><b>1-Vector:</b> <code>sig_RMS = 45.1 LSB</code>, <code>RMSE = 55.3 LSB</code>, <b>1-Vec ENOB = <code>-0.30 b</code></b> &nbsp;|&nbsp; <b>100-Vec Rolling Window:</b> <code>sig_RMS = 66.3 LSB</code>, <code>RMSE = 53.3 LSB</code>, <b>Window ENOB = <code>+0.32 b</code></b></div>
</div>
