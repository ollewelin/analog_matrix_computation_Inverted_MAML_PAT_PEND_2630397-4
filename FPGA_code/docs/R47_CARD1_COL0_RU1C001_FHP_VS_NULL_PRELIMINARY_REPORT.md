# R47 — Preliminary Silicon Report: Card 1 Col-0 Transistor Mismatch (`RU1C001UNTCL` vs. `DOX3134A`) — Active FHP (`LR = 0.035`) vs. Null Control (`LR = 0.0`)

**Date:** 2026-12-22  
**Status:** **PRELIMINARY WORKING HYPOTHESIS — TRANSPARENT DUAL-PERSPECTIVE REPORT**  
**Hardware:** Card 1 (`VT / TRIM_REF` patched, `1k/1k` jumpers IN, `Sigmoid(10)` IN / `jumper_mode = 3`, heaters OFF)  
**Calibration Rule:** Strictly ONE single start-up 64-vector calibration per run (`common_gain = 0`, `t = 3.5 ms`, `TRIM_REF = 136`, `DAC_2 = -35 ± 40`, `4×6` R4+R5 DC pedestal). Zero mid-run recalibration, zero `anchor_l2` (`anchor_l2 = 0`).

---

## 1. Transparency Statement: AI Agent View vs. Inventor's Skepticism

> **Important Note on Transparency:** To avoid premature claims or repeating past metric/interpretation pitfalls, this report explicitly separates the AI agent's preliminary interpretation from the inventor's independent scientific judgment.

- **Antigravity AI Agent's Preliminary Assessment (Confident in Signal):** Based on the matched 10-minute `LR = 0.035` vs. `LR = 0.0` runs below, the AI agent views the data as strong preliminary evidence of genuine Hadamard-FHP AC compensation: when learning is enabled (`R37`), Col 0 `TRUE ENOB` rises from `+0.01 b` (`OFF`) to `+1.62 b` (`ON`), Col 0 correlation rises from `0.710` to `0.953`, and 6-column pure `AC_RMSE` drops from `32.9 LSB` to `19.1 LSB` (`+4.67 dB` mean lift over 10 min; `+6.36 dB` at CP 6 / 12 min). In the matched `LR = 0.0` null control, weights remain frozen and `ON − OFF` lift disappears (`-0.11 b`).
- **Inventor's Stance (Olle Welin — Cautiously Positive, NOT Yet Convinced):** Olle Welin is **cautiously positive** about these observations, **but does NOT yet accept the AI agent's conclusion as proven**. Having previously been misled by seemingly convincing data and subtle artifacts in earlier rounds, he treats these results as **strictly preliminary** and wants to dig much deeper before drawing conclusions — in particular:
  1. Verifying in practice whether the **2-layer nonlinear neural network (`M(3) + M(8)`)** genuinely contributes nonlinear compensation (clean `OFF` vs. `M(8)`-only vs. `M(3)+M(8)` ON/OFF toggling), rather than a purely linear or partial effect.
  2. Stress-testing repeatability across longer runs, different weight/input regimes, and full transistor rework.

---

## 2. Asymmetric Hardware Test Setup (Intentional Physical Mismatch)

For this experiment, Card 1 had an **asymmetric mixed-transistor configuration**:

- **Compensation Network (`M(3)` and `M(8)`):** Still populated with the **original, lower-linearity `DOX3134A`** power-switch MOSFETs (~120 mΩ, ~200 LSB `W = 0` S-bend leakage, ~50–60% cell-to-cell gain spread).
- **Main Matrix (`M(33)`):**
  - **Only 2 cells — `M(33)[0,0]` and `M(33)[1,0]` (Rows 0 & 1 of Column 0)** — were reworked with **4 new ROHM `RU1C001UNTCL`** small-signal N-MOSFETs.
  - All remaining cells of `M(33)` (including Rows 2 & 3 of Column 0, and all of Columns 1–5) remained on **`DOX3134A`**.
- **Physical Consequence:** Because `RU1C001UNTCL` has **~2× higher transconductance gain** (`peak dY/dW = 33.6–38.0` vs. `14.2–19.5 LSB/LSB`) than `DOX3134A`, while `W_phys_direct` was still calibrated for `DOX3134A`, Column 0 experienced a **real physical ~2× row-gain mismatch** between Rows 0–1 and Rows 2–3. A single scalar column gain (`alpha[0]`) in `COMP OFF` cannot reconcile this mismatch, causing Col 0 `COMP OFF` to drop to `~0.0 b` (`corr ≈ 0.64–0.78`).

![Transistor Comparison: Sweep A Shared Y-Scale (RU1C001UNTCL vs DOX3134A)](figures/fig_ru1c001_vs_dox3134a_sweepA_w45_trim135.png)

![Direct Overlay: Solid = NEW RU1C001UNTCL vs Dashed = OLD DOX3134A](figures/fig_ru1c001_vs_dox3134a_overlay_solid_vs_dashed.png)

---

## 3. Active FHP (`R37`, `LR = 0.035`) vs. Matched Null Control (`LR = 0.0`)

Both runs used identical hardware, calibration protocol, and hyperparameters (`4×6` R4+R5 pedestal, `K = 16`, `fhp_avg = 1`, `Mom = 0.5`, `L2 = 320`, `anchor_l2 = 0`, `m3_shift = 4`, `m3_l2_scale = 32`, `w_clamp = 45`, `m3_r6_mask = 0x00`, `m8_r6_mask = 0x3F`, Eq. 7 sign fix, `step_w ≤ ±1 LSB` glitch clipping), differing **only** in learning rate (`LR = 0.035` vs. `LR = 0.0`).

