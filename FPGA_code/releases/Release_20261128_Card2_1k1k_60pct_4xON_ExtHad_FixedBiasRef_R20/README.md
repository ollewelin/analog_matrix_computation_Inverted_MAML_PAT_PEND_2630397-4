# Inverted MAML Card 2 (`1k / 1k` Summing Attenuator): Extended `2×8` Sylvester $H_8$ Hadamard — Frozen Staircase Bias/Ref & Configurable Mask Package (`R20`)

**Release Date:** `2026-11-28`  
**Hardware Target:** Inverted MAML Dual-FPGA Card 2 (`Trion T120F324` Master SoC + `Trion T20F256` Controller, **`1k / 1k` 50/50 Summing Attenuator**)  
**FPGA Bitstream Version:** `HW_LOGIC: 0x20261128` (`seed=2`, STA `GODKÄND`: `T120_GCLK +0.351 ns`, `F2_RXC +0.348 ns`)  
**Firmware Build:** `v2.2-MAML` (`SW Build Nov 28 2026 14:32:34`)  
**Patent Reference:** `SE 2630397-4` (Patent Pending) — Open-Source Hardware License `SHL-2.1`  

---

## 1. Key Capabilities & Active Hyperparameters

This release packages the **full-rank `2×8` (16-pulse) orthogonal Sylvester $H_8$ Hadamard FPGA & RISC-V firmware** ($H_8^T H_8 = 8 I_8$) configured with **per-column programmable train/freeze masks** for all Bias and Reference rows (`M(3)` Row 6, `M(3)` Row 7, `M(8)` Row 6), while defaulting to the verified **Frozen Staircase Bias/Ref (`R20`)** champion operating point:

| Parameter | Active Value | Notes |
| :--- | :--- | :--- |
| **Hardware Attenuator** | **`1k / 1k` (50/50)** | Card 2 symmetric summing attenuator |
| **Hadamard Engine** | **`2×8` Sylvester $H_8$ (16-pulse)** | Full-rank orthogonal demodulation across `8×6` `M(3)` & `7×6` `M(8)` |
| **Learning Rate (`LR`)** | **`0.055`** | Optimal balance between fast step-up recovery and low jitter (`0.19 b`) |
| **L2 Regularization (`L2`)** | **`1920`** (`1×` M3, `1×` M8, `5×` Bias/Ref) | Prevents weight windup while allowing clean square-wave tracking |
| **Momentum** | **`0.90`** | High-inertia gradient filtering across MSB & LSB slices |
| **Hardware Weight Clamp** | **`±90 LSB`** | Symmetric anti-windup saturation rail (`W8` & `W3`) |
| **Batch Size (`K`)** | **`1` (Online SGD)** | 2-beat analog bit-slicing (`MSB` + `LSB` every ~125 ms) |
| **Thermal Stress Profile** | **`60%` PWM `120s ON / 30s OFF`** | 4× PCB heaters, preceded by 3-min mandatory cooldown |
| **Bias/Ref Train Masks** | `g_m3_r6_train_mask = 0x00` | `M(3)` Row 6 locked at staircase `[-40, -24, -8, +8, +24, +40]` |
| | `g_m3_r7_train_mask = 0x00` | `M(3)` Row 7 locked at complementary `[+40, +24, +8, -8, -24, -40]` |
| | `g_m8_r6_train_mask = 0x00` | `M(8)` Row 6 locked at `0` (all three masks dynamically reconfigurable via UDP/firmware) |

### Configurable Bias & Reference Control via Extended `2×8` Hadamard
Even though Bias and Reference rows are frozen at the `±40 LSB` staircase in this `R20` baseline (`0x00` masks), the underlying `0x20261128` FPGA & `maml_platform.c` firmware extract **all 8 row gradients of `M(3)` and all 7 row gradients of `M(8)`** on every pulse train. Setting any bit `col ∈ [0..5]` in `g_m3_r6_train_mask`, `g_m3_r7_train_mask`, or `g_m8_r6_train_mask` selectively enables gradient updates on those Bias/Reference crosspoints without re-synthesizing the FPGA.

---

## 2. Headline Benchmark Results (`7,678` Pairs, 16.0 min)

- **Cold Baseline (`P1` / `P2`):** `9.50 b` Combined ENOB (`1,017` / `986 LSB²` total loss)
- **Warm Steady-State ENOB Lift (`ΔE_ON-OFF`):** **`+0.97 b`** (best Card 2 `1k/1k` lift to date)
- **Warm Loss Ratio (`L_OFF / L_ON`):** **`1.54×`** (`65,674` OFF → `40,155 LSB²` ON)
- **Intra-Phase Hot Climb (`P13`):** **`+1.02 b`** (`6.35 → 7.72 b`, `1.86×` loss cut within P13 alone)
- **Active Steady Jitter:** **`0.19 b`** (clean square-wave step-up on both MSB and LSB slices)
- **Thermal Stability Score:** **`+3.093`**

---

## 3. Package Contents

- `T120F324/`: Synthesized `T120_MALM.bit`, `T120_MALM.hex`, `T120_MALM.timing.rpt`, SystemVerilog HDL (`t120_inter_fpga_bridge.sv`, `t120_analog_io_ctrl.sv`), `T120_MALM.xml`, `const.sdc`.
- `sw/`: RISC-V C firmware (`maml_platform.c`, `maml_platform.h`, `t120_bridge_regs.h`, `t120_master.bin`).
- `pc_python/`: Experiment runner (`run_card1_extended_thermal_sweep.py`), report generator (`generate_card2_1k1k_report.py`), `2×8` Hadamard verification (`verify_2x8_hadamard_bias_ref.py`), version guard (`verify_and_guard_version.py`), and `w3_staircase_pattern.json`.
- `reports_and_logs/`: Telemetry JSON, DC calibration JSON, single-run report, comprehensive Card 2 report (`.md`/`.pdf`), and publication figures.
