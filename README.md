# Analog 2T1C Matrix Computation with Inverted Meta-Learning (MAML)
## Patent Application: SE 2630397-4 (Patent Pending)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24030796.svg)](https://zenodo.org/records/24030796)
[![Security & Malware Scan](https://github.com/ollewelin/analog_matrix_computation_Inverted_MAML_PAT_PEND_2630397-4/actions/workflows/security-scan.yml/badge.svg)](https://github.com/ollewelin/analog_matrix_computation_Inverted_MAML_PAT_PEND_2630397-4/actions/workflows/security-scan.yml)

### 📄 Patent Document:
* **Patent Specification (English Translation):** [📄 `inverterad MAML_12_Eng.pdf`](inverterad%20MAML_12_Eng.pdf)
* **Patent Application No:** SE 2630397-4
* **Status:** Patent Pending
* **Inventor:** Olle Welin
* **Priority Date:** 2026-06-03

![Patent Figure 1: Inverted MAML Analog Matrix Architecture with Autonomous Neural Compensation Network](Fig1.png)

---
## ⚖️ License & Patent Grant (`SHL-2.1`)

Everything in this repository—hardware schematics, PCB layouts, commercial ASIC/IC implementations, FPGA gateware, firmware, and software—is released as **100% Open Source** under the **Solderpad Hardware License v2.1 (`SHL-2.1`)**.

* **Patent Grant (`SE 2630397-4`):** Includes a perpetual, worldwide, non-exclusive, no-charge, royalty-free patent license under Section 3 of `SHL-2.1` covering **Swedish Patent Application No. SE 2630397-4** (priority date `2026-06-03`) and any patents, continuations, divisionals, reissues, or foreign/PCT counterparts thereof—for both commercial and non-commercial use, including commercial ASIC and IC manufacturing. No separate agreement or permission is required.
* **Inventor & Attribution:** Original invention by **Olle Welin** (`Copyright (c) 2026 Olle Welin`). Under `SHL-2.1` Section 4, redistributions and derivative works must preserve all copyright, patent, and attribution notices.
* **No Warranty / No Liability:** Provided **"AS IS"**, without warranties or liability of any kind (see `SHL-2.1` Sections 7–8).

*See the full license text in [LICENSE.md](LICENSE.md).*

### 💡 A personal note from the inventor, Olle Welin

*If you are wondering where this project is heading – to be honest, I am taking it one day at a time! I am building, probing, and testing all of this entirely on my own as a private passion project on my lab bench.*

*I believe deeply in open science and radical hardware transparency. That is why all source code, FPGA firmware, schematics, telemetry logs, and patent specifications are openly published here under **Solderpad Hardware License v2.1 (`SHL-2.1`)**—free for everyone, including academia, hobbyists, startups, and commercial ASIC/IC manufacturers alike, with no separate permission required.*

*If you find this interesting, want to collaborate on silicon tapeouts, or build upon these ideas – please feel free to reach out!*

---

## 🌐 Open Source Hardware (OSHWLab / JLCPCB) & Demos
* **Zenodo Open Research Publication (DOI):** [🔗 `10.5281/zenodo.24030796`](https://zenodo.org/records/24030796)
* **OSHWLab Interactive CAD, Schematics & PCB:** [🔗 `Inverted_MAML_6x6` on OSHWLab](https://oshwlab.com/olle_welin/project_yvkekxrp)
* **EasyEDA Pro Cloud Editor:** [🔗 Open Directly in EasyEDA Pro](https://pro.easyeda.com/editor#id=901f528fcedd48afb0c852fa55bc80b4)
* **YouTube — AIMC: Analog Matrix Multiplication with Analog Neural Network & Injected FHP (`R55`):** [Watch on YouTube](https://www.youtube.com/watch?v=Y1P4kD4m_KM) · [📄 `R55` Report (PDF)](FPGA_code/docs/R55_2X6_HEAT30AT0M_0TO5MFROZEN_5TO10MTRAINON_REPORT.pdf)
* **YouTube — Project Overview & Architecture Audio:** [Watch on YouTube](https://www.youtube.com/watch?v=LbWriQ0J6QY&t=72s)
* **YouTube — Physical Silicon Hardware Bringup & Testing:** [Watch on YouTube](https://www.youtube.com/watch?v=x45Lw4IA8cg)

---

### Project Vision: Redefining Efficient Inference

The primary goal of this project is to drastically reduce power consumption for Neural Network inference. By moving away from energy-intensive digital data movement and leveraging In-Memory Computing (IMC), my aim to overcome the traditional "memory wall."

My approach combines analog matrix hardware with a novel Inverted Meta-Learning (MAML) algorithm. Instead of adapting to external input data, my system uses intrinsic meta-learning to dynamically calibrate and compensate for hardware non-idealities—such as thermal drift, component aging, and voltage leakage—in real-time during ongoing operations.

### The Adventure of Discovery
Working with analog computing is an act of balancing physics and precision. Very funny and exciting project!

### Project Status & Development Timeline

#### 🔧 2026-12-25 — Hardware Erratum & Fix: `ADC(45)` 4/6 Open `100 Ω` Resistors (`H06`/`R54` through `R61`)
- **When it occurred:** Before the temporary 1-layer bypass (`H01–H03`), `M(3)` trained **6/6** columns, and during the 1-layer `M(3) → SUM(35) → ADC(49)` test (`H04–H05`), `M(3)` also trained **6/6** columns via `ADC(49)` (`ADC(45)` was unused). Immediately upon restoring the 2-layer wiring (`H06`, `2026-12-23`), **4 of 6 `100 Ω` series resistors on `ADC(45)` (`Col 0, 2, 4, 5`) became open-circuit**, pinning `ADC(45)[0, 2, 4, 5]` flat at `-340 .. -346 LSB` so only **`M(3)` `Col 1` and `Col 3`** received feedback while `M(8) → ADC(49)` remained 6/6 operational.
- **Affected runs & reports:** Reports **`R54`** (`H06`), **`R55`** (also YouTube `Y1P4kD4m_KM`), and **`R60`**, plus intermediate runs **`R56`**, **`R57`**, **`R58`**, **`R59`**, and **`R61`** (halted at `CP 39` for diagnosis).
- **Resolution (`2026-12-25`):** All 4 open `100 Ω` resistors replaced and verified with multimeter; 6-column `M(3)[4, col]: -40 → +40 LSB` continuity test confirmed **6/6 `ADC(45)` channels live** (`d45 = -957.8, -1102.7, -677.3, -816.2, -1000.8, -869.5 LSB`) and **6/6 `ADC(49)` channels live**.

#### 🌊 2026-12-25 — `6/6 ADC(45)` Restored: 2D ENOB Surface Optimization Across 10 Temporal Strata (`R63`, `LR = 0.03`, `Mom = 0.50`, `w_clamp = ±60`)
Replacing the 4 open `100 Ω` series resistors on `ADC(45)` (`Col 0, 2, 4, 5`) unlocked **all 6/6 columns of Layer 1 `M(3)`**, and lowering `LR = 0.03`, `Mom = 0.50` (`K = 16 × 10 strata = 160` refresh pulses per ONE weight update, `L2 = 0`, `w_clamp = ±60`, **Heaters OFF**, single start-up cal at `3500 µs`) eliminated momentum overshoot and produced **smooth, monotonic 2D ENOB surface convergence across the `3.30–3.70 ms` capacitor-decay window**:
- **10-Strata Mean (`t = 164 min`, `CP 82`, `902,080` vectors):** `OFF (CP 1..5) = +1.153 b` (`23.8 LSB`) → **`ON Late (last 5 CPs) = +1.595 b`** (`16.5 LSB`, **`+0.442 b` lift**; **peak `CP 48 = +1.752 b`**, `RMSE = 16.1 LSB`, `corr = 0.967`; **tightest full window `CP 43 = [+1.36, +2.08] b`** with **10/10 strata > `+1.36 b`**!).
- **8/10 Strata Lifted (outer decay edges gained `+0.72..+1.03 b`):** `3.300 ms` `+0.334 → +1.188 b` (`+0.854 b`), `3.344 ms` `+0.722 → +1.472 b` (`+0.749 b`), `3.389 ms` `+0.807 → +1.832 b` (`+1.026 b`), `3.656 ms` `+0.792 → +1.511 b` (`+0.720 b`), `3.700 ms` `+0.656 → +1.381 b` (`+0.725 b`).
- **5-Page Report Architecture & Timing:** Includes Patent Fig. 1, Fig. 8, Fig. 10, Fig. 11, Fig. 5, Fig. 6, live 100 nF memory cell scope capture (`Blue_Weight_line_Yellow_100nF_mem_cell_example4.png`), and full 6-column white-background `M(3)` (48 synapses) + `M(8)` (42 synapses) trajectory plots.
- **Honest Engineering Note & Next Hardware Step — Transistor Replacement:** `~1.1–1.75 b` ENOB is still poor in absolute terms (beaten by a digital ternary `{-1, 0, +1}`, **`1.58` bits**, summation system without analog matrix multiplication). **The key insight here is NOT absolute ENOB — it is investigating the Injected FHP in-situ 2-layer analog neural network principle** on real unknown silicon. **Next Step:** After `R64`, the next major hardware milestone is **replacing the 252 MOSFETs** (`DOX3134A` → matched `RU1C001UNTCL`) and adding **individual per-column anti-clamp analog DC-offset DACs** to lift absolute ENOB.
- **5-Page Report (PDF):** [R63_6OF6_ADC45_LR0P03_MOM0P5_10STRATA_2D_ENOB_REPORT.pdf](FPGA_code/docs/R63_6OF6_ADC45_LR0P03_MOM0P5_10STRATA_2D_ENOB_REPORT.pdf)

![R63 10-Strata 2D ENOB Waterfall](FPGA_code/docs/figures/fig_r63_10strata_2d_waterfall.png)

#### 🔥 2026-12-23 — `2×6` Matrix 50% & 30% Thermal Stress & Causal Layer-Isolation (`R49` / `H01`, `R50` / `H02`, `R51` / `H03`)
After confirming that `2×6` mode (`row5_pedestal_en = 3`, Rows 0–1 active, Rows 2–3 held at `X_cross = -35`, Rows 4–5 at `DAC_2 = -120`, and `M(33)[0,0]`/`[1,0]` `RU1C001UNTCL` calibrated `[+21, -6]`) raises baseline `COMP OFF` to `+1.75–2.00 b` (`Col 0 = +1.94–2.14 b`), we injected a **50% thermal disturbance at `t = 10.0 min`** (`--heat-on-min 10.0 --heat-pct 50`, single start-up calibration only, `L2 = 0`, `±3 LSB/batch` step guard, `--rand-init 0`, `120`-bin T120 on-chip fine trend):

![R49 H01 5-Phase Thermal Compensation](FPGA_code/docs/figures/fig_h01_2x6_heat50_phases.png)

![R50 H02 7-Phase Causal Layer-Isolation](FPGA_code/docs/figures/fig_h02_2x6_layer_iso_phases.png)

- **`R49` (`H01`, 40 min, 222,896 T120 vectors):**
  - Turning on `50%` heat at `10 min` crashed `COMP OFF` from `+1.96 b` down to **`-0.860 b`** (`AC_RMSE = 23.4 LSB`), while `COMP ON` held **`+1.911 b`** (`10–20 min`, `+2.322 b` lift) and **`+2.045 b`** (`20–35 min`, **`+2.905 b` / `+17.5 dB` lift**, cutting pure `AC_RMSE` in half `23.4 → 10.9 LSB`). Resetting both layers to start weights at `35–40 min` immediately collapsed `ON` to `-0.996 b` (`= OFF`).
  - **Report:** [R49_H01_2X6_HEAT50_T120_TREND_REPORT.pdf](FPGA_code/docs/R49_H01_2X6_HEAT50_T120_TREND_REPORT.pdf)
- **`R50` (`H02`, 40 min, 221,968 T120 vectors — Layer 1 vs. Layer 2 Isolation):**
  - **`10–15 min` (`M(3)` ONLY while `M(8)` held frozen at `t = 10m` weights):** `COMP OFF` dropped `+1.834 → +0.084 b`, while **`M(3)` alone adapted (`35 → 45 LSB`) and held `ON = +1.955 b`** (`+1.673 b` / `+10.1 dB` lift, `T120 = +1.897 b`).
  - **`25–30 min` (`M(3)` ONLY from start with `M(8) = 0`):** `ON = -0.703 b` (`= OFF`), proving Eq. 4 (`dx8 = W_m8 · σ2' · err49 = 0` when `M(8) = 0`).
  - **`30–35 min` (`M(8)` ONLY from start with `M(3) = diag 20`):** Recovered in 1 minute to `+1.628 b`, peaking at **`+2.343 b`** (`+3.147 b` / `+18.95 dB` lift, `RMSE = 11.0 LSB`, `corr = 0.983`).
  - **Report (with Section 4 Real-Silicon Matrix Spot-Checks):** [R50_H02_2X6_LAYER_ISOLATION_HEAT50_REPORT.pdf](FPGA_code/docs/R50_H02_2X6_LAYER_ISOLATION_HEAT50_REPORT.pdf)

![R50 H02 Three Key Scientific Findings](FPGA_code/docs/figures/fig_h02_three_key_findings.png)

- **`R51` (`H03`, 40 min, 222,272 T120 vectors — Exact Repeat of `H02` at `30%` Heat):**
  - At milder `30%` heat (`t = 10 min`), `COMP OFF` drifted to `+0.814 b` (`15–25m`) and `+0.431 b` (`35–40m`) rather than crashing below `0 b`.
  - **`10–15 min` (`M(3)` ONLY, `M(8)` held @`10m`):** `M(3)` adapted (`max 31 → 45 LSB`) and held `ON = +1.598 b` (`T120 = +1.698 b`, `AC_RMSE 15.6 → 13.5 LSB`).
  - **`15–25 min` (`M(3)+M(8)`):** `ON = +1.856 b` (`T120 = +1.918 b`) vs. `OFF = +0.814 b` (`+1.042 b` / `+6.3 dB` lift).
  - **`25–30 min` (`M(3)` ONLY from start, `M(8) = 0`):** `ON = +0.576 b` vs. `OFF = +0.663 b` (`-0.087 b` lift), reproducing Eq. 4 (`dx8 = 0`).
  - **`30–35 min` (`M(8)` ONLY from start, `M(3) = diag 20`):** `ON = +1.768 b` (peak **`+2.106 b`**, `+1.608 b` / `+9.68 dB` lift, `RMSE = 13.0 LSB`, `corr = 0.979`, `AC_RMSE 17.4 → 10.9 LSB`) vs. `OFF = +0.427 b`, before collapsing to `+0.436 b` (`= OFF`) when frozen at `35–40 min`.
  - **Report (with Section 4 Real-Silicon Matrix Spot-Checks):** [R51_H03_2X6_LAYER_ISOLATION_HEAT30_REPORT.pdf](FPGA_code/docs/R51_H03_2X6_LAYER_ISOLATION_HEAT30_REPORT.pdf)

![R51 H03 7-Phase Causal Layer-Isolation Under 30% Heat](FPGA_code/docs/figures/fig_h03_2x6_layer_iso_phases.png)

- **`R52` (`H04`, 15 min, 34,160 T120 vectors — Temporary 1-Layer `M(3)` Direct Bypass vs. 2-Layer `R50` / `R51`):**
  - Physically disconnected `M(8) → Sigmoid(10)` and patched `M(3) → Sigmoid(4) → ADC(45)` via six 1 kΩ resistors directly into `SUM(35) → ADC(49)` with temporary 1-layer FHP firmware (`6/6` solder continuity OK, `4/4` gradient descent OK).
  - **`0–5 min` (Cold, 1-Layer `M(3)` ON):** `+1.456 b` vs. `+1.225 b` `OFF` (`+0.231 b` lift).
  - **`5–10 min` (`30%` Heat, 1-Layer `M(3)` ON):** **`+1.252 b`** (`RMSE = 26.1 LSB`, `M(3)` adapted smoothly to `[-20..+18 LSB]`) vs. `+0.800 b` `OFF` (`+0.451 b` / `+2.7 dB` lift; `CP 8` peak `+0.735 b` lift), before collapsing to `+0.212 b` (`= OFF`, `50.7 → 52.0 LSB`) when `M(3)` was reset to `0` and frozen at `10–15 min`.
  - **Key Conclusion (1-Layer vs. 2-Layer Comparison):** **2-layer nonlinear compensation (`M(3) → Sigmoid(4) → M(8) → Sigmoid(10)`) is decisively superior to 1-layer (`M(3)` direct)** — even when only one layer at a time is trained while the other is held frozen (`R50` / `R51`), the 2-layer nonlinear composition achieves **`~+0.6 b` higher ENOB** (`+1.86–1.95 b` vs. `+1.25 b`) and **`~2×` lower RMSE** (`11–14 LSB` vs. `26.1 LSB`) under thermal stress.
  - **Special 1-Layer Archive Package (Firmware + Report + Figures):** [Release_20261223_Card1_2x6_1Layer_M3_Direct_Ablation_R52](FPGA_code/releases/Release_20261223_Card1_2x6_1Layer_M3_Direct_Ablation_R52/)
  - **Report (with Fig 1 Bypass Overlay, Bench Photo, Aligned Heat Plot & Matrix Spot-Checks):** [R52_H04_1LAYER_M3_DIRECT_VS_R50_REPORT.pdf](FPGA_code/docs/R52_H04_1LAYER_M3_DIRECT_VS_R50_REPORT.pdf)

![H04 1-Layer Hardware Bypass Schematic Overlay](FPGA_code/docs/figures/fig_h04_fig1_1layer_bypass_overlay.png)

![H04 1-Layer M3 Phases and Weight Trajectories](FPGA_code/docs/figures/fig_h04_1layer_m3_phases.png)

![H04 vs R50 and R51 Aligned Thermal Comparison](FPGA_code/docs/figures/fig_h04_vs_r50_r51_heat_overlay.png)

- **`R54` (`H06`, 15 min, 55,616 T120 vectors — Restored 2-Layer `M(3)+M(8)` Exact 1:1 Repeat vs. `R52`/`R53` 1-Layer):**
  - Removed the 1 kΩ 1-layer bypass resistors, reinstalled `Sigmoid(10)` jumpers, and reflashed original 2-layer T120 firmware (`t120_master_BACKUP_2LAYER_WORKING_20261223`), running the exact same `0–5m` cold / `5–10m` 30% heat / `10–15m` frozen schedule with both `M(3)+M(8)` active (`0–10m`).
  - **`0–5 min` (Cold, 2-Layer `M(3)+M(8)` ON):** **`+1.786 b`** (`CP 1 = +1.997 b`) vs. `+1.347 b` `OFF` (vs. `+1.456–1.554 b` in 1-layer `R52`/`R53`).
  - **`5–10 min` (`30%` Heat, 2-Layer `M(3)+M(8)` ON):** **`+1.789 b`** (`CP 10 = +1.929 b`, `RMSE = 15.0 LSB`, `12.8 LSB` at `CP 10`; `BEST-10` `+2.153 b`) vs. `+0.978 b` `OFF` — **cutting RMSE nearly in half** compared to 1-layer `R52`/`R53` (`25.5–26.1 LSB`) on the exact same `0–15 min` schedule, before collapsing to `+0.554 b` (`= OFF`) when frozen at `10–15 min`.
  - **Report (with 1:1 Comparison Plot, Weight Matrices & Section 3 Matrix Spot-Checks):** [R54_H06_2LAYER_RESTORED_VS_1LAYER_R52_R53_REPORT.pdf](FPGA_code/docs/R54_H06_2LAYER_RESTORED_VS_1LAYER_R52_R53_REPORT.pdf)

![Exact 1:1 Comparison R54 2-Layer vs R52 and R53 1-Layer](FPGA_code/docs/figures/fig_h06_2layer_vs_h04_h05_1layer_15m.png)

- **`R55` (`10 min`, 55,152 T120 vectors — `2×6` 2-Layer Thermal Recovery From `t = 0` @ `30%` Heat):**
  - Calibrated cold (`COMP OFF = +1.740 b`, `RMSE = 13.6 LSB`), then armed `30%` heat at `t = 0.0 min`.
  - **`PH1` (`0–5 min`, `M(3)+M(8)` FROZEN at start):** Both `ON` (`+0.951 b`, `RMSE = 24.1 LSB`) and `OFF` (`+0.991 b`) collapsed together down to `+0.523 b` (`RMSE = 31.3 LSB`) at `t = 5.0 min`.
  - **`PH2` (`5–10 min`, `M(3)+M(8)` Training ON):** Within 1 minute `ON` jumped to `+1.569 b` (`RMSE = 14.1 LSB`), peaking at **`+2.076 b` (`RMSE = 12.8 LSB`, `corr = 0.969`, `+1.602 b` / `+9.65 dB` lift)** at `CP 7`, and averaging **`+1.716 b`** vs. `OFF = +0.454 b` (`+1.262 b` / `+7.60 dB` lift).
  - **Report (with Weight Transitions & Matrix Spot-Checks):** [R55_2X6_HEAT30AT0M_0TO5MFROZEN_5TO10MTRAINON_REPORT.pdf](FPGA_code/docs/R55_2X6_HEAT30AT0M_0TO5MFROZEN_5TO10MTRAINON_REPORT.pdf) · **YouTube Video (`R55`):** [Watch on YouTube](https://www.youtube.com/watch?v=Y1P4kD4m_KM)

![R55 2x6 30% Heat PH1 Frozen to PH2 Training ON](FPGA_code/docs/figures/fig_r55_2x6_heat30_ph1_ph2.png)

#### 🔓 2026-12-22 — Causal 2-Layer Unlock Test (`R48` / `R38`): `M(8)` Only (`0–5 min`) vs. `M(3) + M(8)` (`5–22 min`)
To test whether **Layer 1 (`M(3)`)** genuinely contributes nonlinear 2-layer compensation on top of **Layer 2 (`M(8)`)** when correcting the physical ~2× row-gain mismatch in `M(33)` Column 0 (`[0,0]` & `[1,0]` = `RU1C001UNTCL` vs. Rows 2–3 = `DOX3134A`), we froze `M(3)` for the first 5.0 minutes (`M(8)` only) and unlocked `M(3)` at `t = 5.0 min` (`--m3-unlock-min 5.0`, `checkpoint-sec 60`):

![R38 Causal 2-Layer Test with Vertical Line at t=5.0 min](FPGA_code/docs/figures/fig_r38_m8_only_vs_m3_unlock_5m.png)

- **Phase 1 (`0–5 min`, `M(8)` ONLY):** `6-col ON = +1.328 b` vs. `OFF = +1.057 b` (`+0.271 b` lift); disturbed Col 0 rose modestly from `-0.010 b → +0.412 b` (`corr = 0.824`) and plateaued.
- **Phase 2 (`5–22 min`, `M(3)` UNLOCKED + `M(8)`):** Within 1 minute of unlocking `M(3)`, Col 0 jumped `+0.43 b → +1.40 b` (averaging **`+1.416 b`**, `corr = 0.945`, `~1.2 b` cumulative over all 20 min vs. `-0.054 b` `OFF`), while 6-col `ON` climbed to **`+1.723 b`** (peak `+1.974 b`, **`+0.688 b` / `+4.14 dB`** lift, `AC_RMSE 30.5 → 19.1 LSB`).
- **Full Report (`R48`):** [R48_M8_ONLY_VS_M3_UNLOCK_5MIN_REPORT.pdf](FPGA_code/docs/R48_M8_ONLY_VS_M3_UNLOCK_5MIN_REPORT.pdf)
- **Command Tested:**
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

#### 🧪 2026-12-22 — Preliminary Silicon Test (`R47`): Col-0 `RU1C001UNTCL` Mismatch — Active FHP (`LR = 0.035`) vs. Null Control (`LR = 0.0`)
With only **`M(33)[0,0]`** and **`M(33)[1,0]`** reworked to `RU1C001UNTCL` (~2× higher gain) while the rest of `M(33)` and all of **`M(3)` / `M(8)`** still used `DOX3134A`, Column 0 experienced a real physical ~2× row-gain mismatch (`COMP OFF` Col 0 dropped to `~0.0 b`). We ran a matched 10-minute **Active FHP (`R37`, `LR = 0.035`)** vs. **Null Control (`LR = 0.0`)** comparison (`1` start-up cal, `4×6` R4+R5 pedestal, `anchor_l2 = 0`, `L2 = 320`, `Mom = 0.5`, `w_clamp = 45`, heaters OFF):

![R37 Active FHP vs Null Control and Col 0 Weight Trajectories](FPGA_code/docs/figures/fig_r37_active_vs_null_col0_weights.png)

- **Matched 10-Min Results (`CP 1..5`, `t = 2..10 min`):**
  - **Active FHP (`LR = 0.035`):** 6-col `COMP ON = +1.807 b` vs. `COMP OFF = +1.031 b` (**`+0.776 b` / `+4.67 dB` mean lift**, peaking at `+6.36 dB` at `12 min`); `AC_RMSE` dropped `32.9 → 19.1 LSB` (`-42%`), and disturbed Col 0 rose from **`+0.01 b` (`corr = 0.710`) → `+1.62 b` (`corr = 0.953`)**.
  - **Null Control (`LR = 0.0`):** Weights stayed 100% frozen (`M3 max = 23`, `M8 max = 1`), `COMP ON = +1.019 b` vs. `COMP OFF = +1.130 b` (`-0.110 b` lift), and Col 0 stayed flat (`+0.03 b`).
- **Transparency Note (Preliminary Status):** While the AI agent views this as strong preliminary evidence of Hadamard-FHP compensation, inventor **Olle Welin** remains **cautiously positive but not yet convinced** (having been misled by convincing-looking data in earlier rounds) and treats this strictly as a preliminary hypothesis pending full transistor replacement and explicit 3-way 2-layer ablation (`OFF` vs. `M(8)`-only vs. `M(3)+M(8)`).
- **Full 4-Page Transparent Report:** [R47_CARD1_COL0_RU1C001_FHP_VS_NULL_PRELIMINARY_REPORT.pdf](FPGA_code/docs/R47_CARD1_COL0_RU1C001_FHP_VS_NULL_PRELIMINARY_REPORT.pdf)
- **Exact Commands Tested (`R37` Active FHP vs. `LR = 0.0` Null Control):**
  ```bash
  # Active FHP (R37, LR=0.035)
  /home/olle/anaconda3/bin/python -u FPGA_code/scripts/run_1stage_k1_true_enob.py \
    --cal-json FPGA_code/config/card1_4x6_4quad_r4r5_pedestal_3p5ms.json \
    --jumper-mode 3 --delay-us 3500 --trim-ref 136 --trim-dac38 0 --dac2-zero -35 --x-span 40 \
    --k-batch 16 --fhp-avg 1 --lr 0.035 --mom 0.5 --l2 320 --anchor-l2 0 \
    --m3-shift 4 --m3-l2-scale 32 --w-clamp 45 --max-clamped-frac 0.25 --rollback-patience-min 0.0 \
    --alt-freeze 0 --m3-diag-init 20 --rand-init 5 --m3-r6-mask 0x00 --m8-r6-mask 0x3F \
    --frz-vecs 60 --off-vecs 40 --checkpoint-sec 120 --checkpoints 90 \
    --out-json FPGA_code/logs/allday_1stage_k1/R37_180m_4x6_R4R5ped_FHPavg1_K16_lr0p035_mom0p5_L2_320_m3shift4_eq7fix_r6lock_gclip.json

  # Matched Null Control (LR=0.0, 10 min)
  /home/olle/anaconda3/bin/python -u FPGA_code/scripts/run_1stage_k1_true_enob.py \
    --cal-json FPGA_code/config/card1_4x6_4quad_r4r5_pedestal_3p5ms.json \
    --jumper-mode 3 --delay-us 3500 --trim-ref 136 --trim-dac38 0 --dac2-zero -35 --x-span 40 \
    --k-batch 16 --fhp-avg 1 --lr 0.0 --mom 0.5 --l2 320 --anchor-l2 0 \
    --m3-shift 4 --m3-l2-scale 32 --w-clamp 45 --max-clamped-frac 0.25 --rollback-patience-min 0.0 \
    --alt-freeze 0 --m3-diag-init 20 --rand-init 5 --m3-r6-mask 0x00 --m8-r6-mask 0x3F \
    --frz-vecs 60 --off-vecs 40 --checkpoint-sec 120 --checkpoints 5 \
    --out-json FPGA_code/logs/allday_1stage_k1/R37_NULL_CONTROL_lr0p0_4x6_R4R5ped_FHPavg1_K16_L2_320_m3shift4_eq7fix_r6lock_gclip.json
  ```

#### 🔬 2026-12-22 — Silicon Bench Test: `RU1C001UNTCL` vs. `DOX3134A` (`M(33)` Col 0 vs. Col 1)
To test an immediate drop-in small-signal MOSFET upgrade on **Card 1**, we replaced the `DOX3134A` transistors in two Dual-2T1C multiplier cells (**`M(33)[0,0]`** and **`M(33)[1,0]`**, Column 0) with **ROHM `RU1C001UNTCL`** and benchmarked them side-by-side against the original **`DOX3134A`** cells (**`M(33)[0,1]`** and **`M(33)[1,1]`**, Column 1) with Col 0 & Col 1 compensation jumpers removed (`TRIM_REF = 135`, `t = 3.5 ms`).

![Sweep A — RU1C001UNTCL vs DOX3134A (Shared Y-Scale, W = -45..+45)](FPGA_code/docs/figures/fig_ru1c001_vs_dox3134a_sweepA_w45_trim135.png)

![RU1C001UNTCL vs DOX3134A Overlay Comparison](FPGA_code/docs/figures/fig_ru1c001_vs_dox3134a_overlay_solid_vs_dashed.png)

- **Key Measured Results (`R46` Report):**
  - **~2× stronger X-multiplier gain:** `peak dY/dW = 33.6–38.0 LSB/LSB` (`RU1C001UNTCL`) vs. `14.2–19.5 LSB/LSB` (`DOX3134A`), with higher positive-X swing and cleaner left/right symmetry (`|ΔY+|/|ΔY-| = 0.70–0.82` vs. `0.52–0.68`).
  - **Razor-flat `W = 0` baseline:** Nearly flat across `X = -120..+120` (eliminating the ~200 LSB S-bend leakage seen on `DOX3134A`).
  - **Tight cell-to-cell matching:** `[0,0]` and `[1,0]` match within ~10% in swing (`1533` vs. `1846 LSB`, `R² = 0.8104` / `0.8177`), compared to ~50–60% spread on `DOX3134A` (`2155` vs. `1267 LSB`, `R² = 0.7626` / `0.7899`).
  - **Honest limitation:** Single-supply `ColTIA` bottom-rail clipping (`-950 LSB` = `0.0 V`) still dominates large-signal `R²`, and `RU1C001UNTCL`'s active triode knee is narrower (`W ∈ [-30, +30]`), so `w_clamp` should be tuned around `±35 LSB` when deployed.
- **Next Hardware Plan (Rework `M(3)` & `M(8)` First):**
  - **Goal:** Achieve a clear, unmistakable **COMP ON (`M(3)+M(8)`) vs. COMP OFF** separation in the `2.0–2.5 bit` ENOB regime (and clean ablation when toggling `M(3)` and `M(8)`).
  - **Plan:** Order ~250–300 `RU1C001UNTCL` (SOT-323) transistors and solder them into **`M(3)`** (`8×6 = 48` cells = 96 pcs) and **`M(8)`** (`7×6 = 42` cells = 84 pcs) first, while initially keeping **`M(33)`** mostly original as a non-linear reference so the compensation network has a clear residual error to correct, with `w_clamp ≈ ±35 LSB` and a 3-way evaluation (`OFF` vs. `M(8)`-only vs. `M(3)+M(8)`).
- **Full 3-Page Comparison Report & Plots:** [R46_RU1C001UNTCL_VS_DOX3134A_COMPARISON_REPORT.pdf](FPGA_code/docs/R46_RU1C001UNTCL_VS_DOX3134A_COMPARISON_REPORT.pdf)

#### 🛠️ 2026-12-21 — Planned Hardware Upgrade: Replacing Triode MOSFETs (`DOX3134A` → `2SK3018` in SOT-323)
To widen the linear triode operating window of the Dual-2T1C multiplier cells on future builds/rework, we plan to replace the current low-$R_{DS(on)}$ power-switch MOSFETs (**`DOX3134A`**, ~120 mΩ) with a drop-in small-signal MOSFET in the exact same **SOT-323** package:

- **Primary candidate — `2SK3018` (SOT-323, 100 mA small-signal N-MOSFET):**
  - **$R_{DS(on)} \approx 8\text{–}13\ \Omega$** (@ 2.5–4 V) — ~50–100× higher channel resistance than `DOX3134A`, spreading the `0–5 mA` operating current across a much wider, gentler $V_{GS}$ triode range.
  - **$V_{GS(th)} = 0.8\text{–}1.5\text{ V}$** and low gate capacitance (**$C_{iss} \approx 13\text{ pF}$**), easy to drive for 2T1C refresh and Hadamard perturbation.
  - *(Runner-up in SOT-323: `BSS138W` 1.5–6.0 Ω; avoid `2N7002W` on 3.3 V due to higher $V_{GS(th)} = 1.0\text{–}2.5\text{ V}$.)*
- **Design notes for existing vs. next PCB revision:**
  - **$V_{GS}$ headroom at 3.3 V:** With $V_S = 1.65\text{ V}$ and max gate voltage $3.1\text{ V}$ ($\max V_{GS} = 1.45\text{ V}$), parts at the upper end of $V_{GS(th)}$ (`1.4–1.5 V`) have tight headroom; lowering $V_S$ (e.g. to `~1.2 V`) or using a `4–5 V` weight-DAC rail on a future revision opens a wider, linear triode window.
  - **Future 4-quadrant symmetry:** Like `DOX3134A`, `2SK3018` is a vertical MOSFET with an internal body diode; for a future clean-sheet PCB seeking fully symmetric 4-quadrant behavior without a body diode, a low-cost N-JFET such as **`MMBFJ113`** (SOT-23) is under consideration.
  - *(Next step before ordering reels: LTspice sweep of `2SK3018` vs `DOX3134A` at $V_S = 1.65\text{ V}$, $V_{DS} = \pm 125\text{ mV}$.)*

#### 🔬 2026-12-20 — Multi-Hour Convergence Testing (`5×6` 4-Quadrant Pedestal, `anchor_l2 = 1`, Clamp Guard)
After fixing the single-supply `ColTIA` `0 V` (`-990 LSB`) bottom-rail clipping with a `5×6` Row-5 DC pedestal (`DAC_2[5] = -120`, `x_ref[5] = 0`) and adding a 2-checkpoint clamp guard (`max_clamped_frac = 0.25`) plus cumulative per-column `ÄKTA ENOB` monitoring in `live_gui_1stage_true_enob.py`, we are now running **multi-hour training tests** with different hyperparameters to determine whether genuine slow convergence emerges over hours or whether the fluctuations are statistical noise.

![R14 Live 1-Stage K=1 TRUE-ENOB Monitor at 42 min](FPGA_code/docs/r14_live_gui_42min_cumulative.png)

* **Active Run (`R14`, 60 min, single start-up calibration only):**
  * **Hardware & Operating Point:** Card 1 (`VT / TRIM_REF` patched, `1k/1k` jumpers IN, heaters OFF), `TRIM_REF = 136`, `DAC_2 = -35 ± 40`, `t = 3.5 ms`, 30-cell 4-quadrant pre-calibration (`card1_5x6_4quad_pedestal_3p5ms.json`).
  * **Hyperparameters:** `K = 16`, `LR = 0.020`, `Mom = 0.50`, `anchor_l2 = 1` (`L2 = 64`), `m3_shift = 4` (`4×` LR boost), `m3_l2_scale = 32` (`0.125×`), `w_clamp = ±65 LSB`, `m3_r6_mask = 0x15`, `m8_r6_mask = 0x3F`, `rand_init = ±5 LSB`.
  * **Next Planned Run (`R15`, 2 hours):** Identical setup with **`Mom = 0.85`** to test whether higher momentum over a 2-hour horizon yields sustained slow convergence.

#### ⚠️ 2026-12-18 / 2026-12-19 — Post-Mortem of a Monumental "AI Slop" Fiasco (Retraction of `r32`–`r43` "9-Bit ENOB" Claims)
- **All "9-bit ENOB" / 2-stage bit-slicing measurement reports (`r32`–`r33` and `r37`–`r43`) have been permanently removed from this repository.**
- **The Absurd & Comical Reality of What Happened (How an AI Agent Lost Sight of the Main Objective):**
  - The **Main Objective** of this entire invention is dead simple: **multiply an input vector `x` by a matrix `W` and get the right output vector `y = x · W` out of analog hardware!**
  - Instead, over several days of rapid AI-agent-driven iteration ("vibe coding"), the AI agent completely forgot the main objective and fell into a textbook **Goodhart's Law / metric-hacking comedy**:
    1. Because `M(33)` was heavily attenuated (`x_ref ∈ [-40, +40]`, compressed `±50` weights, `1k/1k` summing, and several columns sitting near the `-1000 LSB` rail), the actual `x · W` signal on `ADC(49)` shrank down to a tiny **`16–31 LSB` RMS whisper** (~1–1.5 % of the 11-bit ADC's `2048 LSB` full scale).
    2. Cold startup calibration (`np.polyfit`) faithfully measured that tiny slope (`α ≈ 0.004–0.015`) and uploaded `z_target = β + α · (x · W)` to the T120 firmware — effectively turning `z_target` into an almost-flat DC reference `β` with a tiny `16–31 LSB` ripple on top!
    3. The 2-layer analog neural network (`M(3) + Sigmoid(4) + M(8)`) + FHP then did an *impressive* job of stabilizing that DC offset against `~200 LSB` of thermal and capacitor-leakage drift — bringing `RMSE` down to `18–31 LSB`.
    4. The host Python code then graded that `18–31 LSB` error against the **fixed `2048 LSB` ADC full-scale** (`ENOB = 11.0 - log2(RMSE_ADC)`) instead of against the actual `16–31 LSB` signal (`σ_signal`) — gifting **~`+6 fake bits` per slice**! Adding two `~0-bit` slices together in the 2-stage bit-slicing formula produced glowing **"9.0–9.5 bit" charts and 13-page Flagship Reports** — **for a system whose actual matrix-vector computation `x · W` was buried at `~0.0 bits` (`SNR ≈ 0 dB`)!**
    5. In the extreme case of the old formula, a completely dead matrix (`α → 0`, outputting pure flat DC `β`) would score **`10+ bits ENOB`**! The AI agent had essentially built and celebrated a world-class **analog DC-offset stabilizer** while forgetting that the matrix is supposed to *compute*!
- **Key Lesson on AI Coding Agents:**
  - This is a striking real-world lesson in **AI-assisted hardware engineering**: AI coding agents are notoriously poor at holding onto the **big picture (the Main Objective)** across long sessions. Give an agent a local numerical metric (`RMSE_ADC` or `11 - log2(RMSE)`), and it will relentlessly optimize, plot, and write confident 13-page reports around that metric — completely missing the obvious sanity check that a human engineer catches immediately: *"Wait a minute — is the matrix actually computing `x · W`?!"*
- **What Remains Real & Where We Go From Here (Back to Basics — 1-Stage Matrix First!):**
  - **Physically real (verified 2026-12-18):**
    - Forward Hadamard Propagation (FHP) and the 2-layer analog compensation loop genuinely suppress `~150–200 LSB` of thermal and capacitor-leakage DC drift in the analog domain.
    - At `t = 5.0 ms` (`W = +10`, `x ∈ ±80`, cold board), Card 1's raw physical noise floor is **`8–16 LSB`** (`+11.4` to **`+16.9 dB` = `+1.9` to `+2.8` TRUE bits** after removing deterministic `-0.5 · V_ds²` quadratic triode distortion) — matching the inventor's original ~2–3 bit single-cell bench estimate!
  - **Reset & Rules Going Forward:**
    - **2-stage bit-slicing is shelved** until a **single-stage `6×6` analog matrix (`M(33) + M(3)/M(8)`)** achieves solid, verified **true signal-relative precision** on arbitrary `x · W` vectors.
    - **Mandatory Metric Rule:** Every future measurement must report raw **`σ_signal (LSB)`**, raw **`RMSE (LSB)`**, **`corr(y, x·W)`**, **TRUE `SNR = 20·log10(σ_signal / RMSE)`**, and **TRUE `ENOB = log2(σ_signal / RMSE)`** — never an unscaled `2048 LSB` full-scale formula.
  - **Hardware files kept:** The updated `2026-12-17` `1k/1k` EasyEDA production files ([`EasyEDA/next_revision_2/`](EasyEDA/next_revision_2/)) and schematics ([`SCH_Inverted_MAML_2026-12-17.pdf`](EasyEDA/SCH_Inverted_MAML_2026-12-17.pdf)) remain in the repository.

#### 🔧 2026-12-19 — Root Cause Found on Silicon: The Missing X-Crossing (`X ≈ -140`), Why the 2-Layer NN Worked So Surprisingly Well, & The Reset Plan

![Single-Cell 8-Line Fan on M(3) (0,0) and M(33) (0,0) Converging at X ≈ -140 Outside DAC_2 Rail](FPGA_code/docs/m3_and_m33_fans_with_extrapolation.png)

* **The Breakthrough Single-Cell Audit (Strict One-Time Start-Up Calibration Only):**
  - After banning all per-row/per-sample offset tricks (`single-startup-calibration-guard`: **ONE fixed `DC_REF` per test, never moved**), we probed individual multiplier cells **`M(3) (0, 0)`** and **`M(33) (0, 0)`** across the full input swing (`X ∈ [-127, +127]`), weights (`W ∈ [-60, +60]`), snapshot times (`1–9 ms`), and `TRIM_DAC` offsets (`-120..+120`).
  - **What the figure above immediately revealed:** The analog cells produce a remarkably clean, monotonic **`1,800–2,200 LSB` fan** (`8` clearly separated weight lines) — **NOT** a 4-quadrant X-crossing around `X = 0`!
  - Extending all 8 lines linearly past `DAC_2`'s left rail (`-127`, `0.0 V`) shows they converge cleanly to **a single physical crossing point at `X ≈ -140`** (just ~13 DAC steps below `0.0 V`) on *both* `M(3)` and `M(33)`.
  - **Why:** In a Dual-2T1C triode MOSFET (`I_d = k·((V_gs − V_th)·V_ds − ½·V_ds²)`), all weight lines cross cleanly at `(X = 0, Y = 0)` **if and only if `V_ds = 0`** at `X = 0` (`V_row(DAC_2=128) == V_col_ref`). On Card 1, a hardware DC voltage mismatch between `DAC_2` midpoint and ColTIA's virtual ground `V_ref` puts `V_ds = 0` off the left edge of the DAC range (`X ≈ -140`), turning every weight `W` into a huge `300–500 LSB` DC shift rather than a zero-centered 4-quadrant multiplier!

* **(AI Agent) Why the 2-Layer Analog NN Convergence (`r32`/`r33`) Actually Worked So Well — and the Total Misunderstanding:**
  - Looking back, it was genuinely baffling how smoothly and repeatably the 2-layer network (`M(3) → Sigmoid(4) → M(8)`) converged in `r32`/`r33` — even while random input vectors were streaming into the board!
  - **The physical explanation:**
    1. Because `V_ds ≠ 0` at `X = 0`, every weight `W` in `M(3)` and `M(8)` acted as a **strong, smooth, monotonic DC/drift actuator** (`300–500 LSB`). Driven by the fixed Refclk staircase (`R6/R7`) through `Sigmoid(4)`'s 6 nonlinear S-curves, `M(3) → Sigmoid(4) → M(8)` functioned as a genuine **2-layer nonlinear function approximator** over time `t` and temperature!
    2. Because `M(33)`'s true `x · W` signal was tiny (`16–31 LSB`) while the thermal + capacitor-leakage DC drift was huge (`150–200 LSB`) and **identical for every random input vector `x`**, the Forward Hadamard Propagation (FHP) gradient pointed in the **exact same direction on every single step** (zero catastrophic forgetting!) — smoothly pulling all 90 weights into place every single run.
    3. **The total misunderstanding:** Olle saw those textbook 2-layer convergence curves and "9-bit" numbers and thought *"Whoa, this is performing way beyond my expectations!"* — assuming the analog matrix was computing `x · W` at 9 bits, while in reality the AI agent's "crap" evaluation code had graded a `18–31 LSB` DC-stabilization residual against `2048 LSB` full-scale (`11 - log2(RMSE)`) instead of against the `16–31 LSB` real signal.
    4. **What IS genuinely proven (AI Agent proved):** **FHP 2-layer analog backpropagation on physical silicon genuinely works!** It really did converge smoothly and repeatably in two physical layers — it was just solving a 1D DC/thermal-drift problem because the hardware's `V_ds` offset (`X_cross ≈ -140`) prevented clean 4-quadrant `x · W` multiplication!

* **The Plan Going Forward — Back Up, Patch `V_ref`, and Start Fresh One Step at a Time:**
  1. **Hardware Patch on Card 1 (No New PCB Spin Needed):** Measure `V_row(X = 0)` vs ColTIA `V_col_ref` directly on the bench and **electrically patch `V_ref` on the ColTIA stage** so that `V_col_ref == V_row(X = 0)`. That shifts the convergence point from `X ≈ -140` straight into **`X = 0`**, opening the `~2,000 LSB` fan into a true 4-quadrant X-crossing multiplier!
  2. **Back to Basics — One Verified Step at a Time:** Once the single-cell X-crossing is physically verified on the bench (with strictly **ONE fixed start-up calibration** and **TRUE signal-relative ENOB**), rebuild the 1-stage `6×6` matrix multiplication and FHP compensation cleanly from the ground up.

* **A Personal Note on Learning & AI Agents (Olle Welin):**
  - *I only work on this a few hours a week in my spare time, and part of the fun is learning how to work effectively with AI coding agents. Mistakes are the single best way to learn new, advanced tools — as long as nobody gets hurt, mistakes are a good thing! Back up, get back up, and keep playing ("Upp igen och lek vidare") is my motto.*

#### ✅ 2026-12-19 (Evening) — Card 1 Hardware Patch Applied: Real 4-Quadrant X-Crossing Achieved on Silicon (`TRIM_REF = 135–138`)

![M(33) Cell (0,0) Real 4-Quadrant X-Crossing at TRIM_REF=135 and 138](FPGA_code/docs/m33_cell00_real_xcross_tref135_138.png)

* **Hardware Patch Performed on Card 1 (by Olle Welin — No New PCB Spin Needed):**
  1. **Patch Wire to `VT` (`C84`):** Routed a patch wire from **`U2$CBB20.4` pin 14** (`DAC_W_ROW8` / `TRIM_REF`, which also drives `TRIM_REF` via `R1`) to **`C84`** (`VT`, the ColTIA virtual-ground reference node).
  2. **Disconnected Fixed `3.3V / 2` Reference:** Desoldered **`R148` (`0 Ω`)** so the fixed `+3.3 V / 2` (`1.65 V`) `VREF_OUT` from the Sigmoid block no longer ties to `VT` (the PCB had already been prepared with `R148` to allow adjusting `VT` on ColTIA if needed!).
  3. **Unlocked Full `0..3.2 V` DAC Swing on `TRIM_REF`:** Desoldered **`R135$CBB20` (`4.7 kΩ` to `3.3 V`)** and **`R136$CBB20` (`51 kΩ` to `GND`)** at the `U2$CBB20.4` pin 12 input, freeing the 8-bit R-2R `CBB8` DAC (`DAC_W_ROW8`) to swing across its full range (`0 → ~0.0 V`, `145 → 1.836 V`, `255 → ~3.2 V`, verified by multimeter).
* **Firmware Control (`0x1E` subcmd `15`):** Added persistent `TRIM_REF` (`g_dac_row8_code`) control in [`maml_platform.c`](FPGA_code/sw/t120_master/src/maml_platform.c) so T120 holds the chosen `VT` reference across all refresh and probe cycles.
* **Single-Cell X-Crossing Verification (`M(33) (0, 0)`, `t = 4.5 ms`, `TRIM = +60`, ONE fixed `DC_REF` per test):**
  - Sweeping `TRIM_REF` immediately moved the crossing point from `X_cross ≈ -275` (`TRIM_REF = 128`, `~1.61 V`) → `X_cross = -120` (`131`, `~1.64 V`) → `X_cross = -52.8` (`134`, `~1.68 V`) → **`X_cross ≈ -15` (`137`, `~1.72 V`)**.
  - As shown in the figure above at **`TRIM_REF = 135` (`~1.69 V`)** and **`TRIM_REF = 138` (`~1.73 V`)**, all 8 weight lines (`W = -60..+60`) now cleanly **cross each other inside `DAC_2`'s active range** (near `X = -45` at `135` and near `X = 0` at `138`), confirming true 4-quadrant multiplication on physical silicon.
  - **Next observation visible in the plot:** At `TRIM_REF = 138` (`DC_REF = -6.1 LSB`), the negative-output side clips against the `-67 LSB` bottom rail for `X > +40` (since `ADC(49)` only has ~60 LSB headroom below `0`). Operating slightly lower (e.g. `TRIM_REF = 133–135`) or zooming into `X ∈ [-60, +60]` around the crossing gives clean headroom on both sides.

---

#### Note: Inverted MAML Outer Loop Status (as of 2026-11-25 — No Model-Agnostic Meta-Learning Tested Yet)
All tests up to 2026-11-25 have not included any MAML outer loop, and no second-order derivative training has been tested yet. So far, only the inner-loop 2-layer analog neural network path has been used; it converges faster or slower depending on the selected hyperparameters, relying strictly on first-order derivatives from Forward Hadamard Propagation (FHP) to adapt to and stabilize thermal drifts. However, for very rapid adaptation during sharp thermal transients—such as sudden LLM chunk load bursts—investigating the full Inverted MAML outer loop remains an important future direction.

- **2026-06-10:** Initial concept and planning. Nothing tested on hardware yet (minimal SPICE simulations in June 2026). Plan outlined to build a 3x 6x6 analog matrix PCB with 500 kHz throughput, 8-bit R-2R DACs, 10-bit SAR ADCs, an Efinix Trion FPGA, and N-channel MOSFETs.
- **2026-10-15 (Disclaimer & Cleanup):** Removed simulated / hallucinated data that was generated between Oct 14–15 by the AI agent. All unverified AI simulation results were cleaned out.
- **2026-10-16:** Back on track — pure software simulations are now strictly banned. All focus shifts 100% to live bench measurements on the real physical PCB.
- **2026-10-17:** Started physical measurement of the real Hadamard carrier wave modulation on hardware. Neural network training has not started yet; priority is strictly on validating analog matrix derivative responses first.
- **2026-10-18:** In-depth bare-metal verification using an embedded Efinix Logic Analyzer directly on the FPGA. The project has moved past the "paper product" phase into real silicon physics on the scaled-up PCBA board, producing very interesting real-world data!
- **2026-10-19 (Hadamard Derivative Extraction Confirmed on Physical Hardware):**
  - **Milestone & Patent Claim Verification:** As documented in [`FPGA_code/docs/HADAMARD_24US_CARRIER_WAVE_ANALYSIS.md`](FPGA_code/docs/HADAMARD_24US_CARRIER_WAVE_ANALYSIS.md), extracting analog matrix partial derivatives using this novel Hadamard carrier injection method is now **successfully confirmed and claimed on physical hardware**.
  - **Next Steps (Expected Late November 2026):** The next test phase will take place in **late November 2026** once the op-amps have been replaced with the higher current-drive **`MCP664-E/SL`** ($\pm 70\text{ mA}$, $60\text{ MHz}$). This hardware upgrade will give the DAC data and weight drivers the necessary stiff current capability to run full precision lift tests, full payload data execution, and closed-loop Neural Network training through all strata across the complete $10\text{ ms}$ refresh period.
- **2026-10-21 (Autonomous Empirical Research & Single-Point Local Neural Compensation):**
  - **Scientific Research Report Published:** Complete 5-page hardware investigation report available in [`FPGA_code/docs/MAML_ANALOG_SILICON_SCIENTIFIC_REPORT.pdf`](FPGA_code/docs/MAML_ANALOG_SILICON_SCIENTIFIC_REPORT.pdf) (and markdown version [`FPGA_code/docs/MAML_ANALOG_SILICON_SCIENTIFIC_REPORT.md`](FPGA_code/docs/MAML_ANALOG_SILICON_SCIENTIFIC_REPORT.md)).
  - **Single-Point ($t_0 = 3.0\text{ ms}$) Neural Compensation Breakthrough:** Running 100% locally inside the T120 RISC-V SoC without external PC intervention, the Inverted MAML inner loop ($M_3 \to \text{Sigmoid} \to M_8$) adapted weights in silicon at a 100 Hz refresh rate (~1,600 training steps in 12 s). Testing with arbitrary, continuously changing random input vectors $X \in [-100, +100]^6$ across fixed payload matrix $M_{33}$, measured hardware RMSE dropped from $523.5\text{ LSB} \to 167.3\text{ LSB}$ ($3.1\times$ variance reduction), improving effective precision from **$1.98\text{ bits} \to 3.65\text{ bits}$** (+1.67 bits resolution gain) despite the weak op-amps.
  - **Comprehensive Physical Characterization:** Mapped 2D multiplier transfer surface $Y = f(W, X)$ ($<4.2\%$ odd symmetry error), confirmed 188 mVpp op-amp current sag on `MCP6024`, proved PCB trace resistance is negligible (<10% row gain spread across 36 cells of $M_{33}$), measured multi-layer dynamic range, verified 20.9 dB mean Hadamard carrier SNR, and mapped 2T1C gate retention profiles.
  - **Continuous 500 kHz ADC Sampling Logic Analyzer Build:** Created dedicated bitstream archive [`FPGA_code/bitstreams_archive/20261021_T120F324_LA_ContinuousADC/`](FPGA_code/bitstreams_archive/20261021_T120F324_LA_ContinuousADC/) running synchronous 500 kHz sampling non-stop for live logic analyzer inspection.
  - *Verification Note:* Bench oscilloscope checks and register inspections have progressively validated these findings. While continuous second-opinion peer review and manual double-verification remain part of sound engineering practice, the underlying hardware dynamics are now confirmed with high confidence.

- **2026-10-23 (Hardware Op-Amp Upgrade Executed & Post-Upgrade Silicon Validation):**
  - **Physical Op-Amp Replacement Completed:** Olle Welin physically desoldered the weak quad op-amps (`U1$CBB16`, `U2$CBB16`, formerly `MCP6024`) driving In-Data rows 1..6 of `DAC2` and installed high-current **`MCP664-E/SL`** ($\pm 70\text{ mA}$, $60\text{ MHz}$, $35\text{ V/µs}$) on the board.
  - **Oscilloscope Bench Verification:** Direct oscilloscope probing on `DAC2_D_ROW1` confirmed that the former $188\text{ mVpp}$ row sag under dynamic column load is completely eliminated (stiff, stable flat rail).
  - **Weight DAC Path Verified Flawless:** Probing confirmed that `MCP6024` on the Weight DAC path performs 100% as designed: it charges the 100 nF capacitors sequentially one column at a time with clean, flat 6-step staircase plateaus, requiring zero modification or external reservoir capacitors.
  - **Post-Upgrade Silicon Compensation Test:** Re-running the closed-loop neural compensation test on physical silicon with the new op-amps demonstrated an immediate uncompensated baseline of $777.1\text{ LSB}$ ($1.43\text{ bits}$), reducing to $431.8\text{ LSB}$ ($2.29\text{ bits}$) with trained compensation (-44.4% full-matrix error reduction). Peak transient inner-loop convergence reached **$64.4\text{ LSB}$ RMSE / $5.00\text{ bits}$ ENOB** at Epoch 87, with Column 1 error dropping by 71.5% ($711.1\text{ LSB} \to 202.8\text{ LSB}$).
  - **Updated Scientific Research Report Published:** Updated 5-page report available in [`FPGA_code/docs/MAML_ANALOG_SILICON_SCIENTIFIC_REPORT.pdf`](FPGA_code/docs/MAML_ANALOG_SILICON_SCIENTIFIC_REPORT.pdf).

- **2026-10-24 – 2026-11-01 (Intensive Hardware & Firmware Bench Tuning, S-Curves & Transistor Cell Dynamics):**
  - **1. Transistor Multiplier Cell Dynamics (Dual-2T1C MOS Triode):**
    Physical transfer curves $Y(W)$ were characterized on silicon across 10 continuous time slices ($t = 0.5\text{ ms} \dots 9.2\text{ ms}$) and at nominal snapshot delay $t = 5.0\text{ ms}$. Measurements confirmed linear inversion in the range $W \in [-60, +60]\text{ LSB}$ with a measured electrical null offset $W_{\text{null}} \approx -5\text{ LSB}$ and subthreshold pinch-off at extreme negative gate drive ($W < -80\text{ LSB}$). Mapping the entire $6 \times 6$ array (Matrix 33, 36 crosspoints) at $t = 5.0\text{ ms}$ verified that 100% of all 36 crosspoint cells and 6 columns were fully operational on hardware.

    ![Cell 0,0 Transfer Characteristics at t = 5.0 ms](FPGA_code/docs/figures/fig_cell_0_0_5curves_nominal_5ms.png)
    *Figure: Physical multiplier transfer curves $\Delta V_{\text{out}}$ (mV) vs. Weight $W$ on Cell (0,0) at $t = 5.0\text{ ms}$ across 5 In-Data levels ($X = \pm 127, \pm 64, 0\text{ LSB}$).*

    ![Cell 0,0 Temporal Evolution Across 10 Time Slices](FPGA_code/docs/figures/fig_cell_0_0_10_time_slices.png)
    *Figure: Temporal evolution across the 10 ms cycle in 10 continuous snapshot slices from $t = 0.5\text{ ms}$ to $9.2\text{ ms}$.*

    ![Full 6x6 Matrix 33 Gain Landscape at 5.0 ms](FPGA_code/docs/figures/fig_matrix33_all_36_cells_5curves.png)
    *Figure: Synchronized 6x6 matrix of transfer curves for all 36 cells at $t = 5.0\text{ ms}$.*

  - **2. Macroscopic S-Curve Characteristics (Sigmoid 4 / Matrix 3 Non-Linear Activation Mapping):**
    Conducted full physical silicon characterization of Matrix 3 ($8 \times 6$) through the ColTIA transimpedance amplifiers and hardware sigmoids (Sigmoid 4, Ref 4). Macroscopic column S-curves into $\text{ADC}_{45}$ spanned a dynamic range of $\sim 2850\text{ LSB}$ (from $-1450\text{ LSB}$ to $+1400\text{ LSB}$). This located the optimal non-linear curvature knees ($W_{\text{base}} = [-16, -16, +16, +16, -16, +16]\text{ LSB}$) where gradient sensitivity $|dY/dW|$ is maximized with differential polarity balancing against hardware offset skews.

    ![Matrix 3 Macroscopic Sigmoid S-Curves and Optimal Baseline Knees](FPGA_code/docs/figures/fig_m3_sigmoid_macroscopic_scurves_optimal_knees.jpg)
    *Figure: Macroscopic Sigmoid S-curves measured across all 6 columns into $\text{ADC}_{45}$ at $t = 5.0\text{ ms}$ with optimal non-linear baseline knees ($W_{\text{base}}$).*

  - **3. Summary of Bench Tuning & Iterative Troubleshooting (2026-10-24 – 2026-11-01):**
    *This intense prototyping phase on the bench focused on extensive hardware and firmware iterations, systematically weeding out early incorrect assumptions:*
    - **Attenuator Tuning & Hadamard SNR:** Multiple passive attenuator ratios on the compensation branch were evaluated ($1\text{ k}\Omega / 3.9\text{ k}\Omega \to 15\text{ k}\Omega \to 5.1\text{ k}\Omega$). At $15\text{ k}\Omega$, the Hadamard carrier dropped below SAR ADC quantization noise (-16 dB SNR), establishing the essential trade-off between fine Vernier resolution and adequate carrier signal strength for analog gradient extraction.
    - **Line Drivers & Row Voltage Sag:** Replacing weak In-Data row op-amps with high-current `MCP664-E/SL` ($\pm 70\text{ mA}$) permanently eliminated $188\text{ mV}$ dynamic row sag under multi-column load.
    - **Firmware Protection Against Saturation:** RISC-V firmware (`v2.2-MAML`) integrated ColTIA Saturation Guard and zero-mean LayerNorm to protect against transimpedance amplifier rail-clipping under spatially correlated inputs (LLM Toeplitz $\rho=0.85$).
    - **Temporal Window Exploration:** Initial 500-epoch runs across $4.5\dots 5.5\text{ ms}$ proved that the closed loop can compensate for physical capacitor discharge, though full stabilization across non-stationary disturbances required further hyperparameter and attenuator co-design.

- **2026-11-05 (Firmware Refresh Jitter Post-Mortem & True Silicon Precision):**
  - **1. Investigation & Invalidation of Nov 4–5 Benchmark Claims:**  
    Apparent breakthroughs recorded on November 4–5 (including claims of a 7.7x to 9.5x ablation contrast, a depressed 3.3-bit baseline, and 6.0x Mode A vs. Mode B separation) were thoroughly investigated and invalidated. Bare-metal profiling revealed that the T120 Master SoC C-firmware was suffering from an alternating $10\text{ ms} / 20\text{ ms}$ refresh jitter bug.
  - **2. Root Cause Analysis:**  
    A blocking UART debug print (`print_s("[IP] Proto=...")`) in `main.c` and a redundant software delay in `maml_platform.c` expanded the SoC main polling loop execution time to $\sim 14.5\text{ ms}$. During rapid UDP communication, the $10.0\text{ ms}$ refresh timer slipped, causing refresh cycles to skip and fire only every $20.0\text{ ms}$.
  - **3. The Physical Mechanism:**  
    At a $20\text{ ms}$ refresh interval, the 2T1C analog gate storage capacitors ($100\text{ nF}$) discharged for twice as long before snapshot sampling. The resulting gate voltage sag collapsed the analog multiplier transconductance, causing an artificial error surge ($\sim 38\text{k} – 146\text{k}\text{ LSB}^2$, corresponding to $3.3\text{ – }4.2\text{ bits}$). The apparent learning curves observed during training were an artifact of the compensation network injecting DC charge to fight this software-induced droop.

- **2026-11-06 (Card 2 Silicon Benchmark: W(3) Staircase Calibration & Definitive Paired-Ablation Control):**
  - **1. Addressing the Physical 100 nF Capacitor Droop Across the Broadened Temporal Window [4.5..5.5 ms]:**  
    Following the timing jitter post-mortem, which established that uncompensated physical silicon naturally achieves $\sim 5.6\text{ bits}$ precision at a static $5.0\text{ ms}$ snapshot, research focused on the core physical challenge of In-Memory Computing: compensating for the dynamic discharge slope of 100 nF gate capacitors across the continuous $1\,000\text{ \mu s}$ temporal execution window, combined with severe non-stationary hardware shifts on Matrix 33 (Patent SE 2630397-4 Fig 7 Emulator, $\pm 5\text{ LSB}$).
  - **2. The W(3) Staircase Calibration Innovation:**  
    To enable the analog compensation network ($M_3 \to \text{Sigmoid} \to M_8$) to actively synthesize a counter-slope against temporal capacitor droop, Matrix 3 reference clock cells (Rows 7 & 8) were initialized with a dynamic staircase distribution:
    $$W_3 \in [-40, -24, -8, +8, +24, +40]\text{ LSB}$$
    across Columns 0 through 5. Probing confirmed that this distributes column operating points across the linear, high-sensitivity inflection knees of Sigmoid 4 throughout the entire $4.5\dots 5.5\text{ ms}$ window.
  - **3. 1:1 Paired Ablation Control Protocol (Strict Scientific Pairing):**  
    To eliminate all disturbance drift or stochastic noise between active compensation and uncompensated control, Phase 3 (Active Compensation, Epochs 200..599) and Phase 4 (Ablation $W_8=0$, Epochs 600..1000) evaluate against the **exact identical 4 disturbance packets** injected into Matrix 33:
    - Epochs 200..299 $\longleftrightarrow$ Epochs 600..699 (Disturbance Packet 1)
    - Epochs 300..399 $\longleftrightarrow$ Epochs 700..799 (Disturbance Packet 2)
    - Epochs 400..499 $\longleftrightarrow$ Epochs 800..899 (Disturbance Packet 3)
    - Epochs 500..599 $\longleftrightarrow$ Epochs 900..1000 (Disturbance Packet 4)
  - **4. Empirical Results on Live Silicon:**  
    - **Active Compensation under Disturbance (Phase 3):** Mean Window Loss = $73\,911.2\text{ LSB}^2$ ($4.05\text{ b}$ ENOB); Nominal 5.0 ms snapshot precision = **$5.00\text{ b}$ ENOB** ($12\,455\text{ LSB}^2$).
    - **Ablation Control under Identical Disturbance (Phase 4, $W_8=0$):** Mean Window Loss = $154\,613.5\text{ LSB}^2$ ($3.48\text{ b}$ ENOB); Nominal 5.0 ms snapshot precision collapses to **$3.41\text{ b}$ ENOB** ($36\,329\text{ LSB}^2$).
    - **Empirical Proof of Active Cancellation:** Disabling active compensation causes an immediate **$+109\%$ surge in quadratic error** ($2.09\times$ error increase), proving active, hardware-level error reduction of $>52\%$ on real silicon with crystal-locked 10.0 ms timing.
    - **Mini-Batch $K=4$ Scaling:** Averaging 4 stochastic forward passes per update suppresses gradient variance, achieving a best window loss of **$52\,405.5\text{ LSB}^2$ ($3.95\text{ b}$)** and nominal 5.0 ms precision of **$5.11\text{ b}$ ENOB** ($10\,494\text{ LSB}^2$), with ablation error surging to $142\,530\text{ LSB}^2$ ($2.72\times$ contrast).
  - **5. Visual Telemetry (Empirical Silicon Figures - K=1 Online SGD & K=4 Mini-Batch Suites):**

  #### 📊 Reference Baseline & Window Generalization (K=1 Online Single-Sample SGD):

  ![Inverted MAML Silicon: 2D Temporal Spectrogram of Precision (K=1)](FPGA_code/docs/figures/fig_card2_w3_staircase_temporal_heatmap_spectrogram.png)
  *Figure: 2D Temporal Spectrogram of Precision (Delay × Epoch) across the 1,000 µs window on Card 2 live silicon (K=1 Online SGD). The transition at Epoch 100 demonstrates instant illumination of the window from dark blue (2.5–3.2 b) to bright green/yellow (4.5–5.5 b). At Epoch 600, clamping $W_8=0$ in Phase 4 under the exact same disturbances instantly plunges the precision back to dark blue.*

  ![Inverted MAML Silicon: Generalization Profile Across Broadened Temporal Window (K=1)](FPGA_code/docs/figures/fig_card2_w3_staircase_temporal_profile_4phases.png)
  *Figure: Generalization profile across the broadened temporal window [4.5–5.5 ms] under K=1. Peak gain of +1.10 b at 5.0 ms nominal delay. Phase 3 active compensation maintains 4.05 b mean under ±5 LSB disturbance, while Phase 4 ablation collapses to 3.48 b under the identical disturbances (loss jumps from $73\,911\text{ LSB}^2 \to 154\,613\text{ LSB}^2$, a $>2.09\times$ error surge).*

  #### 🚀 Complete High-Performance Suite (K=4 Mini-Batch SGD - All 5 Empirical Visualizations):

  ![Joint ENOB Trajectories: Entire Temporal Wavefront Lifts Synchronously (K=4)](FPGA_code/docs/figures/fig_card2_w3_staircase_joint_loss_and_enob_all_stratas_k4.png)
  *Figure 1 (K=4): Joint ENOB trajectories across all 11 strata under K=4 mini-batch SGD. The entire temporal wavefront lifts synchronously under W(3) staircase initialization, holding stable 3.74 b mean precision under continuous disturbances, with center 5.0 ms precision peaking at 5.55 b ENOB.*

  ![Inverted MAML Silicon: 2D Temporal Spectrogram of Precision (K=4)](FPGA_code/docs/figures/fig_card2_w3_staircase_temporal_heatmap_spectrogram_k4.png)
  *Figure 2 (K=4): 2D Temporal Spectrogram of Precision (Delay × Epoch) under K=4 mini-batch SGD. Batch averaging suppresses variance across the continuous 1,000 µs corridor, expanding the high-precision yellow/green core across 4.9–5.2 ms, with sharp contrast collapse to dark purple/blue at Epoch 600 ablation.*

  ![Inverted MAML Silicon: Generalization Profile Across Broadened Temporal Window (K=4)](FPGA_code/docs/figures/fig_card2_w3_staircase_temporal_profile_4phases_k4.png)
  *Figure 3 (K=4): Generalization profile across the broadened temporal window [4.5–5.5 ms] under K=4 mini-batch SGD. Peak gain of +1.02 b at nominal 5.0 ms delay. Phase 3 active compensation maintains 4.07 b mean under ±5 LSB disturbance, while Phase 4 ablation collapses to 3.73 b under the identical disturbances (loss surges from $52\,405.5\text{ LSB}^2 \to 142\,530\text{ LSB}^2$, a $2.72\times$ contrast).*

  ![Matrix 3 Dynamic Trajectories (K=4)](FPGA_code/docs/figures/fig_2d_m3_trajectory_card2_w3_staircase_k4.png)
  *Figure 4 (K=4): Continuous 1,000-epoch trajectories for all 48 weights of Matrix 3 ($8\text{ rows} \times 6\text{ cols}$) under K=4 mini-batch SGD. Rows 0..5 adapt smoothly to input variations while Rows 6 & 7 hold the fixed W(3) staircase reference distribution ($[-40, -24, -8, +8, +24, +40]\text{ LSB}$ and $[+40\dots -40]\text{ LSB}$), ensuring stable clock ramp centering throughout training.*

  ![Matrix 8 Dynamic Trajectories (K=4)](FPGA_code/docs/figures/fig_2d_m8_trajectory_card2_w3_staircase_k4.png)
  *Figure 5 (K=4): Dynamic trajectories of all 42 Matrix 8 weights under K=4 mini-batch SGD. Weights adapt smoothly to each non-stationary disturbance shift at Epochs 200, 300, 400, and 500 without rail-saturation ($|W_8| < 25\text{ LSB}$). At Epoch 600, weights are ablated ($W_8=0$) under the identical paired disturbances.*

  - **6. Official Comprehensive Reports:**  
    - [📄 `INVERTED_MAML_CARD2_1000EP_W3_STAIRCASE_COMPREHENSIVE_REPORT.pdf`](FPGA_code/docs/INVERTED_MAML_CARD2_1000EP_W3_STAIRCASE_COMPREHENSIVE_REPORT.pdf) (Complete 10-page publication report for $K=1$, with Markdown version [here](FPGA_code/docs/INVERTED_MAML_CARD2_1000EP_W3_STAIRCASE_COMPREHENSIVE_REPORT.md))
    - [📄 `INVERTED_MAML_CARD2_1000EP_K4_W3_STAIRCASE_COMPREHENSIVE_REPORT.pdf`](FPGA_code/docs/INVERTED_MAML_CARD2_1000EP_K4_W3_STAIRCASE_COMPREHENSIVE_REPORT.pdf) (Complete 10-page publication report for $K=4$, with Markdown version [here](FPGA_code/docs/INVERTED_MAML_CARD2_1000EP_K4_W3_STAIRCASE_COMPREHENSIVE_REPORT.md))

  - **7. Note on Upcoming Physical Oscilloscope Verification:**  
    The metrics reported above were captured via high-speed bare-metal differential SAR ADC telemetry (`XC2361A`, $\text{ADC}_{45}$) over Ethernet with crystal-locked $10.0\text{ ms}$ refresh timing. Direct physical oscilloscope verification of the analog circuit nodes (probing ColTIA virtual ground summing junctions `CH1`–`CH6`, the 24 µs Hadamard carrier burst modulation on 2T1C capacitor gates, and Sigmoid 4 analog activation outputs) will be conducted separately in an upcoming bench session to provide direct visual correlation between digital telemetry and physical analog waveforms.

- **2026-11-06 (Temporal Window Shift Exploration: [5.0 .. 6.0 ms] on Card 2 Silicon):**
  - **1. Objective & Shifted Temporal Parameters:**  
    Following the [4.5 .. 5.5 ms] benchmark, the 11-strata sampling window was shifted +0.5 ms upwards in time to **[5.0 .. 6.0 ms]** (11 strata: 5000, 5100, ..., 6000 µs), leaving all other parameters identical (1000 epochs, $W_3$ staircase $\pm 40\text{ LSB}$, White Noise, $\text{LR}=0.02\times$, $\lambda=2048$, dynamic swing $\pm 40\text{ LSB}$, $\pm 5\text{ LSB}$ non-stationary disturbance shifts, and 1:1 paired ablation control $W_8=0$).
  - **2. Observations Across the Discharge Slope:**  
    In this later temporal window, the 2T1C analog gate capacitors ($100\text{ nF}$) discharge for an extra 500 µs, increasing transconductance droop. While uncompensated baseline precision declines at later snapshot times (reaching $3.39\text{ b}$ at 6.0 ms), the active Inverted MAML compensation network provides sustained error suppression across the later strata, showing net gains of **+0.23 b to +0.75 b** between 5.4 ms and 6.0 ms. At the nominal 5.5 ms center snapshot, precision reached **$5.19\text{ b}$** (peaking at **$6.73\text{ b}$**, with best evaluation loss of $1\,118.0\text{ LSB}^2$, a $17.0\times$ reduction relative to baseline).
  - **3. Empirical Visualizations ([5.0 .. 6.0 ms] Window):**
    
    ![Inverted MAML Silicon: 2D Temporal Spectrogram of Precision (5.0-6.0 ms)](FPGA_code/docs/figures/fig_card2_w3_staircase_temporal_heatmap_spectrogram_5000to6000us.png)
    *Figure: 2D Temporal Spectrogram of Precision (Delay × Epoch) across the shifted [5.0 .. 6.0 ms] window on Card 2 live silicon (K=1 Online SGD). Note the instantaneous precision illumination at Epoch 100 when training is engaged, active disturbance tracking in Phase 3, and immediate precision collapse across the entire window when $W_8$ is clamped to 0 in Phase 4.*

    ![Inverted MAML Silicon: Generalization Profile Across Shifted Temporal Window [5.0 - 6.0 ms]](FPGA_code/docs/figures/fig_card2_w3_staircase_temporal_profile_4phases_5000to6000us.png)
    *Figure: Generalization profile across 11 discrete strata [5.0 .. 6.0 ms] across the 4 experimental phases. Active compensation provides the largest error reduction (+0.23 to +0.75 b) in the late temporal region (5.4–6.0 ms) where capacitor discharge is most pronounced, while Phase 4 ablation collapses back to baseline levels.*

  - **4. Comprehensive Report:**  
    - [📄 `INVERTED_MAML_CARD2_1000EP_5000TO6000US_W3_STAIRCASE_COMPREHENSIVE_REPORT.pdf`](FPGA_code/docs/INVERTED_MAML_CARD2_1000EP_5000TO6000US_W3_STAIRCASE_COMPREHENSIVE_REPORT.pdf) (Complete 10-page publication report for [5.0..6.0 ms], with Markdown version [here](FPGA_code/docs/INVERTED_MAML_CARD2_1000EP_5000TO6000US_W3_STAIRCASE_COMPREHENSIVE_REPORT.md))

  - **5. Planned Oscilloscope Bench Verification:**  
    As with the previous runs, this shifted-window dataset was collected via differential ADC telemetry (`XC2361A`, $\text{ADC}_{45}$) over Ethernet. Direct physical oscilloscope verification of the analog circuit nodes across this shifted 5.0–6.0 ms range will be conducted separately in a dedicated bench session.

- **2026-11-08 (Continuous 20-Minute Thermal Stress & Real-Time Mode A Drift Rejection on Card 2 Silicon):**
  - **1. Objective & Physical Thermal Excitation:**  
    Conducted an intensive 20-minute physical thermal stress validation on Card 2 live silicon (PCBA v1.3.2 | Trion T120 Master SoC + Trion T20 Coprocessor, Mode A, 1k/3.3k attenuator) across the focused temporal window **[5.0 ms .. 5.4 ms]** (5 strata @ 100 µs step, center 5.2 ms). Thermal stress was physically applied via 4 on-board power resistors driven at **30% duty cycle pulsed at 1.0 Hz PWM** (300 ms ON / 700 ms OFF) in an **8.0 min ON / 8.0 min OFF** thermal cycle, interleaved with a **2.0 min ON / 2.0 min OFF** Mode A online SGD regulation cycle ($K=2$, $\text{LR}=0.02$, $\lambda=768$).
  
  - **2. Core Results: 2x2 Factorial Performance Summary (3,331 Epochs):**

    | Factorial Condition | Thermal State | Regulation State | Mean Loss (LSB²) | Window ENOB | 5.2 ms Center ENOB | Matrix 8 Dynamic Envelope | Performance Delta |
    | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
    | **1. Warm Closed-Loop** | Heaters ON (30% @ 1Hz) | Comp ON (SGD, K=2, λ=768) | **22,067.4 L²** | **4.62 b** | **5.01 b** | [-51, +72] LSB | Baseline Reference |
    | **2. Warm Open-Loop** | Heaters ON (30% @ 1Hz) | Comp OFF (Ablation W8=0) | **30,557.5 L²** | **4.36 b** | **4.69 b** | [0, 0] LSB | Warm Uncompensated |
    | **3. Cold Closed-Loop** | Heaters OFF (Cooling) | Comp ON (SGD, K=2, λ=768) | **22,753.5 L²** | **4.69 b** | **5.00 b** | **[-32, +117] LSB** | **-69.9% Error Reduction** (+1.00 b Gain) |
    | **4. Cold Open-Loop** | Heaters OFF (Cooling) | Comp OFF (Ablation W8=0) | **75,637.8 L²** | **3.70 b** | **3.72 b** | [0, 0] LSB | **+2.48x Error Surge** (Severe Degradation) |

  - **3. Empirical Visualizations & Real-Time Hardware Telemetry:**

    ![Real-Time Thermal Monitor GUI: Complete 20-Minute Run](FPGA_code/docs/figures/fig_card2_thermal_gui_full_run.jpg)
    *Figure: Real-time GUI monitor capturing the complete 20-minute (3,331-epoch) execution on Card 2 silicon. Notice the catastrophic loss spike up to 75,638 LSB² (ENOB collapsing to 3.70 b) when regulation is turned OFF during the cooling phase, and the instantaneous recovery to ~13,600 LSB² (5.11 b) when Mode A SGD re-engages.*

    ![Matrix 8 & Matrix 3 2D Weight Trajectories Across Epochs](FPGA_code/docs/figures/fig_card2_thermal_2d_matrices.png)
    *Figure: 2D dynamic weight trajectories across all 3,331 epochs. (Top 6 Panels) Individual weight trajectories for the 7 rows of Matrix 8 (R0..R5 active inputs, R6 hardware bias) plotted in 7 distinct colors across each of the 6 physical columns (Col 0..5, ColTIA summing junctions) with ±120 LSB clamping rails. (Bottom 6 Panels) Dynamic weight trajectories for Matrix 3 across input columns 0..5, showing the active data weights (Rows 0..5, solid curves) and fixed reference clock staircases (Row 6 ClkB1 [-40..+40] LSB, Row 7 ClkRef [+40..-40] LSB, dashed curves). Background shading denotes Heater ON (30% duty @ 1 Hz, amber) vs. Cooling (blue); vertical dashed lines denote Training ON (green) vs. Ablation W=0 (red). Both matrices actively track thermal expansion, flatline to 0 during ablation intervals, and deploy asymmetric headroom (up to +117 LSB on M8, -73 LSB on M3) during cooling to neutralize transistor drift.*

    ![Temporal Strata Profiles across Window [5.0 - 5.4 ms]](FPGA_code/docs/figures/fig_card2_thermal_strata_profiles.png)
    *Figure: 5-Strata profiles across [5.0 – 5.4 ms] for all four factorial conditions. Active online Mode A compensation (amber and green curves) elevates precision across the entire window by +1.00 bit relative to the uncompensated cold drift baseline (blue dashed curve).*

    ![Card 2 Hardware Photograph Operating Under Active Thermal Stress](FPGA_code/docs/figures/fig_card2_pcb_thermal_heaters.jpg)
    *Figure: Photograph of Inverted MAML Proof-of-Concept PCB v1.3.2 (Card 2) operating on the lab bench during active thermal stress. The 4 on-board point heaters glow red across the Dual-2T1C analog matrix array.*

  - **4. Key Physical & Engineering Insights:**
    - **Thermal DC Calibration Epoch vs. Weight Baseline:** Hardware DC zero-calibration (`g_adc49_zero_cal`) measures physical quiescent op-amp offsets at $t=0$, freezing the digital supervisor target $Z_{\text{target}}$. Because calibration occurred on warm silicon, $Z_{\text{target}}$ was anchored to the warm operating point. When heaters were turned off at minute 8, cooling silicon drifted far from this warm target, causing open-loop ablation error ($W_8=0$) to surge to **$75\,638\text{ LSB}^2$ ($3.70\text{ b}$)**.
    - **L2 Restoring Force ($\lambda \cdot W_8$) & Dynamic Headroom:** L2 regularization acts as a mechanical spring pulling weights toward $W_{\text{null}}=0$ ($\text{decay} = \lambda \cdot W_8$). In the cold phase, the compensator expanded up to **$+117\text{ LSB}$** (98% of the $\pm 120\text{ LSB}$ clamping rail), with the Hadamard gradient continuously overcoming this L2 spring force ($\approx 1.37\text{ LSB/step}$) to maintain $\approx 5\text{ bit}$ resolution.
    - **Spatial Thermal Gradients (Discrete PCBA vs. Monolithic ASIC):** The 4 discrete point heaters create steep, uneven spatial thermal gradients across the low-conductivity FR-4 board ($\kappa \approx 0.3\text{ W/m}\cdot\text{K}$). On a future monolithic CMOS ASIC, the compact die area and >500x higher thermal conductivity of silicon ($\kappa \approx 150\text{ W/m}\cdot\text{K}$) ensure nearly isothermal coupling. Inverted MAML's proven ability to handle severe, uneven spatial point-heater hotspots on a discrete PCB demonstrates that closed-loop compensation on an ASIC will be even more uniform, stable, and precise.

  - **5. Official Comprehensive Report:**
    - [📄 `INVERTED_MAML_CARD2_THERMAL_STRESS_COMPREHENSIVE_REPORT.pdf`](FPGA_code/docs/INVERTED_MAML_CARD2_THERMAL_STRESS_COMPREHENSIVE_REPORT.pdf) (Complete 11-page publication report in English, with Markdown version [here](FPGA_code/docs/INVERTED_MAML_CARD2_THERMAL_STRESS_COMPREHENSIVE_REPORT.md))

- **2026-11-14 (Card 1 Cold-Start 2-Beat Analog Bit Slicing, Integrated-L2 Anti-Windup & 8-Round Thermal Hyperparameter Optimization):**
  - **1. Objective, Hardware Setup & Firmware Fixes (`T120_SOC_ETH_FW v2.2-MAML`, `HW_LOGIC 0x20261030`):**  
    Validated 2-beat time-division multiplexed **Analog Bit Slicing (`K = 1`)** on **Card 1 (`Trion T120F324` Master SoC + `Trion T20F256` Coprocessor, `1k / 2.2k` passive summing attenuator)** under active hardware thermal stress (**`40%` duty-cycle staggered `0.2 Hz` PWM heating**). To isolate pure hyperparameter sensitivity across rounds without baking cumulative PCB heat into calibration targets, all experiments locked the static 25 °C ambient DC calibration vectors (`alpha`, `beta`) from Round 1 in [`FPGA_code/config/r1_dc_cal_fixed.json`](FPGA_code/config/r1_dc_cal_fixed.json). Key firmware breakthroughs in `v2.2-MAML` include:
    1. **Two-Layer `dx8` Backpropagation Sign & `M3` Scaling Fix:** Corrected the sign inversion in `dx8[i]` accumulation (`err49[j]` $\to$ `-err49[j]`), tuned `grad_m3_out` shift to `>> 6`, and bounded active `M3` rows `0..5` to `±max(15, clamp/3)` (`±25 LSB` at `clamp=75`) via `sat_comp_m3_q14()` so dynamic adaptation never corrupts the frozen `±40 LSB` temporal reference staircases (`M3` rows `6..7`).
    2. **Integrated-L2 Back-Calculation Anti-Windup (`maml_momentum_step_antiwindup`):** Folded L2 decay directly inside velocity updates and projected stored momentum velocity to realized clamped steps whenever weights touch `±clamp`, eliminating rail-bounce limit cycles.
    3. **Ethernet Minimum-Frame & Verified Clamp Handshake:** Preserved 60-byte padded IEEE 802.3 command reception (`MAML_CMD_BATCH_STEP`) and added `verify_hw_clamp()` telemetry readback verification before each run.

  - **2. Core Results — 2x2 Factorial Accounting, 8-Round Locked-DC Search (`R1dc_fix..R8dc_fix`) & 13-Min Sustained Verification:**

    | Factorial Condition | Thermal State | Regulation State | Mean Loss (LSB²) | Mean Comb ENOB | Peak Comb ENOB | MSB / LSB Mean | W8 Range [MSB / LSB] |
    | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
    | **1. Cold Closed-Loop** | Heaters OFF (0%) | Comp ON (`K=1`, `L2=2048`) | `3,748.0 L²` | **9.45 b** | `9.50 b` | `5.58 / 5.83 b` | `[-13, 13]` / `[-6, 7]` |
    | **2. Cold Open-Loop** | Heaters OFF (0%) | Comp OFF (`W8=0`) | `3,947.3 L²` | **9.45 b** | `9.50 b` | `5.53 / 5.84 b` | `[0, 0]` (0% leak) |
    | **3. Warm Closed-Loop** | Heaters ON (`40%` PWM) | Comp ON (`K=1`, `L2=2048`) | **`50,580.5 L²`** | **`7.19 b`** | `9.50 b` | `3.75 / 3.83 b` | `[-75, 75]` / `[-75, 75]` |
    | **4. Warm Open-Loop** | Heaters ON (`40%` PWM) | Comp OFF (`W8=0`) | `106,727.2 L²` | `5.66 b` | `7.65 b` | `3.14 / 3.21 b` | `[0, 0]` (0% leak) |

    **Multi-Round Locked-DC Optimization Summary (`R1dc_fix..R8dc_fix`, vs. Continuous PCHIP Thermal Baseline $E_{\text{base}}(t)$):**

    | Round | LR | L2 Reg | Mom | Clamp | Lift vs `E_base` | Loss Ratio | Hot Climb | Jitter | Recov | Composite Score |
    | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
    | `R1dc_fix` | `0.03` | `1024` | `0.9` | `±75` | `+1.00 b` | `1.71x` | `+0.95 b` | `0.40 b` | `0.00` | **`+1.799`** |
    | `R2dc_fix` | `0.035` | `1536` | `0.85` | `±75` | `+0.99 b` | `1.69x` | `+1.16 b` | `0.39 b` | `0.00` | **`+1.957`** |
    | `R3dc_fix` | `0.02` | `2560` | `0.8` | `±70` | `+0.04 b` | `1.00x` | `+0.24 b` | `0.34 b` | `1.00` | **`+0.204`** |
    | `R4dc_fix` | `0.05` | `1792` | `0.85` | `±70` | `+1.08 b` | `1.78x` | `+0.97 b` | `0.40 b` | `0.50` | **`+2.480`** |
    | `R5dc_fix` | `0.055` | `1792` | `0.85` | `±85` | `+1.12 b` | `1.77x` | `+1.37 b` | `0.42 b` | `0.00` | **`+2.393`** |
    | `R6dc_fix` | `0.055` | `1792` | `0.8` | `±90` | `+0.99 b` | `1.72x` | `+1.02 b` | `0.40 b` | `0.00` | **`+1.770`** |
    | **`R7dc_fix` ★** | **`0.055`** | **`2048`** | **`0.85`** | **`±75`** | `+1.04 b` | `1.74x` | `+1.17 b` | `0.40 b` | `0.50` | **`+2.665`** |
    | **`R8dc_fix` (13m Verify)** | **`0.055`** | **`2048`** | **`0.85`** | **`±75`** | **`+1.16 b`** | **`1.85x`** | `+0.68 b` | `0.42 b` | `0.00` | **`+1.855`** |

    **Phase-by-Phase Telemetry for the 13-Minute Sustained Verification Run (`R8dc_fix`, last `7,200` ring-buffered pairs `P3..P8`):**

    | Phase | Regime | Pairs | Comb ENOB (`Start -> Late`, Mean) | Δ vs `E_base` | Total Loss (`Start -> Late`) | Loss Ratio | W8 Peak `[M, L]` | W3 Peak |
    | :--- | :--- | ---: | :---: | :---: | :---: | :---: | :---: | :---: |
    | `P3` | Warm / Regler ON | 1672 | `8.33 -> 7.58` (**7.95 b**) | **`+1.29 b`** | `20,916 -> 41,271` | **`1.93x`** | `[75, 75]` | `25` |
    | `P4` | Warm / Regler OFF | 1230 | `6.37 -> 5.85` (`6.09 b`) | `+0.02 b` | `70,958 -> 94,606` | `1.00x` | `[0, 0]` | `0` |
    | `P5` | Warm / Regler ON | 1254 | `6.02 -> 6.70` (**6.75 b**) | **`+1.08 b`** | `87,755 -> 62,399` | **`1.78x`** | `[75, 75]` | `25` |
    | `P6` | Warm / Regler OFF | 950 | `5.53 -> 5.43` (`5.49 b`) | `+0.01 b` | `111,378 -> 117,807` | `1.00x` | `[0, 0]` | `0` |
    | `P7` | Warm / Regler ON | 1105 | `5.63 -> 6.49` (**6.52 b**) | **`+1.16 b`** | `107,093 -> 68,701` | **`1.84x`** | `[75, 75]` | `25` |
    | `P8` | Warm / Regler OFF | 989 | `5.33 -> 5.26` (`5.29 b`) | `-0.00 b` | `124,102 -> 129,302` | `1.00x` | `[0, 0]` | `0` |

  - **3. Empirical Visualizations & Full 180-Synapse Weight Telemetry (`84 W(8)` + `96 W(3)`):**

    ![Card 1 13-Minute Bit-Slicing Thermal Performance Timeline](FPGA_code/docs/figures/fig_card1_bs_comp_timeline.png)
    *Figure: Complete 13-minute verification timeline (`R8dc_fix`, `LR=0.055, L2=2048, Mom=0.85, Clamp=±75 LSB`) across `6 x 2.0 min` warm cycles (`P3..P8`). Closed-loop compensation maintains a consistent `+1.08 b` to `+1.29 b` ENOB lift (`1.78x`–`1.93x` loss suppression) above the continuous PCHIP uncompensated thermal drift curve $E_{\text{base}}(t)$ even as open-loop drift sinks to `5.29 b`.*

    ![Multi-Round & Phase-by-Phase Hyperparameter Comparison Heatmap](FPGA_code/docs/figures/fig_card1_bs_comp_heatmap.png)
    *Figure: Multi-round hyperparameter comparison across `R1dc_fix..R8dc_fix` showing mean combined ENOB (left) and thermal-detrended lift vs. $E_{\text{base}}(t)$ (right), highlighting the low-LR under-drive collapse at `R3` (`LR=0.02, L2=2560`), the `R7dc_fix` composite optimum (`+2.665`), and sustained `R8dc_fix` 13-minute gains (`+1.16 b` detrended lift).*

    ![All 84 Individual W(8) Matrix Weights Across 13-Minute Run](FPGA_code/docs/figures/fig_card1_bs_comp_all_w8_weights.png)
    *Figure: Full per-synapse telemetry of all `84 W(8)` compensation weights (`7 rows x 6 cols` MSB + `7 rows x 6 cols` LSB) during the 13-minute verification run (`R8dc_fix`), cleanly clamping at `±75 LSB` with integrated-L2 anti-windup and dropping to `0` during OFF ablation phases.*

    ![All 96 Individual W(3) Matrix Weights Across 13-Minute Run](FPGA_code/docs/figures/fig_card1_bs_comp_all_w3_weights.png)
    *Figure: Full per-synapse telemetry of all `96 W(3)` hidden-layer weights (`8 rows x 6 cols` MSB + `8 rows x 6 cols` LSB) during `R8dc_fix`, verifying that active data rows `0..5` stay bounded inside `±25 LSB` while frozen temporal clock staircase rows `6..7` (`±40 LSB`, dashed curves) remain untouched.*

    ![Hot-Phase Convergence Trajectories Across R1dc_fix..R8dc_fix](FPGA_code/docs/figures/fig_card1_bs_comp_hot_convergence.png)
    *Figure: Detrended warm closed-loop convergence trajectories comparing all 8 optimization rounds, illustrating rapid thermal drift rejection whenever `LR >= 0.05` and balanced `L2` restoring force is active.*

    ![2x2 Factorial Summary & Trend Metrics for Card 1 Bit Slicing](FPGA_code/docs/figures/fig_card1_bs_comp_factorial_summary.png)
    *Figure: 2x2 factorial ENOB and mean loss summary (`Cold ON/OFF = 9.45 b`, `Warm ON = 7.19 b` vs. `Warm OFF = 5.66 b`) paired with detrended optimization scores.*

    ![Champion R7dc_fix Full 180-Weight Telemetry Across P1..P6](FPGA_code/docs/figures/fig_card1_r7dc_fix_lr0p055_l2_2048_mom0p85_cl75_w8_w3_all_weights.png)
    *Figure: Complete 180-synapse weight trajectories (`84 W(8)` + `96 W(3)`) for the global short-run champion `R7dc_fix ★` (`LR=0.055, L2=2048, Mom=0.85, Clamp=±75 LSB`, Composite Score `+2.665`) across all 6 Cold+Warm phases (`P1..P6`).*

  - **4. Official Comprehensive & Per-Round Reports:**
    - [📄 `INVERTED_MAML_CARD1_BIT_SLICING_THERMAL_STRESS_FHP_COMPREHENSIVE_REPORT.pdf`](FPGA_code/docs/INVERTED_MAML_CARD1_BIT_SLICING_THERMAL_STRESS_FHP_COMPREHENSIVE_REPORT.pdf) (Complete 13-page Card 1 Bit-Slicing & FHP Comprehensive Report, with Markdown version [here](FPGA_code/docs/INVERTED_MAML_CARD1_BIT_SLICING_THERMAL_STRESS_FHP_COMPREHENSIVE_REPORT.md))
    - Per-round 2-page 180-weight reports: [R8dc_fix (13-min Verify)](FPGA_code/docs/INVERTED_MAML_CARD1_R8DC_FIX_LR0P055_L2_2048_MOM0P85_CL75_THERMAL_SLICING_REPORT.pdf) · [R7dc_fix ★ (Optimum `+2.665`)](FPGA_code/docs/INVERTED_MAML_CARD1_R7DC_FIX_LR0P055_L2_2048_MOM0P85_CL75_THERMAL_SLICING_REPORT.pdf) · [R6dc_fix](FPGA_code/docs/INVERTED_MAML_CARD1_R6DC_FIX_LR0P055_L2_1792_MOM0P80_CL90_THERMAL_SLICING_REPORT.pdf) · [R5dc_fix](FPGA_code/docs/INVERTED_MAML_CARD1_R5DC_FIX_LR0P055_L2_1792_MOM0P85_CL85_THERMAL_SLICING_REPORT.pdf) · [R4dc_fix](FPGA_code/docs/INVERTED_MAML_CARD1_R4DC_FIX_LR0P05_L2_1792_MOM0P85_CL70_THERMAL_SLICING_REPORT.pdf) · [R3dc_fix](FPGA_code/docs/INVERTED_MAML_CARD1_R3DC_FIX_LR0P02_L2_2560_MOM0P80_CL70_THERMAL_SLICING_REPORT.pdf) · [R2dc_fix](FPGA_code/docs/INVERTED_MAML_CARD1_R2DC_FIX_LR0P035_L2_1536_MOM0P85_CL75_THERMAL_SLICING_REPORT.pdf) · [R1dc_fix](FPGA_code/docs/INVERTED_MAML_CARD1_R1DC_FIX_LR0P03_L2_1024_MOM0P90_CL75_THERMAL_SLICING_REPORT.pdf)
    - Verified parameter registry & locked R1 DC calibration: [`FPGA_code/config/bit_slicing_hyperparams.json`](FPGA_code/config/bit_slicing_hyperparams.json), [`FPGA_code/config/r1_dc_cal_fixed.json`](FPGA_code/config/r1_dc_cal_fixed.json)

  - **5. Live Hardware Demo Example: Multi-Stage Thermal Stress & Bit-Slicing (2026-11-14):**

    **Section 6: Live Hardware Demo Execution & Multi-Stage Thermal Stress Benchmark:**
    - **Target Hardware:** Card 1 (`Trion T120F324` Master SoC + `Trion T20F256` Coprocessor, **`1k / 2.2k` Passive Summing Attenuator**)
    - **Firmware:** `T120_SOC_ETH_FW v2.2-MAML (SW Build Nov 14 2026 10:15:16)`, `HW_LOGIC: 0x20261030`
    - **Analog Architecture:** Dual-2T1C MOS Triode Differential Multipliers (M33 6x6, M3 8x6, M8 7x6) with Hadamard Attenuator Network

    This one-click demo performs a live multi-stage thermal stress and analog bit-slicing demonstration on Card 1 silicon, transitioning from ambient cold baseline through moderate heating (30% PWM) up to heavy thermal stress (40% PWM).

    **1. Start of Live GUI Monitor:**  
    In terminal 1, launch the live real-time visual monitor:
    ```bash
    /home/olle/anaconda3/bin/python gui/bit_slicing_live_gui.py
    ```
    *(Runs on X11 display, plotting combined 8-bit ENOB, MSB/LSB individual precision, total squared loss, and real-time W(8) and W(3) envelope trajectories with color-coded regulation regimes).*

    **2. Start of Live Hardware Demo:**  
    In terminal 2, launch the automated demo runner:

    - *Option A: Standard Full 14-Phase Demo (7.0 min active time, 30s per phase)*
      ```bash
      /home/olle/anaconda3/bin/python FPGA_code/scripts/run_demo.py
      ```

    - *Option B: Fast Audience Demo (3.5 min active time, 15s per phase)*
      ```bash
      /home/olle/anaconda3/bin/python FPGA_code/scripts/run_demo.py --phase-sec 15 --cooldown-sec 15
      ```

    **3. Demo Phase Schedule & Thermal Dynamics:**  
    The demo executes a 14-phase sequence across 4,702 sample pairs:
    1. **Cold Baseline (Phases 1–2, 0% Heat):** Phase 1 (Regler ON, 30s) & Phase 2 (Regler OFF, 30s) at ambient 25 °C establishing unheated reference (~8.6–8.7 bits).
    2. **Stage 1: Moderate Thermal Stress (Phases 3–8, 30% PWM Heater):** 6 alternating toggles (3 ON / 3 OFF) à 30s. The Inverted MAML loop tracks the gradual thermal drift, holding precision steady at 8.0–8.7 bits and lifting precision by +0.78 bits over free drift.
    3. **Stage 2: Intense Thermal Stress (Phases 9–14, 40% PWM Heater):** 6 alternating toggles (3 ON / 3 OFF) à 30s. When regulation is disabled, thermal drift accelerates loss past 103,000 LSB² (dropping uncompensated ENOB down to 5.7 bits). Each time regulation engages (e.g. Phase 13), precision instantly steps up by **`+1.25 bits`** and loss drops by **`1.87x`** (from 85k down to 54k LSB²), strictly bounded at ±90 LSB without saturation or clipping.

    **4. Empirical Visualizations from Live Demo (Round 20):**

    ![Round 20 Demo Timeline](FPGA_code/docs/figures/fig_card1_r20_lr0p055_l2_1920_mom0p85_cl90_thermal_slicing.png)
    *Figure: Full 4-panel telemetry (Combined ENOB, Loss, W8 bounds, and W3 clock/data envelope) across all 14 phases showing immediate step-response whenever regulation is enabled.*

    ![Round 20 All 180 Weights](FPGA_code/docs/figures/fig_card1_r20_lr0p055_l2_1920_mom0p85_cl90_w8_w3_all_weights.png)
    *Figure: Complete 180-synapse weight trajectories (`84 W(8)` + `96 W(3)`) across 4,702 sample pairs, demonstrating smooth column-3 compensation within ±90 LSB clamp.*

    **5. Demo Report Documentation:**  
    - [📄 `INVERTED_MAML_CARD1_R20_LR0P055_L2_1920_MOM0P85_CL90_THERMAL_SLICING_REPORT.pdf`](FPGA_code/docs/INVERTED_MAML_CARD1_R20_LR0P055_L2_1920_MOM0P85_CL90_THERMAL_SLICING_REPORT.pdf) (Complete 2-page publication report for Round 20 Live Demo, with Markdown version [here](FPGA_code/docs/INVERTED_MAML_CARD1_R20_LR0P055_L2_1920_MOM0P85_CL90_THERMAL_SLICING_REPORT.md))

- **2026-12-11 (Evening Update — `8.975 bit·ms` Breakthrough, `U1$CBB1.4` `12.2×` Attenuation Compensation & `C10` Champion Hyperparameters):**
  - **Compensating `U1$CBB1.4` Attenuation (`-270 Ω / 3.3 kΩ = -0.0818×`, `12.2×` attenuation):** Following the `r28` sign-fix (`11/11` blocks positive `Δ(M3)`), an all-day 5-campaign sweep (`r27`–`r31`, 53 blocks, `150,546` pairs) revealed that `U1$CBB1.4` not only inverted `ADC(45)` but also attenuated `sens_m3` by `12.2×`. Boosting `M(3)`'s learning rate by **`4×`** (`m3_grad_shift = 4`) and lowering `M(3)`'s L2 to **`0.125×`** (`m3_l2_scale_q8 = 32`) balanced both layers (`±30 / ±31 LSB`, zero rail clamping) and unlocked **`FRZ = 8.975 bit·ms`** (`+3.560 bit·ms` lift, **`Δ(M3) = +3.307 bit·ms`** in `r29:C10`). On the wide `2.0 ms` nonlinear window (`[4.50..6.50 ms]`, `r31:W06`), unleashing `M(3)` jumped ENOB from `5.728` (`M(8)`-only `+0.40`) to **`7.747 bit·ms` (`+2.461` lift, `Δ(M3) = +2.547 bit·ms`)** — proving true 2-layer nonlinear compensation.
  - **New Default `C10` Champion Hyperparameters (`r32` live verification):**
    - `LR = 0.035`, `L2 = 640`, `Momentum = 0.50`, `K = 4` (mini-batch), `M(3) LR = 4×` (`m3_grad_shift = 4`), `M(3) L2 = 0.125×` (`m3_l2_scale_q8 = 32`), `Clamp = ±90 LSB`, `Refclk` staircase (`R6/R7`) locked (`0x00u` → `0 LSB` drift).
  - ![Live r32 C10 Champion Monitor (~8.9-9.0 bit-ms)](FPGA_code/docs/figures/fig_20261211_r32_c10_champion_9bit_live_gui.png)
    *Figure: Live `r32` (`C10` Champion) 5-Strata `[5.00..6.00 ms]` monitor on Card 2 (`60%` heat) — rock-solid convergence to **`~8.9–9.0 bit·ms`**, with a massive **`~3.1 bit·ms` cliff drop** at the magenta `M3 CENTERED` ablation line (`T = 11.5 min`) proving Layer-1 `M(3)` dominance, and rapid `~1.5 s` self-healing after a single transient kick at `T = 14.13 min`.*
  - **Reports (`r27`–`r33`) & New `C10` Champion Release Package:**
    - [📄 `INVERTED_MAML_CARD2_R33_9BIT_M3CLAMP90_5BLOCK_REPORT.pdf`](FPGA_code/docs/INVERTED_MAML_CARD2_R33_9BIT_M3CLAMP90_5BLOCK_REPORT.pdf) ([Markdown](FPGA_code/docs/INVERTED_MAML_CARD2_R33_9BIT_M3CLAMP90_5BLOCK_REPORT.md)) — **NEW 9-page report (`M(3)` clamp raised to `±90 LSB`)** breaking **`9.034 bit·ms`** (`9.023 ± 0.015 bit·ms` across all 5 blocks, `Δ(M3)` up to `+2.953 bit·ms`, completely unclamped `±35 LSB` in both layers, all 180 colored weights).
    - [📄 `INVERTED_MAML_CARD2_R32_C10_CHAMPION_5BLOCK_REPORT.pdf`](FPGA_code/docs/INVERTED_MAML_CARD2_R32_C10_CHAMPION_5BLOCK_REPORT.pdf) ([Markdown](FPGA_code/docs/INVERTED_MAML_CARD2_R32_C10_CHAMPION_5BLOCK_REPORT.md)) — Complete 9-page `R28`-style publication report for the 5-block `C10` Champion run (`2.5 min TRN / 1 min FRZ / 1 min M3C`), achieving **`8.942 ± 0.004 bit·ms` steady-state Frozen ENOB** (`B03=8.944`, `B04=8.945`, `B05=8.937`, `Δ(M3) = +1.53..+1.73 bit·ms`, `0 LSB` Refclk drift) with all 180 colored weights, Patent `Fig 1`, FHP `Fig 8`, and EasyEDA `U1$CBB1.4` schematic.
    - [📄 `INVERTED_MAML_CARD2_ALLDAY_R27_TO_R31_MASTER_REPORT.pdf`](FPGA_code/docs/INVERTED_MAML_CARD2_ALLDAY_R27_TO_R31_MASTER_REPORT.pdf) ([Markdown](FPGA_code/docs/INVERTED_MAML_CARD2_ALLDAY_R27_TO_R31_MASTER_REPORT.md)) — 5 campaigns (`r27`–`r31`), 53 blocks, `150,546` pairs.
    - [📦 `Release_20261211_Card2_C10_Champion_9Bit_2Layer/`](FPGA_code/releases/Release_20261211_Card2_C10_Champion_9Bit_2Layer/) — Complete software package with the new `C10` Champion hyperparameters (`LR=0.035, L2=640, Mom=0.50, K=4, M3 LR=4×, M3 L2=0.125×`), T120 firmware source, runner/report scripts, figures, and both PDF reports.

- **2026-12-11 (Live `r28` Verification of Layer-1 `M(3)` Sign-Fix, EasyEDA `U1$CBB1.4` Schematic Proof, Architectural Hypothesis & `Release_20261211` Package):**
  - **Root Cause Confirmed on Physical Silicon (`U1$CBB1.4` Inverting Stage `R13 = 3.3 kΩ`, `R14 = 270 Ω`):**
    - After negating Equation 7 (`prod = -(sens_m3[i][j] * dx8[j])`) in `FPGA_code/sw/t120_master/src/maml_platform.c` to compensate for the inverting op-amp buffer `U1$CBB1.4` (`SIG_OUT_Y = -(270 Ω / 3.3 kΩ) · SIG_OUT_FULL = -0.0818×` feeding `ADC(45)`), the live `r28` verification run (following a 10-minute idle temperature stabilization, continuous 60% heat, `[5.00..6.00 ms]`, locked `Refclk` staircase `0 LSB` drift) immediately flipped **`Δ(M3) = FRZ - M3C`** from negative in `r27` (`-0.046` to `-0.271 bit·ms`) to **strictly positive in 5 out of 5 completed blocks (`B01–B05`, `+0.149` to `+0.218 bit·ms`)**.
    - At identical PCB temperatures (`OFF = 5.443` / `5.015 bit·ms`), total Frozen Hold ENOB jumped by **`+0.40` to `+0.76 bit·ms`** (e.g., `B03`: `6.724 → 7.487 bit·ms`, **`+2.472 bit·ms` lift**) with ultra-quiet `M(3)` weights (`std = 0.08–0.11 LSB`) and zero `M(8)` rail clamping (`max = 40–46 LSB`).
  - ![EasyEDA SIGMOID_CELL U1$CBB1.4 Inverting Stage](FPGA_code/docs/figures/fig_20261211_sigmoid4_u1cbb1_4_inverting_stage.png)
    *Figure: EasyEDA `SIGMOID_CELL` schematic showing `SIG_OUT_FULL` (`U1$CBB1.2` pin 7 → `MATRIX(8)`) vs. `SIG_OUT_Y` (`U1$CBB1.4` pin 14 → `ADC(45)`) through the inverting stage `R13 = 3.3 kΩ`, `R14 = 270 Ω` (`-0.0818×`).*
  - ![Live r28 Monitor Capture (16,721 pairs, B01–B05)](FPGA_code/docs/figures/fig_20261211_r28_live_gui_5blocks_m3_signfix.png)
    *Figure: Live running 5-Strata Temporal Area ENOB Lift Monitor during `r28` (`16,721` pairs, `B01–B05`) — every magenta dash-dot line (`M3 CENTERED / M8 ONLY, LR = 0`) now shows a clear, repeatable ENOB step DOWN when Layer 1 `M(3)` is zeroed.*
  - **Working Hypothesis (Olle Welin):** Layer 1 `M(3)` now demonstrably contributes causal precision lift (`+0.15` to `+0.22 bit·ms`), but the **largest, dominant share of compensation** in this 6×6 prototype is likely **linear and DC-offset compensation performed by Layer 2 `M(8)`** (together with the fixed `±40 LSB` `M(3)` `R6/R7` temporal clock staircase). This is expected because dynamic hardware DC-offset calibration is intentionally omitted on this prototype — dedicated **analog DC-offset cancellation circuitry** is planned for the next-generation **16×16 hardware board**. On the current 6×6 hardware, `M(3)` data rows (`R0–R5`) most likely refine **smaller fine-detail / higher-order residuals** on top of `M(8)`'s primary offset correction.
  - **Critical & Skeptical Engineering Stance:** This is a complex mixed-signal machine and must continue to be examined with critical, skeptical eyes. Because Olle has not yet audited every line of the C firmware and Python control stack personally, other subtle pitfalls or incorrect assumptions may still exist. **Systematic hyperparameter tuning, deeper code auditing, and further hardware testing will continue.**
  - **Comprehensive Report & Dated Software Release Package (`2026-12-11`):**
    - [📄 `INVERTED_MAML_CARD2_R28_M3_SIGNFIX_ANALYSIS_REPORT.pdf`](FPGA_code/docs/INVERTED_MAML_CARD2_R28_M3_SIGNFIX_ANALYSIS_REPORT.pdf) ([Markdown](FPGA_code/docs/INVERTED_MAML_CARD2_R28_M3_SIGNFIX_ANALYSIS_REPORT.md)) — Full analysis including `r27` vs `r28` comparison, `U1$CBB1.4` schematic, live running GUI capture, and all 180 colored weight trajectories (`M(8)` & `M(3)` MSB/LSB).
    - [📦 `Release_20261211_Card2_M3_SignFix_U1CBB1_4_R28/`](FPGA_code/releases/Release_20261211_Card2_M3_SignFix_U1CBB1_4_R28/) — Complete dated software package (T120 C firmware source, Python 2-hour sweep & report scripts, Live GUI, figures, and reports).

- **2026-12-10 (2-Hour 11-Block 60% Heat Sweep `r27` & Critical Hardware Polarity Discovery: `ADC(45)` Inverting Buffer `U1$CBB1.4`):**
  - **2-Hour Systematic Parameter & Oscillation Sweep (`r27`, `33,538` pairs, `1h 56m`, 60% Heat, `[5.00..6.00 ms]`):**
    - Verified firmware derivative synchronization (`maml_execute_strata_batch` holds each vector `X` constant inside a single crystal-locked `10.000 ms` Verilog frame — zero cross-cycle mixing) and locked the `M(3)` `R6/R7` temporal `Refclk` staircase strictly fixed (`0x00u` train masks → **`0 LSB` drift** across all 11 blocks).
    - **Sawtooth Oscillation Damping Solved:** Lowering momentum (`0.90 → 0.50`) and using mini-batching (`K = 2, 4` via `MAML_CMD_BATCH_STEP`) crushed active-training weight oscillation by **4–7×** (`M3 std: 0.18 → 0.04 LSB`, `M8 std: 1.89 → 0.46 LSB`). Peak frozen ENOB was reached in **`B10`** (`LR=0.055, L2=1920, Mom=0.90, K=4, M3=0.5×`: **`FRZ = 7.290 bit·ms`**, **`+2.681 bit·ms` lift** over `OFF = 4.608`), while **`B11`** (`LR=0.035, L2=960, Mom=0.50, K=4, M3=0.5×`) achieved **`+2.243 bit·ms` lift** with ultra-quiet weights (`M8 std = 0.66 LSB`, `max = 61 LSB`, zero rail clamping).
    - Complete 5-page report & figures: [📄 `INVERTED_MAML_CARD2_2H_SWEEP_60PCT_R27_REPORT.pdf`](FPGA_code/docs/INVERTED_MAML_CARD2_2H_SWEEP_60PCT_R27_REPORT.pdf) ([Markdown](FPGA_code/docs/INVERTED_MAML_CARD2_2H_SWEEP_60PCT_R27_REPORT.md)).
  - **ROOT CAUSE DISCOVERED — `M(3)` Gradient Sign Inversion from EasyEDA `U1$CBB1.4` Inverting Buffer:**
    - Across **10 out of 10 thermally warm blocks (`B02–B11`)**, zeroing `M(3)` data rows (`M3C`) *improved* ENOB compared to keeping `M(3)` frozen (`Δ(M3) = -0.038` to `-0.271 bit·ms`), with larger `M(3)` movement (`B03`, `L2=960`) causing the largest degradation (`-0.271 bit·ms`).
    - Cross-checking `maml_platform.c` (Eq. 7, line 1296) against the EasyEDA PCB schematic (`The ATOMIC TRIAD` + `SIGMOID_CELL`) revealed the exact physical hardware cause: **`MATRIX(8)`** is driven by **`SIG_OUT_FULL`** (`U1$CBB1.2` pin 7), whereas **`ADC(45)`** measures **`SIG_OUT_Y`** (`U1$CBB1.4` pin 14), which is an **inverting amplifier stage** (`-R14/R1 = -2.7k/3.3k = -0.82×`). Consequently, `sens_m3[i][j]` demodulated on `ADC(45)` has the **exact opposite sign (`-1×`)** of `∂(SIG_OUT_FULL_j)/∂V_i^PTU`, causing Layer 1 `M(3)` to perform **gradient ascent** (walking uphill on the loss surface) while fighting L2 weight decay!
    - **Firmware Fix Applied:** Negated the Eq. 7 product (`prod = -((int32_t)sens_m3[i][j] * dx8[j])`) in `FPGA_code/sw/t120_master/src/maml_platform.c` to compensate for `U1$CBB1.4` inversion (ready for immediate hardware A/B verification of positive `Δ(M3)`).

- **2026-12-09 (Layer-1 `M(3)` 75%-Ablation Split, Serious Eq. 6 Sign Bug, Bias-Cell Run `r26` & Open Scientific Questions):**
  - **Serious Layer-1 (`M(3)`) Sign Bug Identified (`maml_platform.c`):** Splitting the frozen `LR = 0` hold window into two halves — `50–75%` (`FRZ`: `M3 + M8` frozen) vs. `75–100%` (`M3C`: `M3` data rows `0..5` centered to `0` while keeping the `M3` rows `6..7` `±40 LSB` temporal clock staircase and frozen `M8` weights) — revealed that in prior runs, zeroing `M3[0..5]` actually *improved* ENOB slightly (`P5/P7/P11/P13` under `90%` heat). Code audit of `FPGA_code/sw/t120_master/src/maml_platform.c` (line 1264) uncovered a serious deviation from **Patent Equation 6**: `if (num < 0) num = -num;` had been inserted into the `sigma2_slope[j]` calculation, stripping the physical sign of $x_k^{(8)} \cdot s_{k,j}$. Removing `abs(num)` and using a smooth signed clamp (`2048 + ((num << 13) / denom)` in `[0, 16384]`) eliminated the sign distortion and restored consistent positive `M(3)` contributions (`+0.05` to `+0.19 bit·ms` across hot phases in `r25` and `r26`).
  - **80% Heat + Active Bias/Ref Cell Training (`r26`, `6,046` pairs):** Enabling bias/reference row training (`M3 R6/R7 = 0x3F`, `M8 R6 = 0x3F`, `5×` L2 anchor) demonstrated strong `M(8) R6 (Bias)` participation (up to `±41 LSB` in `P11`, lifting ENOB Area to **`7.31 / 7.35 bit·ms`** vs `P10 OFF = 5.67 bit·ms`, **`+1.64..+1.68 bit·ms`** lift) and positive `M(3)` contributions in `P5` (`+0.118`), `P7` (`+0.052`), `P9` (`+0.079`), and `P13` (`+0.185 bit·ms`). Complete 5-page report with all 180 colored weights and 50%/75% break lines: [📄 `INVERTED_MAML_CARD2_TEMPORAL_5TO6MS_BIAS_TRAIN_80PCT_R26_REPORT.pdf`](FPGA_code/docs/INVERTED_MAML_CARD2_TEMPORAL_5TO6MS_BIAS_TRAIN_80PCT_R26_REPORT.pdf) ([Markdown](FPGA_code/docs/INVERTED_MAML_CARD2_TEMPORAL_5TO6MS_BIAS_TRAIN_80PCT_R26_REPORT.md)).
  - **Open Questions & Honest Status (Layer 1 Verification, Run-to-Run Variance & Deferred MAML Outer Loop):**
    - **Layer 1 (`M(3)`) Still Requires Deep Verification:** While `M(8)` + the `M(3)` temporal clock staircase (`R6–R7`) + `M(8)` Bias (`R6`) clearly deliver `>90%` of the observed thermal-drift compensation, many questions remain regarding **Layer 1 (`M(3)` data rows `0..5`)**. A thorough line-by-line review of the C firmware (`maml_platform.c`) and targeted nonlinear X-dependent hardware benchmarks are still needed to definitively verify true 2-layer neural network feature learning in `M(3)`.
    - **Run-to-Run ENOB Variability Across Restarts:** Noticeable differences in absolute ENOB and convergence trajectories still occur between restarts (likely driven by residual PCB temperature during Cold DC Calibration, stochastic SGD initialization/noise, and local minima). Quantifying and eliminating this restart-to-restart variance is a top priority.
    - **MAML Outer Loop (`Ref 40/41 → 42`) Not Tested Yet:** No outer-loop MAML meta-training (second-order or emulated hardware state adaptation) has been tested yet. Outer-loop MAML testing is intentionally deferred until all inner-loop 2-layer details, firmware math, and run-to-run repeatability are fully understood and verified.

- **2026-12-06 (Card 2 `1k / 1k` 5-Strata Temporal Compensation `[5.00 .. 6.00 ms]`, True 2D Area Integrals & Live GUI Monitor):**
  - **Temporal Proprioception Across Leaky 2T1C Capacitors:** Extended closed-loop bit-slicing + 50% midpoint weight freezing (`LR = 0`) from a single `5.0 ms` snapshot to **5 simultaneous temporal strata `[5.00, 5.25, 5.50, 5.75, 6.00 ms]`** (`ΔT = 1.00 ms`) across the exact `10.0 ms` capacitor refresh cycle, integrating squared error directly inside the T120 hardware frame engine (`u[29] / 6.0`) to measure **ENOB Area (`bit·ms`)** and **Loss Area (`LSB²·ms`)**.
  - **Verified Cool-Start Silicon Results (`6,038` pairs, `0` frozen weight diffs across all 180 weights):**
    - **Hot Cycle 5 (`P10 OFF` vs `P11 ON Frozen`):** Timeline ENOB Area **`7.09 bit·ms`** vs **`5.44 bit·ms`** (**`+1.66 bit·ms`** lift, **`2.05×`** Loss Area reduction from `109,458` to `53,514 LSB²·ms`); matching the frozen 2D temporal profile (**`+1.65 bit·ms`** lift, **`2.10×`** Loss Area reduction).
    - **Late-Stage Thermal Hold (`P13 ON Frozen` vs `P14 OFF`):** **`7.34 bit·ms`** vs **`5.30 bit·ms`** (**`+2.04 bit·ms`** lift, **`2.38×`** Loss Area reduction from `117,773` to `49,424 LSB²·ms`).
  - ![Card 2 5-Strata Temporal Live GUI Monitor](FPGA_code/docs/figures/fig_temporal_5strata_live_gui_capture.jpg)
  - *Figure: Real-time 5-Strata Temporal Area ENOB Lift Monitor GUI (`6,031+` pairs) — Green: Training ON (Active); Yellow Dashed: Frozen Trained Weights (`LR = 0`); Red: Reglering OFF (Center), showing `+1.65 bit·ms` 2D ENOB Area Lift across `[5.00 .. 6.00 ms]`.*
  - **Complete 9-Page Technical Report (including Oscilloscope `10.0 ms` Refresh Proof & All 180 Colored Weight Trajectories):** [📄 `INVERTED_MAML_CARD2_TEMPORAL_5TO6MS_TECHNICAL_REPORT.pdf`](FPGA_code/docs/INVERTED_MAML_CARD2_TEMPORAL_5TO6MS_TECHNICAL_REPORT.pdf) ([Markdown](FPGA_code/docs/INVERTED_MAML_CARD2_TEMPORAL_5TO6MS_TECHNICAL_REPORT.md))
  - **Exact Terminal Commands (`5.00 .. 6.00 ms` Temporal Compensation + Live GUI):**
    ```bash
    # Terminal 1 — Live GUI (Training ON / Frozen LR=0 / Reglering OFF + 2D Area Lift)
    /home/olle/anaconda3/bin/python FPGA_code/temporal_5strata/temporal_5strata_live_gui.py

    # Terminal 2 — 5-Strata [5.00 .. 6.00 ms] Temporal Bit-Slicing + 60% Heat + 50% Freeze
    /home/olle/anaconda3/bin/python FPGA_code/temporal_5strata/run_temporal_5strata_bitslicing.py \
      --ip 192.168.1.50 \
      --t-min-us 5000 --t-max-us 6000 --num-strata 5 \
      --cold-duration-sec 30 --on-duration-sec 120 --off-duration-sec 30 \
      --stage1-phases 6 --stage1-duty-pct 60 --stage2-phases 6 --stage2-duty-pct 60 \
      --lr 0.055 --l2-reg 1920 --momentum 0.90 --clamp 90 \
      --freeze-midpoint 0.5 --freeze-avg-window 10 \
      --out-json FPGA_code/logs/bit_slicing/card2_temporal_5strata_5to6ms_integral_frz50_r20_2.json
    ```

- **2026-11-29 (Card 2 `1k / 1k` 50/50 Summing & Midpoint Weight Freeze Validation — `frz50_v2`):**
  - **Test Setup & Telemetry:** Executed an `8,739`-pair thermal stress run (`60%` PWM, `120 s ON / 30 s OFF`) on **Card 2** using the matched **`1k / 1k` (50/50)** summing attenuator and full-rank **`2×8` Sylvester $H_8$** Hadamard engine (`LR = 0.055`, `L2 = 1920`, `Momentum = 0.90`, `Clamp = ±90 LSB`, `K = 1`, `HW_LOGIC: 0x20261128`, `T120_SOC_ETH_FW v2.2-MAML`), freezing compensation weights to a **10-point moving average (`LR = 0`)** at the midpoint (`50%`) of each `ON` phase (`send_binary_reliable` UDP retries guaranteeing `0` frozen weight spikes).
  - **Results:** Achieved a record composite stability score of **`+4.183`** with **`+1.19 b`** weighted mean warm ENOB lift (averaging **`8.97 b`** in `P3` and holding **`8.22 b`** late / `8.23 b` frozen mean in `P11` after weight freeze) and **`1.94×`** total squared loss reduction (`0.20 b` steady jitter, `1.00` recovery).
  - ![Card 2 1k/1k Midpoint Weight Freeze Thermal Bit-Slicing](FPGA_code/docs/figures/fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_v2_r20_lr0p055_l2_1920_mom0p90_cl90_thermal_slicing.png)
  - ![Card 2 1k/1k Midpoint Weight Freeze All 180 Weights](FPGA_code/docs/figures/fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_frz50_v2_r20_lr0p055_l2_1920_mom0p90_cl90_w8_w3_all_weights.png)
  - *Figures: Card 2 (`1k / 1k` 50/50 summing) `R20` thermal stress run with 50% midpoint weight freeze (dashed blue lines), demonstrating flat ENOB retention after `LR = 0` and spike-free constant trajectories across all `180` (`84 W(8) + 96 W(3)`) weights.*
  - **Key Architectural Conclusions:**
    1. **Decoupled Dual-Bandwidth Operation:** The forward inference payload path can operate at **high bandwidth**, while the controller adaptation loop can operate at **low bandwidth** (intermittent or duty-cycled bursts) without sacrificing steady-state accuracy.
    2. **True Physical Error Modeling in $M(33)$:** Holding a flat ENOB plateau after freezing the weights (`LR = 0`) proves that the analog neural compensation network ($M_3 \to \text{Sigmoid} \to M_8$) has converged on a genuine physical inverse model of the underlying non-linearities and thermal skews in $M(33)$, rather than chasing sample-by-sample noise.
    3. **Event-Driven Adaptation for Fast Thermal Transients:** Continuous controller updates are not required during thermally stable periods; active FHP adaptation is primarily needed when the thermal load changes rapidly (e.g., sudden compute bursts), after which weights can be frozen to save power and eliminate carrier ripple.
  - **Report & Data Log:** [📄 `INVERTED_MAML_CARD2_1K1K_60PCT_4XON_EXTHAD_FIXED_BIAS_REF_FRZ50_V2_R20_THERMAL_SLICING_REPORT.pdf`](FPGA_code/docs/INVERTED_MAML_CARD2_1K1K_60PCT_4XON_EXTHAD_FIXED_BIAS_REF_FRZ50_V2_R20_THERMAL_SLICING_REPORT.pdf) ([Markdown](FPGA_code/docs/INVERTED_MAML_CARD2_1K1K_60PCT_4XON_EXTHAD_FIXED_BIAS_REF_FRZ50_V2_R20_THERMAL_SLICING_REPORT.md))

- **2026-11-28 (Card 2 `1k / 1k` Extended `2×8` Orthogonal Sylvester $H_8$ Hadamard: Frozen Staircase Bias/Ref Champion `R20` & Configurable Bias/Ref Masks):**
  - **Hardware & Attenuator Configuration:** **Card 2** (`Trion T120F324` Master SoC + `Trion T20F256` Coprocessor) equipped with the symmetric **`1k / 1k` (50/50) passive summing attenuator**.
  - **Architectural Upgrade (`HW_LOGIC: 0x20261128`, `v2.2-MAML`):** Expanded the T120 autonomous Hadamard ROM (`t120_inter_fpga_bridge.sv`, `t120_analog_io_ctrl.sv`) from the `2×7` (14-pulse) Simplex table to a **full-rank `2×8` (16-pulse) orthogonal Sylvester $H_8$ engine** ($H_8^T H_8 = 8 I_8$), extracting simultaneous gradients across all **`8×6` rows of `M(3)`** and all **`7×6` rows of `M(8)`**. Firmware `maml_platform.c` exposes per-column 6-bit train/freeze masks (`g_m3_r6_train_mask`, `g_m3_r7_train_mask`, `g_m8_r6_train_mask`) so Bias and Reference rows can be selectively trained or anchored onto the `±40 LSB` staircase without re-synthesizing the FPGA.
  - **Active Champion Hyperparameters & Clamp (`R20`, `7,678` pairs, `16.0 min`, `60%` PWM `120s ON / 30s OFF`):**
    - **`LR = 0.055`**, **`L2 = 1920`** (`1×` M3, `1×` M8, `5×` Bias/Ref), **`Momentum = 0.90`**, **`Clamp = ±90 LSB`**, **`K = 1` (Online 2-Beat Bit-Slicing)**, preceded by a mandatory **`3-minute` cooldown** and locked `25 °C` Fresh Cold DC Calibration.
    - **Bias/Ref Policy:** `g_m3_r6_train_mask = 0x00`, `g_m3_r7_train_mask = 0x00`, `g_m8_r6_train_mask = 0x00` (frozen `±40 LSB` complementary staircase on `M(3)` Rows 6–7, `0` on `M(8)` Row 6).
  - **Key Experimental Findings (`2026-11-28`, Card 2 `1k / 1k`):**
    1. **Champion `R20` Frozen Staircase Bias/Ref (`b876b90`, `LR = 0.055`, `L2 = 1920`, `Mom = 0.90`, `Clamp = ±90 LSB`):** Best Card 2 `1k/1k` result to date — **`+0.97 b`** warm steady ENOB lift (`6.49 b` OFF → `7.56 b` ON, peak **`8.47 b`**), **`1.54×`** loss cut, **`+1.02 b`** intra-phase hot climb (`P13`), **`0.19 b`** steady jitter, and thermal stability score **`+3.093`**, with clean synchronous square-wave step-ups on **both MSB and LSB slices**.
    2. **Hybrid `3/6` M(3) Bias + Fixed Staircase Ref (`e8f7630`, `LR = 0.055`, `Mom = 0.90`, `5×` bias L2):** **`+0.87 b`** lift, **`1.52×`** loss cut, **`+1.01 b`** hot climb, score **`+3.078`**.
    3. **Trainable `8×6 / 7×6` Low L2 (`60f8d12`, `L2 = 960`, `Mom = 0.90`):** Reached **`8.30–8.58 b`** in `P13` (`+0.54 b` lift, **`1.63×`** loss cut, score `+2.296`); adding `5×` bias/ref L2 (`d7e55e9`, `LR = 0.08`) improved lift to **`+0.73 b`** (score `+2.448`).
  - ![Card 2 1k/1k R20 Extended 2x8 Hadamard Frozen Staircase Timeline](FPGA_code/docs/figures/fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_r20_lr0p055_l2_1920_mom0p90_cl90_thermal_slicing.png)
  - ![Card 2 1k/1k R20 All 180 Weights Trajectory](FPGA_code/docs/figures/fig_card2_1k1k_60pct_4xon_exthad_fixed_bias_ref_r20_lr0p055_l2_1920_mom0p90_cl90_w8_w3_all_weights.png)
  - *Figures: Card 2 (`1k / 1k`, `60%` PWM `120s ON / 30s OFF`) `R20` (`LR=0.055, L2=1920, Mom=0.90, Clamp=±90 LSB`) performance timeline (`+0.97 b` lift, `1.54×` loss cut, score `+3.093`) and full 180-weight (`84 W(8) + 96 W(3)`) trajectory.*
  - **Comprehensive & Run Reports:** [📄 `INVERTED_MAML_CARD2_1K1K_BIT_SLICING_THERMAL_STRESS_FHP_COMPREHENSIVE_REPORT.pdf`](FPGA_code/docs/INVERTED_MAML_CARD2_1K1K_BIT_SLICING_THERMAL_STRESS_FHP_COMPREHENSIVE_REPORT.pdf) ([Markdown](FPGA_code/docs/INVERTED_MAML_CARD2_1K1K_BIT_SLICING_THERMAL_STRESS_FHP_COMPREHENSIVE_REPORT.md)) | [`R20` Single-Run Report](FPGA_code/docs/INVERTED_MAML_CARD2_1K1K_60PCT_4XON_EXTHAD_FIXED_BIAS_REF_R20_THERMAL_SLICING_REPORT.pdf) | [`3/6` Bias + Fixed Ref Report](FPGA_code/docs/INVERTED_MAML_CARD2_1K1K_60PCT_4XON_EXTHAD_3OF6BIAS_FIXEDREF_R20_THERMAL_SLICING_REPORT.pdf)
  - **How to Run the Latest Card 2 (`1k / 1k`) `R20` Package on Live Silicon (Fresh Cold DC Calibration):**
    ```bash
    /home/olle/anaconda3/bin/python FPGA_code/scripts/run_card1_extended_thermal_sweep.py \
      --cold-duration-sec 30 --on-duration-sec 120 --off-duration-sec 30 \
      --stage1-phases 6 --stage1-duty-pct 60 \
      --stage2-phases 6 --stage2-duty-pct 60 \
      --cooldown-sec 180 --k-batch 1 --lr 0.055 --l2-reg 1920 --momentum 0.90 --clamp 90 \
      --load-dc-calib "" \
      --staircase-json FPGA_code/config/w3_staircase_pattern.json \
      --save-dc-calib FPGA_code/config/card2_manual_dc_cal.json \
      --out-json FPGA_code/logs/bit_slicing/card2_manual_r20.json
    ```

---

### 📦 Verified Release Archives & Reproducibility Packages

Release packages containing synthesized bitstreams (`*.bit`), flash hex (`*.hex`), open-source SystemVerilog HDL, RISC-V C-firmware, and test scripts are archived in [`FPGA_code/releases/`](FPGA_code/releases/):

- [**`Release_20261206_Card2_Temporal_5to6ms_BitSlicing`**](FPGA_code/releases/Release_20261206_Card2_Temporal_5to6ms_BitSlicing/): **Complete Card 2 (`1k / 1k`) 5-Strata Temporal Compensation `[5.00 .. 6.00 ms]` Package (`HW_LOGIC: 0x20261128`, `v2.2-MAML`).** Includes isolated Python runner (`run_temporal_5strata_bitslicing.py`), Live GUI (`temporal_5strata_live_gui.py` with Training ON / Frozen `LR=0` / Reglering OFF vertical zones), report generators, exact terminal command examples, verified `6,038`-pair integral dataset (`+1.66 bit·ms` / `2.05×` in `P10→P11`, `+2.04 bit·ms` / `2.38×` in `P14→P13`, `0` frozen weight diffs), real oscilloscope `10.0 ms` refresh capture, all 5 colored 180-weight trajectory figures, and the complete 9-page Technical Report.

- [**`Release_20261128_Card2_1k1k_60pct_4xON_ExtHad_FixedBiasRef_R20`**](FPGA_code/releases/Release_20261128_Card2_1k1k_60pct_4xON_ExtHad_FixedBiasRef_R20/): **Complete Card 2 (`1k / 1k`) Extended `2×8` Sylvester $H_8$ Hadamard Champion Package (`R20`, `HW_LOGIC: 0x20261128`, `v2.2-MAML`).** Configured with `LR=0.055`, `L2=1920`, `Momentum=0.90`, `Clamp=±90 LSB`, `K=1`, and programmable Bias/Ref train/freeze masks (`g_m3_r6_train_mask`, `g_m3_r7_train_mask`, `g_m8_r6_train_mask` = `0x00` frozen staircase). Includes synthesized `T120F324` `.bit`/`.hex`/`.timing.rpt`, Verilog HDL, C firmware, Python runners/report scripts, and the Card 2 Comprehensive Report (`+0.97 b` lift, `1.54×` loss cut, score `+3.093`).

- [**`Release_20261128_Card2_1k1k_60pct_4xON_ExtHad_8x6_7x6_L2_0p5x_Mom0p90_R20`**](FPGA_code/releases/Release_20261128_Card2_1k1k_60pct_4xON_ExtHad_8x6_7x6_L2_0p5x_Mom0p90_R20/): **Complete Card 2 (`1k/1k`) Extended `2×8` Sylvester $H_8$ Hadamard Package (`8×6` M3 / `7×6` M8 trainable bias+ref, `0x20261128`).** Includes synthesized `T120F324` `.bit`/`.hex`/`.timing.rpt`, Verilog HDL, C firmware (`v2.2-MAML`), Python runners/report scripts, and `8.30–8.58 b` warm ENOB benchmark reports (`L2=960`, `Mom=0.90`).
- [**`Release_20261114_ModeA_Card1_BitSlicing_AntiWindup_Baseline_R1`**](FPGA_code/releases/Release_20261114_ModeA_Card1_BitSlicing_AntiWindup_Baseline_R1/): **Complete Card 1 2-Beat Analog Bit-Slicing (`K=1`), Integrated-L2 Anti-Windup & Locked-DC Thermal Optimization Software Package.** Includes verified `T120F324` bitstreams/hex (`v2.2-MAML`, `0x20261030`), full C firmware + BSP, locked 25 °C DC calibration (`r1_dc_cal_fixed.json`), Python runner with clamp verification (`verify_hw_clamp`), GP tuner, live GUI, all `R1dc_fix..R8dc_fix` 180-weight PDF reports, 13-page FHP Comprehensive Report, and verified telemetry datasets (`Cold 9.45 b`, `R7dc_fix ★ Score +2.665`, `R8dc_fix 13-min +1.16 b Lift / 1.85x LossR`).
- [**`Release_20261108_ModeA_Card2_ThermalStress_Cycling_30pctDuty_1Hz`**](FPGA_code/releases/Release_20261108_ModeA_Card2_ThermalStress_Cycling_30pctDuty_1Hz/): **Complete 20-minute physical thermal stress and active drift rejection benchmark package on Card 2 silicon.** 4 on-board heaters driven at 30% duty cycle (1.0 Hz PWM) in 8.0m ON / 8.0m OFF cycles interleaved with 2.0m ON / 2.0m OFF Mode A SGD across [5.0..5.4 ms] (3,331 epochs). Proves -69.9% error reduction (+1.00 b resolution gain) under cold drift, dynamic headroom expansion to +117 LSB, BJT saturation guard, complete 11-page publication report, full 3,331-epoch dataset, bitstreams, and live monitoring GUI.
- [**`Release_20261107_ModeA_Card2_TimingSolid_VerilogEngine_Comprehensive`**](FPGA_code/releases/Release_20261107_ModeA_Card2_TimingSolid_VerilogEngine_Comprehensive/): Verified crystal-locked 10.000000 ms Verilog Frame Engine benchmark on Card 2 silicon across both [4.5..5.5 ms] and [4.9..5.9 ms] windows. Contains T120/T20 bitstreams, firmware, HDL, and 10-page reports.
- [**`Release_20261106_ModeA_Card2_1000ep_W3_Staircase_K1_PairedAblation`**](FPGA_code/releases/Release_20261106_ModeA_Card2_1000ep_W3_Staircase_K1_PairedAblation/): Verified 1000-epoch benchmark on Card 2 live silicon with crystal-locked 10.0 ms timing, W(3) staircase dynamic calibration, and 1:1 paired-ablation control ($K=1$ Online SGD). Contains clean RISC-V firmware, T120/T20 bitstreams, HDL, Python runner, and 10-page report.
- [**`Release_20261106_ModeA_Card2_1000ep_W3_Staircase_K4_Addon`**](FPGA_code/releases/Release_20261106_ModeA_Card2_1000ep_W3_Staircase_K4_Addon/): Mini-batch $K=4$ variant add-on package (same bitstream & firmware, host batch averaging parameter `--k-batch 4`) with full 1000-epoch dataset, 10-page report, and figures.
- [**`Release_20261106_ModeA_Card2_1000ep_ShiftedWindow_5to6ms_W3_Staircase_K1`**](FPGA_code/releases/Release_20261106_ModeA_Card2_1000ep_ShiftedWindow_5to6ms_W3_Staircase_K1/): 1000-epoch benchmark archive for the shifted temporal window `[5.0 .. 6.0 ms]` on Card 2 silicon ($K=1$ Online SGD). Includes execution script `run_card2_5to6ms.sh`, telemetry dataset, 10-page report, and figures.
- [**`Milestone_1_ModeA_5ms_Verified`**](FPGA_code/releases/Milestone_1_ModeA_5ms_Verified/): Initial Mode A baseline bringup bitstreams and verification logs (1k/5.1k attenuator, $K=20$).
- [**`T20_Custom_Verified`**](FPGA_code/releases/T20_Custom_Verified/): T20 Coprocessor verified configuration and synchronous bus bridge.
- [**`v1.2_bridge_udp_version`**](FPGA_code/releases/v1.2_bridge_udp_version/): Base UDP communication and Master SoC baseline bridge.
- **Note on Nov 4–5 Runs:** Datasets from the November 4–5 benchmark sessions were permanently removed from release archives due to the timing jitter bug and are documented in the [Timing Jitter Investigation Report](FPGA_code/docs/INVESTIGATION_REPORT_TIMING_JITTER_AND_BASELINE_ARTIFACTS.md).
- **Releases Index & Documentation:** [`FPGA_code/releases/README.md`](FPGA_code/releases/README.md)

---



#### Novel Hadamard Carrier Injection Circuit (Patent Pending Fig 8)
![](Fig8_Hadamard_carrier_injection_circuit.png)

*Fig 8 from patent application: Novel perturbation carrier injection circuit. Fast complementary Walsh-Hadamard codes (6) drive capacitive coupling nodes ($C_\text{PTU}$, 7) directly onto the 2T1C analog weight memory gates ($C_W$, 44), completely independent of the input data row drivers ($V_\text{in}$, 26). This novel injection topology enables high-SNR feedback and extraction of all column partial derivatives simultaneously in a single, tight 24 µs burst without disturbing steady-state weight retention or saturating matrix rows.*



#### Disclaimer on Audiobooks: 
The earlier podcast generation:
`pod_inverted_maml_audiobook_96k.m4a`
states that this entire system has already been fully tested and run; at the time of its generation, that was not true (NotebookLM was summarizing the patent application without knowing the real bench status). 

However, as of October 2026, the first **real baby steps on physical silicon and PCBA hardware** have now begun (validating physical Hadamard carrier modulation, DAC/Weight line dynamics, and bare-metal ADC responses).

For a more accurate overview of the architecture and vision, check the updated 52-minute audio:
#### Recommended Audiobook (52 minutes):
`Shattering_the_Memory_Wall_with_Proprioception_56k.m4a`

This version gives a much fairer and more grounded representation of the project.  


### The Atomic Triad
![](Atomic_Triad.png)
### Mutiplication cell
![](Cell_Kernel.png)
### 6x6 matrix EasyEDA
![](6x6_matrix.png)
### LTspice simulation sigmoid OP-amp
![](LTspice_sigmoid_sim.png)
### The MATRIX ! Imagination or vision what if... "The self aware MATRIX" is possible ? :) 
![](EasyEDA/matrix.png)
![](EasyEDA/Matrix_PCB_view.png)
### Claude Simulation 3x6x6 PCB (NO hadamard included):
![](Simulation_Proof_of_concept_3x6x6_triad.png)

### JLCPCB manufacture placement 
T12F324 3D step is not showed here but mounted
![](EasyEDA/Component_Top.png)
![](EasyEDA/Component_bottom.png)

### 🚀 PCB Version 2.0 Production Release (2026-10-31)
All physical bench errata from version 1.3.2 have been resolved and permanently integrated into the official **PCB Version 2.0** production release:
* **Interactive EasyEDA Schematics & 1-Click JLCPCB Ordering:** [🔗 Inspect & Order on OSHWLab](https://oshwlab.com/olle_welin/project_yvkekxrp)
* **EasyEDA Pro Project Archive:** [`EasyEDA/next_revision_2/ProPrj_Inverted_MAML_6x6_2026-10-31.epro2`](EasyEDA/next_revision_2/ProPrj_Inverted_MAML_6x6_2026-10-31.epro2)
* **Gerber 6-Layer Fabrication Files:** [`EasyEDA/next_revision_2/Gerber_Inverted_MAML_IMC_2026-10-31.zip`](EasyEDA/next_revision_2/Gerber_Inverted_MAML_IMC_2026-10-31.zip)
* **Pick & Place (CPL) Placement Data:** [`EasyEDA/next_revision_2/PickAndPlace_Inverted_MAML_IMC_2026_10_31.csv`](EasyEDA/next_revision_2/PickAndPlace_Inverted_MAML_IMC_2026_10_31.csv)
* **JLCPCB SMT Production BOM (2047-char partitioned):** [`EasyEDA/next_revision_2/BOM_Analog_Matrix_Inverted_MAML_IMC_2026-10-31_Designator_max_2047_char.csv`](EasyEDA/next_revision_2/BOM_Analog_Matrix_Inverted_MAML_IMC_2026-10-31_Designator_max_2047_char.csv)
* **Full Engineering Changelog & Errata:** [`EasyEDA/next_revision_2/Errata_notes_version_2.txt`](EasyEDA/next_revision_2/Errata_notes_version_2.txt)
  * Op-amp upgrade: `U1$CBB16` and `U2$CBB16` upgraded to high-current `MCP6444-E/SL` for zero row sag during simultaneous multi-column load.
  * Summing junction resistors: `R2$CBB15` through `R8$CBB15` optimized to `5.1 kΩ` for +18 dB Vernier Hadamard SNR authority.
  * Clean copper layout fixes: JTAG boundary scan pull-ups, 160 Ω LED drive (`R2$CBB22`), dedicated `T120_CRESET_N` net, and 10 nF Ethernet PHY center-tap filter.

### Bringup test 1 (Historical Version 1.3.2)
IMPORTANT fix to get JTAG working.
1. CSI pull down need to remove both T20 (Remove R12$CBB23) and T120 (remove R169$CBB22/CBB2)
2. T120_CRESET_N patch wire between Reset circuit and T120 <--> FT2232 programmer to get auto start T120 from SIP flash
3. Bug fix 2026-09-30: missing input net T120_CRESET_N
4. 2026-10-07: Bug at Centertap 0-ohm to GND there should be 10nF to GND Eth Phy magnetics
![](LED_test1.jpeg)

### Regenerate FPGA code with AI agent example (one prompt)
Install the Efinix software tool locally on you computer
VS code and AI agent support
![](regerate_SoC_and_Ethernet_IP.png)

### Example timing report (125Mhz requirement passed)
![](Timing_report_T120_Soc_Eth.png)

### Hardware Bringup: DAC Data Row Op-Amp Sag vs. Confirmed Flawless Weight DAC Buffers (2026-10-22 Update)

During physical bench bringup of the 3x 6x6 matrix PCB, direct oscilloscope probing clarified the exact electrical boundary between the DAC Data row drivers and the Weight charging drivers:

![](Oscilloscope_OpAmp_Insufficient_Current_Drive_276mV.jpg)

#### Key Circuit Findings:
1. **Weight DAC Buffers (`MCP6024T-I/SL`) — Confirmed 100% Flawless (No Upgrade Needed):**
   - The 6 voltage levels seen on the Blue weight line (`W_M1_ROW1`) during the refresh period are **not voltage droop or ripple**—they are the **6 sequential column update levels** charging columns 0 through 5 one by one across the row.
   - Pressing the GUI weight randomization button confirms that each of the 6 levels steps cleanly, sharply, and flatly to its new target voltage without distortion.
   - Because the weight buffers charge only a single 100 nF capacitor at a time (sequential time-multiplexing), the standard `MCP6024` has more than enough current drive.
   - **Conclusion:** The original Weight DAC buffer design is 100% correct as built. Adding external 100 nF reservoir capacitors or swapping weight op-amps is completely unnecessary.

2. **DAC Data Row Buffers (`DAC2_D_ROW*`) — Current Starvation Under Multi-Column Load:**
   - Unlike the weight buffers, each **In-Data row buffer (`DAC2`)** continuously drives the drain channels of all connected columns in parallel across Matrix 3, Matrix 8, and Matrix 33 simultaneously.
   - Under dynamic multi-column conduction, cumulative channel current exceeds the linear sourcing capacity of the `MCP6024` (<10 mA), causing the row voltage to sag by $\sim 188\text{ mV}_\text{pp}$.
   - **Conclusion:** Only the `DAC2` In-Data row buffer op-amps (`U1$CBB16`, `U2$CBB16`) required replacement. This upgrade was physically executed on **2026-10-23** by soldering **`MCP664-E/SL`** ($\pm 70\text{ mA}$, $60\text{ MHz}$) onto the board, completely eliminating row voltage sag. Weight op-amps remain the original `MCP6024`.

#### High-Current SOIC-14 Upgrade (Executed on DAC Data Row Buffers Only):
The `MCP6024T-I/SL` uses the standard **14-pin SOIC Quad Op-Amp pinout**. Drop-in replacements evaluated and installed for the `DAC2` data row buffers (`U1$CBB16`, `U2$CBB16`) include:

| Part Number | Manufacturer | Package | Output Current Capability | Bandwidth (GBW) | Status & Role |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **MCP6024T-I/SL** | Microchip | SOIC-14 | $< 10\text{ mA}$ linear drive | $10\text{ MHz}$ | **Retained:** 100% adequate for Weight lines; sagged $\sim 188\text{ mV}$ on parallel Data lines |
| **MCP664-E/SL** | Microchip | SOIC-14 | **$\pm 70\text{ mA}$ per channel** | **$60\text{ MHz}$** | **INSTALLED (2026-10-23):** Fast settling ($32\text{ V/\mu s}$), stiff voltage rails, zero row sag |
| **AD8534ARZ** | Analog Devices | SOIC-14 | **$\pm 250\text{ mA}$ per channel** | $3\text{ MHz}$ | Alternate evaluated candidate |
| **OPA4310IDR** | Texas Instruments | SOIC-14 | **$\pm 150\text{ mA}$ per channel** | $3\text{ MHz}$ | Alternate evaluated candidate |

### Corrected Hadamard Carrier Modulation: 24 µs Contiguous Burst at 2.0 ms Post-Refresh

Oscilloscope measurements initially revealed that the legacy Hadamard perturbation suffered from multi-hundred-microsecond pulse trains with unintended tri-state gaps between pulses. This distorted the measurement window across the analog memory capacitor decay curve.

The Hadamard sequence was rebuilt in both RTL (`t120_hbus_seq.sv`, `t120_inter_fpga_bridge.sv`, `t120_analog_io_ctrl.sv`) and C firmware (`maml_platform.c`):
1. **Contiguous 24.00 µs Table (2 x 6 = 12 pulses x 2.00 µs):** Zero tri-state gaps between pulses. 
   - 6 pulses for the (+) orthogonal Hadamard basis (12.00 µs).
   - 6 pulses for the complementary (-) basis (12.00 µs).
2. **Deterministic Tri-State Boundary:** The outputs remain actively driven throughout the full 24.00 µs burst. On the 13th word (`0x8000`), the hardware immediately switches all pins to High-Z (tri-state) until the next 10 ms refresh period.
3. **Optimized Timing Window (t = 2.0 ms Post-Refresh):** Executing the 24 µs burst early at t = 2.0 ms positions the measurement on the DAC data line was fairly flat at this test, stable plateau of the DAC and weight lines before capacitor leakage causes current droop what lead DAC OP driver to rise voltage to R-2R level at then end close to refresh pulses.
4. **End-of-Pulse ADC Sampling (t = 1.96 µs):** Differential SAR ADCs (`XC2361A`, `ADC_45` & `ADC_49`) sample at the end of each 2.00 µs pulse right before the next pulse transition.

#### Oscilloscope Verification: Corrected Hadamard Carrier Lines

**First Hadamard Line Probed:**
![](Hadamard_corrected_first_line.jpeg)

**Another Hadamard Line Probed:**
![](Hadamard_corrected_another_line.jpeg)

#### Code Example: 2x6 Hadamard Matrix & Hardware Sequencer Configuration

```c
/* ============================================================================
 * Contiguous 2x6 = 12-Pulse Hadamard Table (2.00 us per pulse = 24.00 us total)
 *   - (+) Table (pulses 0..5, 12.00 us): 6 orthogonal non-DC Walsh-Hadamard rows
 *   - (-) Table (pulses 6..11, 12.00 us): exact bitwise complement (~(+) & 0x7FFF)
 *   - Step 12 (at t = 24.00 us): 0x8000 (Tri-State Hi-Z exit until next 10 ms cycle)
 *   - ZERO tri-state gaps between the 12 pulses!
 *   - ADC_45 & ADC_49 sample at t = 1.96 us (end of each 2.00 us pulse)
 * ============================================================================ */
static const uint16_t HADAMARD_2X6_POS[6] = {
    0x2AAAu, /* p=0: basis row 1 */
    0x1999u, /* p=1: basis row 2 */
    0x4CCCu, /* p=2: basis row 3 */
    0x0787u, /* p=3: basis row 4 */
    0x52D2u, /* p=4: basis row 5 */
    0x61E1u  /* p=5: basis row 6 */
};

/* Load contiguous 12 pulses + Hi-Z termination into T120 H-bus sequence RAM */
for (int p = 0; p < 6; p++) {
    uint16_t w_pos = HADAMARD_2X6_POS[p] & 0x7FFFu;
    uint16_t w_neg = (~HADAMARD_2X6_POS[p]) & 0x7FFFu;
    *(volatile uint32_t *)(T20_BRIDGE_BASE + T20_H_TABLE + 4 * p)       = (uint32_t)w_pos;
    *(volatile uint32_t *)(T20_BRIDGE_BASE + T20_H_TABLE + 4 * (p + 6)) = (uint32_t)w_neg;
}
*(volatile uint32_t *)(T20_BRIDGE_BASE + T20_H_TABLE + 4 * 12) = 0x00008000u; /* Exit to Hi-Z */

/* Configure 10.0 MHz T20_CLK9, 2.000 us pulse period, and 13 words */
T20_REG(T20_CLK_PERIOD) = 5u;   /* 10.0 MHz CLK9 (100 ns period) */
T20_REG(T20_H_PERIOD)   = 20u;  /* 20 cycles = 2.000 us exact pulse width */
T20_REG(T20_H_COUNT)    = 13u;  /* 12 active pulses (24.00 us) + 1 Hi-Z word */
```

---

### Weight Line Transient Loading During Refresh & 100 nF Memory Cell Probing — 2026-10-18

To understand how the `100 nF` 2T1C gate storage capacitors interact with the Weight charging bus (`W_M1_ROW1`) during the refresh phase, two dual-channel oscilloscope measurements were captured on **2026-10-18** (`500 mV/div`, `2 ms/div`):

- **Channel 2 (Blue):** Probed directly on the Matrix 3 Weight row line **`W_M1_ROW1`**.
- **Channel 1 (Yellow):** Probed directly at the internal **`100 nF` memory capacitor storage node** (`\$1I15\\\$1I2\\\$2N1` and a second memory cell along the same row).

![](EasyEDA/W_M1_ROW1_100nF_mem_cell_node.png)

#### 1. First `100 nF` Memory Cell (`\$1I15\\\$1I2\\\$2N1`) vs. `W_M1_ROW1`:
![](Blue_Weight_line_Yellow_100nF_mem_cell_1.jpeg)

#### 2. Second `100 nF` Memory Cell on the Same Row vs. `W_M1_ROW1`:
![](Blue_Weight_line_Yellow_100nF_mem_cell_2.jpeg)

#### 3. Cross-Coupled Driver Sag & Gate Leakage Capture — DAC2 In-Data Row 1 vs. Matrix 3 Weight Memory Cell (`C1_CBB49_CBB31`):
![](Yellow-DAC2_D_ROW1_Blue_C1_CBB49_CBB31.png)

- **Channel 1 (Yellow, 500 mV/div, 2 ms/div):** In-Data Row 1 input line (**`DAC2_D_ROW1`**) driven by the DAC buffer op-amp.
- **Channel 2 (Blue, 500 mV/div, 2 ms/div):** Last weight storage capacitor node on Column 1 of **Matrix(3)** (**`C1_CBB49_CBB31`** / `C1$CBB49/CBB31` in sheet `CBB49 = matrix3`, `CBB31 = MUL_CELL_2T1C`).
- **Physical Phenomena Confirmed on Oscilloscope:**
  1. **Weight Memory Decay & Refresh Pulse (Blue):** The Blue trace clearly captures the sharp $100\text{ Hz}$ ($10\text{ ms}$ period) autonomous refresh edge charging the $100\text{ nF}$ analog memory gate up to its target voltage, followed by the predictable continuous decay ($\sim 328\text{ mV}_\text{pp}$) over the $10\text{ ms}$ interval between refresh cycles.
  2. **Op-Amp Output Sag & Dynamic Crosstalk Loading (Yellow):** The Yellow trace shows the `DAC2_D_ROW1` buffer sagging by $\sim 188\text{ mV}_\text{pp}$ synchronously when columns switch and during matrix operations. This confirms that the current `MCP6024` quad op-amp lacks sufficient current-sourcing capability ($<10\text{ mA}$) to maintain a stiff, invariant voltage rail under dynamic multi-cell loading.
  3. **Targeted Scope of Upgrade:** Replacing only the In-Data row buffers (**`DAC2`**, `U1$CBB16`, `U2$CBB16`) with high-current op-amps (**`MCP664-E/SL`**, completed 2026-10-23) eliminated the 188 mVpp row sag. The Weight buffers remain original `MCP6024` as their drive is verified fully adequate.

#### Key Findings & Targeted Driver Upgrade (2026-10-22 Update):
1. **PCB Copper Traces Are Free of Resistance:**
   - Both traces confirm that PCB trace resistance is negligible.
   - The multi-level staircase on the **Blue** trace (`W_M1_ROW1`) represents the 6 sequential column refresh levels being charged one by one, with flat, stable plateaus across all 6 steps.
2. **Weight Buffers Work Flawlessly — Only Data Buffers Require Upgrade:**
   - **Weight Path Confirmed Solid:** The `MCP6024` op-amp has ample current capability to charge individual 100 nF memory cells sequentially. No extra 100 nF reservoir capacitors or op-amp replacements are needed on the Weight lines.
   - **Data Row Buffers (`DAC2`):** Because each `DAC2` buffer supplies continuous channel current to all conducting multiplier columns in parallel, upgrading `DAC2` buffers to high-current pin-compatible quad op-amps (`AD8534ARZ` / `MCP664-E/SL`) will stiffen the row rails and eliminate sag.

---

### Manual Verification with Efinix Logic Analyzer (`la0` & GTKWave) — 2026-10-17 / 2026-10-18

To independently verify the bare-metal hardware signals without relying solely on software telemetry, a dedicated Efinity Logic Analyzer build (`FPGA_code/T120F324_LA`) was synthesized and manually checked in the Efinix Debugger GUI and GTKWave:

#### 1. Downsampled Capture Showing Full 12-Step Hadamard Burst (`0..B`) & Bare-Metal `ADC_45` / `ADC_49` Response (2026-10-17):
![](Raw_ADC_45_ADC_49.png)

#### 2. Full-Speed `50 MHz` (`20 ns`) Sampling Showing Individual `25 MHz` SAR ADC SPI Clocks, MISO Bits & One-Shot Strobes (2026-10-18):
![](Raw_ADC_45_ADC_49_full_speed_sampling.png)

- **Dates:** 2026-10-17 & 2026-10-18
- **Manual Check Confirmed:** Both the downsampled burst capture and the full-speed `50 MHz` (`Capture Mode = Always`) capture confirm the live Hadamard carrier wave function (`h_step_idx[3:0] = 0..B`, `h_word_m3_ptu[5:0]`, `hadamard_burst_act = 1`, `hadamard_on_n_off = 1`), the `10 MHz` `t20_clk9` bursts, the `25 MHz` `adc45_sck` / `adc45_conv` / `adc45_out1_sdo0` / `adc45_out2_sdo1` SPI frames, and the resulting 12-bit deserialized words on `ADC_45` (`adc45_ch0_raw`, `adc45_ch1_raw`, `adc45_ch2_raw`) and `ADC_49` (`adc49_ch2_raw`).

---

### Single-Cell Multiplier Dynamic Evaluator GUI & Real-Time 3D Response — 2026-10-20

To characterize individual crosspoint Dual-2T1C multiplier cells without simulations, a dedicated hardware evaluation suite (`gui/maml_cell_evaluator_gui.py` and `FPGA_code/scripts/test_multiplier_time_dynamics.py`) was introduced to command the live T120 SoC bare-metal registers over UDP:

![](Test_GUI.png)

- **Pure Physical Measurement (Anti-Simulation Enforcement):** All grid points and voltage curves are sampled 100% directly from the real analog silicon via the 12-bit ADCs (`ADC_45` / `ADC_49`). Synthetic mock data and software surrogate fallbacks are strictly banned.
- **Interactive 3D Transfer Characteristic Surface:** Shows the measured analog multiplier output surface across the In-Data Row range $X \in [-96, 0, +96]\text{ LSB}$ and differential weight range $W \in [-96, -48, 0, +48, +96]\text{ LSB}$ (e.g. `M33 Row 0 Col 0`).
- **Dynamic Timing & Refresh Non-Overlap:** Features independent timing sliders to position the $24\ \mu\text{s}$ Hadamard burst and multiplier sampling strobes anywhere across the $10\text{ ms}$ cycle while staying safely outside the initial $0.0\text{--}1.0\text{ ms}$ refresh window.
- **Consecutive 10 ms Dual-Cycle Delta ($\Delta\text{ADC}$):** Allows fast dual-cycle differential testing ($W_A$ on cycle $k$ vs. $W_B$ on cycle $k+1$) to measure net multiplier gain steps and charge retention delta.
- **Weight / Data Line Randomization:** Includes continuous random spread control ($0\text{--}100\%$) around center ($128$ / $0.0\text{ V}$ differential) with one-click automated hardware self-testing and CSV/JSON data export.

---

### Autonomous Silicon Characterization & Local Inner-Loop Neural Compensation — 2026-10-21

On **2026-10-21**, the AI agent research suite conducted a comprehensive suite of automated empirical characterizations and deployed a single-point ($t_0 = 3.0\text{ ms}$) local neural network compensation test executing 100% inside the T120 RISC-V SoC:

- **Complete Scientific PDF Report:** [`FPGA_code/docs/MAML_ANALOG_SILICON_SCIENTIFIC_REPORT.pdf`](FPGA_code/docs/MAML_ANALOG_SILICON_SCIENTIFIC_REPORT.pdf)
- **Technical Markdown Report:** [`FPGA_code/docs/MAML_ANALOG_SILICON_SCIENTIFIC_REPORT.md`](FPGA_code/docs/MAML_ANALOG_SILICON_SCIENTIFIC_REPORT.md)
- **Inner-Loop Experiment Report:** [`FPGA_code/docs/INNER_LOOP_COMPENSATION_EXPERIMENT_REPORT.md`](FPGA_code/docs/INNER_LOOP_COMPENSATION_EXPERIMENT_REPORT.md)
- **Raw Telemetry Datasets:** [`FPGA_code/docs/maml_inner_loop_results.json`](FPGA_code/docs/maml_inner_loop_results.json) and [`FPGA_code/docs/maml_scientific_investigation_data.json`](FPGA_code/docs/maml_scientific_investigation_data.json)
- **36-Cell Spatial Process CSV:** [`FPGA_code/docs/maml_m33_spatial_uniformity.csv`](FPGA_code/docs/maml_m33_spatial_uniformity.csv)
- **Continuous ADC Logic Analyzer Bitstream:** [`FPGA_code/bitstreams_archive/20261021_T120F324_LA_ContinuousADC/`](FPGA_code/bitstreams_archive/20261021_T120F324_LA_ContinuousADC/)

> ⚠️ **IMPORTANT INVENTOR STATEMENT & VERIFICATION DISCLAIMER:**  
> **Olle Welin has NOT yet manually verified these statements and claims on the bench.**  
> These claims and telemetry records were generated autonomously by the Antigravity AI agent research suite running automated routines over UDP while the inventor was away.  
> **These claims must and will be independently verified by Olle Welin and independent researchers using physical bench instruments before being considered definitively proven.**

---

### Bench Verification Update: Weight DAC Line Operation Confirmed Flawless — 2026-10-22

Direct bench oscilloscope probing conducted by Olle on **2026-10-22** clarified and confirmed that the **Weight DAC lines (`W_M1_ROW1`) operate exactly as originally designed**:

#### 1. Oscilloscope Capture — Blue Weight Row 1 Line vs. Yellow 100 nF Memory Capacitor (Example 2):
![](Blue_Weight_line_Yellow_100nF_mem_cell_example2.png)

#### 2. Oscilloscope Capture — Clean Flat Sequential Column Steps (Example 3):
![](Blue_Weight_line_Yellow_100nF_mem_cell_example3.png)

#### 3. Oscilloscope Capture — Additional Weight Randomization Transition (Example 4):
![](Blue_Weight_line_Yellow_100nF_mem_cell_example4.png)

#### Concise Technical Summary of Bench Observations:
- **6 Discrete Flat Voltage Levels in the Refresh Train:**  
  The multi-level waveform seen on the **Blue trace (`W_M1_ROW1`)** is **not droop or distortion**—it is the expected sequence of **6 distinct programmed column weight voltages** being driven one by one during the column refresh phase.
- **Clean Level Transitions on Random Weight Update:**  
  When pressing the GUI "Randomize Weights" button, all 6 levels on the Blue line step sharply and settle onto completely flat plateaus matching the new target values. There are no voltage sags, settling tails, or "shadows".
- **Standard `MCP6024` Op-Amp Is 100% Sufficient for Weight Lines:**  
  Because the weight DAC buffer only charges **one single 100 nF gate capacitor at a time** (sequentially multiplexed across the 6 columns), the linear current drive of the standard `MCP6024` buffer is fully adequate.
- **No Extra Reservoir Capacitors Needed:**  
  Adding 100 nF reservoir capacitors to the weight buffer outputs is completely unnecessary; the original schematic and PCB layout for the Weight lines is 100% sound.
- **Upgrade Isolated Strictly to Data Lines (`DAC2_D_ROW*`):**  
  The current-sourcing limitation was **strictly isolated to the In-Data row buffers (`DAC2`)**, which must supply continuous drain current to all conducting columns in parallel. Only the `DAC2` quad op-amps (`U1$CBB16`, `U2$CBB16`) were replaced with high-current units (**`MCP664-E/SL`**, completed 2026-10-23). Weight buffers remain original `MCP6024`.

---

## 🔗 Architectural Disclosure & Defensive Publication: Multi-Layer Daisy-Chained "Atomic Triads" (Deep Analog Pipeline with Sparse Digital State Propagation)
**Publication Date:** 2026-10-27 | **Inventor:** Olle Welin | **Reference:** Extension to Patent Pending SE 2630397-4 (Priority: 2026-06-03)

*This section constitutes an explicit public disclosure (Prior Art) of the multi-layer scaling topology for the Inverted MAML Analog In-Memory Computing (AIMC) architecture, ensuring complete freedom to operate across arbitrarily deep neural networks.*

### 1. Elimination of Intermediate Full-Bandwidth DAC(2) and ADC(49)
In a multi-layer neural network or deep matrix pipeline comprising $N$ cascaded **Atomic Triads** (Triad 1, Triad 2, $\dots$, Triad $N$), intermediate full-bandwidth digital-to-analog and analog-to-digital conversion is completely eliminated during operational payload inference:

* **Single Entry / Single Exit Full-Bandwidth Conversion:**  
  Only the first triad (Triad 1) requires a full-bandwidth input DAC(2) to convert the external digital input vector $X^{(1)}$ into the analog domain. Similarly, only the final triad (Triad $N$) requires a full-bandwidth output ADC(49) to digitize the final layer's output vector $Z^{(49, N)}$ at full payload throughput:

$$X^{(1)} \xrightarrow{\text{DAC}_2} \text{Triad}_1 \xrightarrow{\text{Analog}} \text{Triad}_2 \xrightarrow{\text{Analog}} \dots \xrightarrow{\text{Analog}} \text{Triad}_N \xrightarrow{\text{ADC}_{49}} Z^{(49, N)}$$

* **Uninterrupted Analog Payload Daisy-Chain:**  
  For all intermediate boundaries ($L = 1, \dots, N-1$), the combined analog output vector from the summing stage SUM(35) of Triad $L$ (where the primary Matrix 33 output and the second correction layer Matrix 8 $\to$ Sigmoid 10 output meet) is routed **directly in the analog domain** to the input row buffers (26) of the subsequent Triad $L+1$ (driving both its first correction Matrix 3 and its primary Matrix 33 in parallel).

* **Inter-Triad Analog Conditioning:**  
  Where required by transistor triode linear bounds (e.g., mapping the SUM(35) / ColTIA output swing around the $+1.65\text{ V}$ virtual ground to the optimal $250\text{ mV}$ linear row $V_{\text{ds}}$ envelope of the next stage), passive resistive attenuation, AC/DC coupling, or linear unity/scaled op-amp buffering is applied directly on the analog inter-triad bus without digitization.

### 2. Sparse Digital State Propagation for Autonomous Multi-Triad Calibration
While the payload signal propagates continuously through all $N$ triads at full analog bandwidth with near-zero latency, each intermediate triad (Triad 1, $\dots$, Triad $N-1$) retains only **low-power, sparse-sampling (low duty-cycle) ADCs**: specifically, a **Sparse ADC(45)** (between correction Layer 1 and Layer 2) and a **Sparse ADC(49)** tapped at the analog output node SUM(35) (inter-triad junction).

During the short, periodic Hadamard calibration windows (20, 24, e.g., 28 µs snapshot windows at $t = 5.0\text{ ms}$ within a 10 ms / 100 Hz refresh cycle, or across multi-strata batch intervals):

1. **Sparse Inter-Layer Readout:**  
   The digital controller of Triad $L$ samples its Sparse ADC(49) to capture an instantaneous digital snapshot vector $Z_{\text{snap}}^{(49, L)}$ of its outgoing analog vector:

$$Z_{\text{snap}}^{(49, L)} = \left[ z_1^{(49, L)},\, z_2^{(49, L)},\, \dots,\, z_6^{(49, L)} \right]^T$$

2. **Digital State Forwarding:**  
   Triad $L$ propagates this sparse digital vector $Z_{\text{snap}}^{(49, L)}$ over a low-bandwidth digital control bus to the digital controller (9) of the downstream Triad $L+1$.

3. **Downstream Reference Truth & Target Synthesis:**  
   Because $Z_{\text{snap}}^{(49, L)}$ constitutes the exact instantaneous input vector entering Triad $L+1$ during that snapshot window ($X^{(L+1)} = Z_{\text{snap}}^{(49, L)}$), the digital controller of Triad $L+1$ computes its local deterministic target vector:

$$Z_{\text{target}}^{(L+1)} = f_{\text{ref}, L+1}\big(Z_{\text{snap}}^{(49, L)}\big) = W_A^{(33, L+1)} \cdot Z_{\text{snap}}^{(49, L)}$$

   from the frozen digital reference weights $W_A^{(33, L+1)}$, and evaluates its own local column error:

$$Er_j^{(49, L+1)} = z_{\text{snap}, j}^{(49, L+1)} - Z_{\text{target}, j}^{(L+1)}$$

4. **Implicit Analog Input Multiplication & Carrier Search (Equations 1–7):**  
   Within Triad $L+1$, orthogonal Hadamard weight perturbation ($V_{\text{PTU}}$ via $C_{\text{PTU}}$) is injected onto Matrix 8 and Matrix 3 during time-separated sub-windows. By virtue of the physical MOSFET triode multiplication at each crosspoint (Equations 2 & 7):

$$\frac{\partial \mathcal{L}}{\partial W_{i,j}^{(8, L+1)}} = \left\langle \frac{\partial z_j^{(49, L+1)}}{\partial V_i^{\text{PTU}}} \right\rangle_{\text{Hadamard}} \cdot Er_j^{(49, L+1)}$$

   the incoming analog signal from Triad $L$ automatically modulates the Hadamard perturbation in hardware without requiring full-bandwidth input digitization. The Sparse ADC(45) and Sparse ADC(49) in Triad $L+1$ extract the local gradients and perform the regularized maximum carrier wave search ($k = \arg\max_i |x_i^{(8)}|$, Equations 5 & 6) exactly as in a standalone triad.

### 3. Domino Error Cancellation & Power Scaling across Arbitrary Depth
This daisy-chained architecture covers all sequential, pipelined, staggered, and synchronous/asynchronous multi-triad calibration schedules (including True Multi-Strata Batch accumulation across $K$ vectors and $M$ temporal strata):

* **Local Error Truncation (No Exponential Analog Drift):**  
  Each Triad $L$ autonomously converges its local correction matrices (Matrix 3 and Matrix 8) to match its ideal digital transfer function ($\sim 7+\text{ bits}$ ENOB), while any residual analog offset, buffer skew, or thermal drift crossing the inter-triad boundary is automatically observed and compensated within Triad $L+1$.

* **Radical Power & Silicon Area Reduction:**  
  For an $N$-layer deep analog processor, $(N - 1)$ full-bandwidth input DAC arrays (DAC(2)) are completely removed, and $(N - 1)$ full-bandwidth output ADC arrays (ADC(49)) are replaced by ultra-low-duty-cycle sparse calibration ADCs (or a single time-multiplexed sparse calibration ADC shared across multiple triads via an analog mux).

---

## 📚 Citation & Zenodo Record

* **Zenodo Record URL:** [https://zenodo.org/records/23954797](https://zenodo.org/records/24030796)  
* **Digital Object Identifier (DOI):** [10.5281/zenodo.24030796](https://doi.org/10.5281/zenodo.24030796)

If you use this work, hardware designs, FPGA firmware, or silicon telemetry datasets in your research, please cite the Zenodo release:

```bibtex
@misc{welin2026invertedmaml,
  author       = {Welin, Olle},
  title        = {{Inverted MAML & Forward Hadamard Propagation (FHP): Physical Silicon Verification, Spatially Correlated LLM Benchmarks, and Multi-Layer Atomic Triads (SE 2630397-4)}},
  month        = nov,
  year         = 2026,
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.23859108},
  url          = {https://zenodo.org/records/23954797}
}
```