### Matched 10-Minute Summary (`CP 1..5`, `t = 2..10 min`)
| Metric (Mean over `CP 1..5`, 10 min) | **`R37` Active FHP (`LR = 0.035`)** | **`R37_NULL` Control (`LR = 0.0`)** |
| :--- | :---: | :---: |
| **6-Col `COMP ON` TRUE ENOB** | **`+1.807 b`** (`CP 6 @ 12m: +1.939 b`) | `+1.019 b` |
| **6-Col `COMP OFF` TRUE ENOB** | `+1.031 b` (`CP 6 @ 12m: +0.882 b`) | `+1.130 b` |
| **6-Col Mean Lift (`ON − OFF`)** | **`+0.776 b` (`+4.67 dB`)** (`CP 6: +6.36 dB`) | **`-0.110 b` (`-0.66 dB`)** |
| **6-Col Pure `AC_RMSE` (`OFF → ON`)** | **`32.9 → 19.1 LSB` (`-42%`)** | `31.1 → 31.9 LSB` (`+3%`) |
| **Disturbed Col 0 `COMP OFF` ENOB / `corr`** | `+0.01 b` / `0.710` | `+0.25 b` / `0.766` |
| **Disturbed Col 0 `COMP ON` ENOB / `corr`** | **`+1.62 b` / `0.953`** | `+0.03 b` / `0.745` |
| **Disturbed Col 0 Lift (`ON − OFF`)** | **`+1.61 b` (`+9.7 dB`)** | **`-0.22 b`** |
| **Max Weight (`M(3)` / `M(8)`)** | `45 / 37 LSB` (`0` M8 clamped) | `23 / 1 LSB` (100% frozen) |

![R37 Active FHP vs Null Control and Col 0 Weight Trajectories](figures/fig_r37_active_vs_null_col0_weights.png)

---

## 4. Column 0 Weight Trajectories During `R37` (`M(3)` & `M(8)`)

During `R37` (`LR = 0.035`), both Layer 1 (`M(3)`) and Layer 2 (`M(8)`) moved decisively in Column 0 within the first 2 minutes (`CP 1`) and settled onto a stable plateau by `CP 4–6` (`8–12 min`) with **zero clamped weights in `M(8)`**:

### `M(3)[:, 0]` (Layer 1, Column 0 — `R0..R5` trainable, `R6/R7` locked)
| Checkpoint | `R0` | `R1` | `R2` | `R3` | `R4` | `R5` | `R6` (locked) | `R7` (locked) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Start (`t = 0m`)** | `+15` | `+3` | `+3` | `+4` | `+2` | `+5` | `-40` | `+40` |
| **CP 1 (`2m`)** | `+23` | `+12` | `-6` | `+5` | `+19` | `+15` | `-40` | `+40` |
| **CP 2 (`4m`)** | `+24` | `+9` | `-6` | `+6` | `+18` | `+12` | `-40` | `+40` |
| **CP 3 (`6m`)** | `+25` | `+6` | `-6` | `+6` | `+18` | `+9` | `-40` | `+40` |
| **CP 4 (`8m`)** | `+26` | `+6` | `-6` | `+6` | `+19` | `+6` | `-40` | `+40` |
| **CP 5 (`10m`)** | `+26` | `+6` | `-6` | `+6` | `+19` | `+6` | `-40` | `+40` |
| **CP 6 (`12m`)** | **`+26`** | **`+6`** | **`-6`** | **`+6`** | **`+19`** | **`+6`** | `-40` | `+40` |

### `M(8)[:, 0]` (Layer 2, Column 0 — `R0..R6` trainable, `0` clamped)
| Checkpoint | `R0` | `R1` | `R2` | `R3` | `R4` | `R5` | `R6` (bias) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Start (`t = 0m`)** | `+1` | `+1` | `+1` | `+1` | `+1` | `+1` | `0` |
| **CP 1 (`2m`)** | `-3` | `-37` | `-23` | `-10` | `-5` | `-8` | `0` |
| **CP 2 (`4m`)** | `-3` | `-31` | `-24` | `-10` | `-6` | `-7` | `0` |
| **CP 3 (`6m`)** | `-3` | `-29` | `-22` | `-10` | `-4` | `-8` | `0` |
| **CP 4 (`8m`)** | `-3` | `-31` | `-25` | `-11` | `-4` | `-9` | `0` |
| **CP 5 (`10m`)** | `-4` | `-31` | `-25` | `-11` | `-4` | `-9` | `0` |
| **CP 6 (`12m`)** | **`-4`** | **`-31`** | **`-26`** | **`-10`** | **`-2`** | **`-9`** | **`+1`** |

- In the `LR = 0.0` null control, both `M(3)[:, 0]` and `M(8)[:, 0]` stayed **100% identical to `Start`** across all 5 checkpoints (`0` LSB movement).

---

## 5. Planned Next Steps (Full Transistor Rework & Deeper 2-Layer Verification)

1. **Replace all transistors on Card 1:** Rework the full compensation network (**`M(3)`** and **`M(8)`**) and subsequently **`M(33)`** from `DOX3134A` to **`RU1C001UNTCL`** (cleaner `W = 0`, ~2× higher X-gain, ~10% cell matching).
2. **Evaluate additional transistor candidates:** Also test alternative small-signal MOSFETs (e.g. **`2SK3018`**, `8–13 Ω` R<sub>DS(on)</sub>) and consider symmetric N-JFETs (e.g. `MMBFJ113`) for future PCB revisions to further widen the linear triode window.
3. **Rigorous 2-Layer Nonlinear Ablation:** Run explicit 3-way ON/OFF verification (`COMP OFF` vs. `M(8)`-only vs. `M(3) + M(8)` ON) on fresh vectors to definitively determine how much of the gain comes from the **2-layer nonlinear `M(3) → Sigmoid(4) → M(8) → Sigmoid(10)` network** vs. Layer 2 alone.
