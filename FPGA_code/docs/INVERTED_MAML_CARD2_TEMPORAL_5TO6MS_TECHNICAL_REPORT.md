# Inverted MAML Analog Matrix (Card 2): 5-Strata Temporal Compensation [5.00 .. 6.00 ms] & Injected FHP — Technical Evaluation Report

**Hardware:** Card 2 (`1k / 1k` 50/50 Passive Summing Attenuator, Dual-2T1C Analog Crossbar, T120F324 Master SoC + T20F256 Controller)  
**Firmware:** `HW_LOGIC: 0x20261128` | `T120_SOC_ETH_FW v2.2-MAML` (Crystal-Locked 10.000 ms Hardware Frame Engine)  
**Dataset:** `card2_temporal_5strata_5to6ms_integral_frz50_r20_2.json` (`6,038` hardware pairs, 5 temporal strata `[5.00, 5.25, 5.50, 5.75, 6.00 ms]`, `ΔT = 1.00 ms`, `50% Midpoint Weight Freeze`, `0` frozen weight diffs)  
**Notice:** *INVERTED MAML ANALOG MATRIX — PATENT PENDING SE 2630397-4*

---

## Executive Summary

This technical evaluation report documents closed-loop **5-Strata Temporal Compensation (`5.00 .. 6.00 ms`)** on physical **Card 2** silicon under sustained **60% active PCB thermal stress** and **50% midpoint weight freezing (`LR = 0`)**. Unlike single-timestamp calibration, every training step and telemetry measurement integrates squared output error across all five temporal strata (`5.00, 5.25, 5.50, 5.75, 6.00 ms`) inside the T120 hardware frame engine (`u[29] / 6.0`), directly quantifying **ENOB Area (`bit·ms`)** and **Loss Area (`LSB²·ms`)** as Dual-2T1C analog storage capacitors continuously discharge across the exact `10.0 ms` refresh cycle.

- **Timeline Integral Lift (Hot Cycle 5, `P10 OFF` vs `P11 ON Frozen`):** `7.09 bit·ms` vs `5.44 bit·ms` (**`+1.66 bit·ms`**) with Loss Area reduced from `109,458` to `53,514 LSB²·ms` (**`2.05×`** reduction).
- **2D Frozen Temporal Profile (`Hot Cycle 5`, `LR = 0`):** ENOB Area = **`7.38 bit·ms`** (`P11`) vs **`5.73 bit·ms`** (`P10`) → **`+1.65 bit·ms` Area Lift**; Loss Area = **`50,104`** vs **`105,167 LSB²·ms`** (**`2.10×`** reduction).
- **Sustained Late-Stage Thermal Hold (`P13 ON Frozen` vs `P14 OFF`):** `7.34 bit·ms` vs `5.30 bit·ms` (**`+2.04 bit·ms`**), Loss Area `49,424` vs `117,773 LSB²·ms` (**`2.38×`** reduction).
- **Zero Frozen Weight Mutation:** `0` hardware weight changes across all 180 compensation weights during all 50%-midpoint `LR = 0` hold windows, proving pure analog-domain execution at full bandwidth.

---

## 1. Scientific Novelty & Architectural Breakthroughs

### 1.1 Injected Forward Hadamard Propagation (FHP) for Unknown Physical Networks
Standard deep learning relies on **Backpropagation** (exact differentiable digital models and weight transport). Physical analog, photonic, quantum, and memristive arrays suffer from device-specific transistor mismatch, thermal drift, parasitic capacitance, and non-ideal op-amp transfer curves that cannot be modeled exactly offline. **Injected Forward Hadamard Propagation (FHP)** resolves this by injecting zero-mean orthogonal 16-chip Walsh-Hadamard probe perturbations directly into the compensation weights during forward execution, extracting exact physical gradients $\partial L / \partial W$ from the real hardware output **without a differentiable model and without backpropagation**.

### 1.2 Purely Analog 2-Layer Compensation Network (LoRA-Mirror Topology)
The compensation branch acts as an ultra-compact, purely analog **LoRA-style residual adapter** mirroring the main matrix `M33` (6×6): Layer 1 (`M3`, 48 crosspoints + hardware sigmoid activation) and Layer 2 (`M8`, 42 crosspoints) sum passively through a `1k / 1k` resistor network directly into the `ColTIA` output. Once adapted, the compensation executes strictly in the analog domain with **zero digital latency**.

