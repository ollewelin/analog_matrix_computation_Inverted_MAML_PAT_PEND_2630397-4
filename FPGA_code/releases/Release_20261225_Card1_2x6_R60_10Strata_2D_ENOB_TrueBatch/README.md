# Release 2026-12-25 — Card 1 `2×6` `R60` 10-Strata 2D ENOB Surface (True Accumulated Batch, `Mom = 0.90`)

This release archives the restored 2-layer T120 firmware, the true multi-strata gradient-accumulation runner (`K = 16 × 10 = 160` refresh pulses per single weight update), the 2D waterfall live monitor, figures, and the `R60` PDF report.

## Honest Engineering Note (Why ~1.0–1.3 b ENOB Matters — and Doesn't)
- **Absolute ENOB reality check:** `~1.0–1.3 b` ENOB is **extremely poor** as a standalone compute metric — even a trivial digital ternary system (`{-1, 0, +1}`, `log2(3) ≈ 1.58` bits) using simple summation without any analog matrix multiplication beats this easily.
- **Planned hardware upgrades:** Replacing the 252 MOSFETs (`DOX3134A → RU1C001UNTCL / 2SK3018`) for clean triode linearity and adding **individual per-column anti-clamp analog DC-offset DACs** are planned to remove coarse static error and raise overall ENOB.
- **The key insight:** This experiment is **not** about chasing absolute ENOB yet — it is about investigating and proving the **Injected Forward Hadamard Propagation (FHP) in-situ 2-layer analog neural network principle** on unknown physical silicon (including flattening the entire 2D `ENOB(t_stratum, t_train)` surface across `3.30–3.70 ms` with zero backpropagation).

## Contents
- `firmware_src/`: Restored 2-layer `maml_platform.c`, `main.c`, `Makefile`.
- `scripts/`: `run_10strata_r60_true_batch_mom0p9.py`, `run_10strata_off_on_toggle.py`, `live_gui_10strata_waterfall.py`.
- `report/`: `R60_TRUE_BATCH_10STRATA_3P3TO3P7MS_2D_ENOB_REPORT.pdf`, `.md`, and `figures/`.
