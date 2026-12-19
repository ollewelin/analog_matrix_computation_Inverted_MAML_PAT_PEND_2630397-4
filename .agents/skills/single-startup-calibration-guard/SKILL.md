---
name: single-startup-calibration-guard
description: Mandatory measurement & patent honesty rule for Inverted MAML: ONLY ONE single start-up pre-calibration (DC reference, gain, W_null) is permitted per run/test. No per-row, per-sample, or dynamic runtime re-calibration/offset-dribbling without explicit user approval.
---

# Single Start-Up Calibration Guard (MANDATORY RULE)

## Core Rule
1. **ONE Start-Up Calibration Only:**
   - Every hardware experiment, cell characterization, matrix sweep, or training run may perform **at most ONE single start-up pre-calibration** (e.g., measuring one fixed `DC_REF` at `X=0, W=0`, or one fixed start-up `alpha`/`beta`/`W_null` map before the test begins).
   - Once start-up calibration is complete, that exact reference **MUST remain frozen and unchanged** for every single measurement, row, column, and sample in the test or run.

2. **Strictly Forbidden ("Mät-tricks" / Dribbling):**
   - **NEVER** subtract a separate `Y(0, W)` per weight row to artificially force `X = 0` to `0.0` across rows.
   - **NEVER** dynamically re-calibrate `alpha`, `beta`, `DC_REF`, or `W_null` from sample to sample or checkpoint to checkpoint during runtime.
   - **NEVER** hide DC drift or weight-induced DC shift (`W -> Y(0)`) by re-centering each point against its own local baseline.
   - The core purpose of the Inverted MAML patent is that **only the autonomous dynamic compensation network (FHP)** handles drift and nonlinearity during runtime — NOT software re-calibration!

3. **Explicit User Approval Required for Any Exception:**
   - If a specific diagnostic ever genuinely requires changing calibration between samples, rows, or strata, **the agent MUST ask and receive explicit approval from the user BEFORE running or presenting it**, and clearly label it as an approved exception.