### 1.3 Decoupled Dual-Bandwidth Operation & Zero-Update Inference (`LR = 0`)
Weight updates run in a low-frequency outer loop (`~100 Hz` refresh rate), while the compensated analog signal path operates at **full continuous analog bandwidth**. By freezing all 180 weights (`LR = 0`) at the 50% midpoint of every `ON` phase, we demonstrate that the learned analog network maintains full temporal precision without continuous digital intervention.

### 1.4 Technical Proprioception & 2D Temporal Area Integration
In capacitive analog memory (Dual-2T1C), stored gate voltages continuously droop across the exact `10.0 ms` refresh period. Evaluating precision at a single instant (e.g., `5.0 ms` or `6.0 ms`) hides temporal discharge dynamics. We therefore define **Technical Proprioception** — an embedded physical balance sense that jointly cancels spatial thermal skew and temporal RC-leakage drift — quantified over the `[5.00 .. 6.00 ms]` window by true 2D integrals:

$$\text{Area}_{\text{ENOB}} = \int_{5.0\,\text{ms}}^{6.0\,\text{ms}} \text{ENOB}(t)\,dt \;\;[\text{bit}\cdot\text{ms}], \qquad \text{Area}_{\text{Loss}} = \int_{5.0\,\text{ms}}^{6.0\,\text{ms}} L(t)\,dt \;\;[\text{LSB}^2\cdot\text{ms}]$$

**Cross-Domain Relevance:** Photonic MZI meshes (thermal crosstalk compensation), Quantum control electronics (cryo/RF phase drift), Edge/LLM analog matrix accelerators (capacitive/memristive retention drift), and 6G Massive MIMO analog beamforming.

---

## 2. Reproducible Hardware Setup & Exact Start Commands (`5.00 .. 6.00 ms`)

All 5-strata temporal software is isolated in `FPGA_code/temporal_5strata/` (leaving legacy `5.0 ms` single-point demo scripts untouched).

**Terminal 1 — Live GUI (Timeline + 2D Temporal ENOB Area Lift Monitor):**
```bash
/home/olle/anaconda3/bin/python FPGA_code/temporal_5strata/temporal_5strata_live_gui.py
```

**Terminal 2 — 5-Strata `[5.00 .. 6.00 ms]` Temporal Bit-Slicing + Thermal Stress + 50% Weight Freeze:**
```bash
/home/olle/anaconda3/bin/python FPGA_code/temporal_5strata/run_temporal_5strata_bitslicing.py \
  --ip 192.168.1.50 \
  --t-min-us 5000 --t-max-us 6000 --num-strata 5 \
  --cold-duration-sec 30 --on-duration-sec 120 --off-duration-sec 30 \
  --stage1-phases 6 --stage1-duty-pct 60 --stage2-phases 6 --stage2-duty-pct 60 \
  --lr 0.055 --l2-reg 1920 --momentum 0.90 --clamp 90 \
  --freeze-midpoint 0.5 --freeze-avg-window 10 \
  --out-json FPGA_code/logs/bit_slicing/card2_temporal_5strata_5to6ms_integral_frz50_r20_2.json
```

**Optional Step 3 — Regenerate 5-Strata Plots & Summary PDF:**
```bash
/home/olle/anaconda3/bin/python FPGA_code/temporal_5strata/generate_temporal_5strata_report.py \
  --json FPGA_code/logs/bit_slicing/card2_temporal_5strata_5to6ms_integral_frz50_r20_2.json
```

---

## 3. Complete 14-Phase Temporal Integral Evaluation (`6,038` Hardware Pairs)

