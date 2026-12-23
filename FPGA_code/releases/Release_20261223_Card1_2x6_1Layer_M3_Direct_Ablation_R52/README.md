# Release 2026-12-23 — Card 1 `2×6` 1-Layer `M(3)` Direct Bypass Ablation (`R52` / `H04`)

This archive preserves the temporary 1-layer hardware-bypass firmware (`M(3) → Sigmoid(4) → 1k → SUM(35) → ADC(49)`, with `M(8) → Sigmoid(10)` disconnected), runner script, figures, and PDF report (`R52`) used to compare 1-layer vs. 2-layer (`R50` / `R51`) thermal compensation on Card 1.

## Key Conclusion
- **2-layer nonlinear compensation (`M(3) → Sigmoid(4) → M(8) → Sigmoid(10)`) is decisively superior to 1-layer (`M(3)` direct):** even when only one layer is trained at a time while the other is held frozen (`R50` / `R51`), the 2-layer nonlinear architecture achieves `~+0.6 b` higher ENOB (`+1.86–1.95 b` vs. `+1.25 b`) and `~2×` lower RMSE (`11–14 LSB` vs. `26.1 LSB`) under thermal stress.

## Contents
- `firmware_src/`: Temporary 1-layer `maml_platform.c`, `main.c`, `Makefile` (`grad_m3 = sens_m3 * (-err49)`).
- `scripts/`: `run_1stage_k1_true_enob.py`.
- `report/`: `R52_H04_1LAYER_M3_DIRECT_VS_R50_REPORT.pdf`, `.md`, and `figures/`.