| Phase | Condition | Pairs (`Frozen`) | Active ENOB Area | Frozen ENOB Area (`LR=0`) | Mean Loss Area (`LSB²·ms`) | Frozen Loss Area (`LSB²·ms`) | W8 MSB Range | W3 Peak |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `P1` | Cold / Regler ON | `194` (`96`) | `8.96 bit·ms` | **`9.02 bit·ms`** | `17,261` | **`17,669`** | `[-25, +30]` | `±3` |
| `P2` | Cold / Regler OFF | `200` (`0`) | `8.54 bit·ms` | — | `23,165` | — | `[+0, +0]` | `±0` |
| `P3` | 60% Heat / Regler ON | `782` (`390`) | `8.13 bit·ms` | **`7.25 bit·ms`** | `36,972` | **`44,729`** | `[-53, +34]` | `±6` |
| `P4` | 60% Heat / Regler OFF | `197` (`0`) | `6.28 bit·ms` | — | `70,433` | — | `[+0, +0]` | `±0` |
| `P5` | 60% Heat / Regler ON | `754` (`387`) | `6.89 bit·ms` | **`7.29 bit·ms`** | `51,496` | **`48,391`** | `[-82, +28]` | `±14` |
| `P6` | 60% Heat / Regler OFF | `170` (`0`) | `5.79 bit·ms` | — | `90,575` | — | `[+0, +0]` | `±0` |
| `P7` | 60% Heat / Regler ON | `773` (`390`) | `6.49 bit·ms` | **`6.48 bit·ms`** | `65,144` | **`65,194`** | `[-90, +29]` | `±21` |
| `P8` | 60% Heat / Regler OFF | `191` (`0`) | `5.55 bit·ms` | — | `102,992` | — | `[+0, +0]` | `±0` |
| `P9` | 60% Heat / Regler ON | `754` (`377`) | `7.01 bit·ms` | **`7.24 bit·ms`** | `52,434` | **`49,788`** | `[-90, +31]` | `±29` |
| `P10` | 60% Heat / Regler OFF | `190` (`0`) | `5.44 bit·ms` | — | `109,458` | — | `[+0, +0]` | `±0` |
| `P11` | 60% Heat / Regler ON | `733` (`368`) | `7.09 bit·ms` | **`7.09 bit·ms`** | `54,137` | **`53,514`** | `[-90, +29]` | `±26` |
| `P12` | 60% Heat / Regler OFF | `170` (`0`) | `5.32 bit·ms` | — | `116,051` | — | `[+0, +0]` | `±0` |
| `P13` | 60% Heat / Regler ON | `746` (`384`) | `6.95 bit·ms` | **`7.34 bit·ms`** | `54,598` | **`49,424`** | `[-90, +32]` | `±30` |
| `P14` | 60% Heat / Regler OFF | `184` (`0`) | `5.30 bit·ms` | — | `117,773` | — | `[+0, +0]` | `±0` |

---

## 4. Empirical Graphs, Oscilloscope Proof & Hardware Architecture

![Oscilloscope 2T1C Capacitor Leakage & 10.0 ms Refresh](figures/fig_oscilloscope_2t1c_capacitor_leakage_refresh.png)
![Live GUI 5-Strata Temporal Area ENOB Lift Monitor](figures/fig_temporal_5strata_live_gui_capture.jpg)
![2D Temporal ENOB Area & Loss Area](../temporal_5strata/reports/fig_temporal_5strata_2d_enob.png)
![16-Minute 5-Strata Temporal Integral Timeline](../temporal_5strata/reports/fig_temporal_5strata_timeline.png)
![All 180 Compensation Weights Overview](../temporal_5strata/reports/fig_temporal_5strata_w8_w3_all_weights.png)
![Matrix 8 MSB by Column](../temporal_5strata/reports/fig_temporal_5strata_w8_msb_by_col.png)
![Matrix 8 LSB by Column](../temporal_5strata/reports/fig_temporal_5strata_w8_lsb_by_col.png)
![Matrix 3 MSB by Column](../temporal_5strata/reports/fig_temporal_5strata_w3_msb_by_col.png)
![Matrix 3 LSB by Column](../temporal_5strata/reports/fig_temporal_5strata_w3_lsb_by_col.png)
![Card 2 PCB v1.3.2 with Thermal Stress Heaters](figures/fig_card2_pcb_v132_proprioception.jpg)
![Patent SE 2630397-4 Fig 1 Architecture](figures/fig_patent_fig1_architecture.jpg)
![Patent SE 2630397-4 Fig 8 FHP Circuit](figures/fig_patent_fig8_fhp_circuit.jpg)

*INVERTED MAML ANALOG MATRIX — PATENT PENDING SE 2630397-4 | SHL-2.1*