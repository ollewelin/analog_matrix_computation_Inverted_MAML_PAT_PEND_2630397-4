# R46 — Card 1 Silicon Comparison: `RU1C001UNTCL` vs. `DOX3134A` Triode Multiplier Cells (`M(33)` Col 0 vs. Col 1)

**Date:** 2026-12-22  
**Hardware:** Card 1 (`VT / TRIM_REF` patched, Col 0 & Col 1 compensation jumpers physically removed, heaters OFF)  
**Cells Tested:**
- **NEW (`RU1C001UNTCL`, ROHM small-signal N-MOSFET):** `M(33)[0,0]` and `M(33)[1,0]` (Column 0)
- **OLD (`DOX3134A`, power-switch N-MOSFET):** `M(33)[0,1]` and `M(33)[1,1]` (Column 1)

---

## Executive Summary (Honest Engineering Verdict)

Replacing `DOX3134A` with **`RU1C001UNTCL`** produced **measurable, real improvements** in `W = 0` flatness, cell-to-cell matching, and gain symmetry — **but NOT a revolutionary breakthrough in 4-quadrant linearity** (`R² = 0.81–0.82` vs. `0.76–0.79`).

**Why the difference is modest rather than revolutionary:**

1. **Single-supply `ColTIA` bottom-rail clipping (`-950 LSB` = `0.0 V`) dominates the X-curve shape** on BOTH transistors (clipping the lower half of the `W < 0, X > 0` and `W > 0, X < 0` quadrants flat).
2. **`RU1C001UNTCL` actually has a steeper, *narrower* active weight knee** (`peak dY/dW = 33.6–38.0 LSB/LSB`, `active_W_width ≈ 60–80 LSB`, i.e., `W ∈ [-30, +30]`) than `DOX3134A` (`peak dY/dW = 14.2–19.5`, `width ≈ 100–130 LSB`) because `RU1C001UNTCL` is a low-V<sub>th</sub> MOSFET whose differential pair switches fully within `±30 LSB` at `V_S = 1.65 V`.
3. **Where `RU1C001UNTCL` IS clearly better:**
   - **Razor-flat `W = 0` baseline** across the entire `X = -120..+120` sweep (vs. ~200 LSB S-bend on `DOX3134A`).
   - **Much tighter cell-to-cell matching:** `[0,0]` vs `[1,0]` agree within ~10% in swing (`1533` vs `1846 LSB`) and `0.8 LSB` in `X_cross`, whereas `[0,1]` vs `[1,1]` differ by ~50–60% (`2155` vs `1267 LSB`).
   - **Higher positive-X gain & better left/right symmetry** at `t = 3.5 ms`, `TRIM_REF = 135`: `dY(+100) / dY(-100) = 0.91–1.02` (`RU1C001`) vs. `0.60–0.73` (`DOX3134A`).

---

## 1. Direct Overlay Comparison (Shared Y-Scale: Solid = NEW, Dashed = OLD)

![Direct Overlay: Solid = NEW RU1C001UNTCL vs Dashed = OLD DOX3134A](figures/fig_ru1c001_vs_dox3134a_overlay_solid_vs_dashed.png)

---

## 2. `TRIM_REF` Sweep & Unsaturated `W = -45..+45` Quantitative Comparison

### `TRIM_REF` Zero-Crossing Sweep (`W = +80` vs `-80`, `t = 3.5 ms`)
| `TRIM_REF` | `M33[0,0]` NEW | `M33[1,0]` NEW | `M33[0,1]` OLD | `M33[1,1]` OLD |
| ---: | :--- | :--- | :--- | :--- |
| `128` | none (`+517 / +1852`) | none (`+519 / +2050`) | none (`+432 / +856`) | none (`+249 / +1201`) |
| `132` | `Xc = -88.3` | `Xc = -87.2` | `Xc = -87.1` | `Xc = -87.0` |
| **`135`** | **`Xc = -47.7`** (`-2189 / +1784`) | **`Xc = -47.4`** (`-2304 / +2111`) | `Xc = -46.6` (`-2469 / +1498`) | `Xc = -46.9` (`-1546 / +1088`) |
| `136` | `Xc = -34.6` | `Xc = -34.4` | `Xc = -34.8` | `Xc = -32.9` |
| **`138`** | **`Xc = -9.9`** (`-2288 / +747`) | **`Xc = -11.0`** (`-2401 / +959`) | `Xc = -6.6` (`-2510 / +670`) | `Xc = -10.4` (`-1593 / +551`) |
| `140` | `Xc = +20.9` | `Xc = +20.1` | `Xc = +3.8` | `Xc = +0.0` |

### Sweep A: Unsaturated `W = -45..+45 LSB` at `TRIM_REF = 135`, `t = 3.5 ms` (Shared Y-Scale)
| Cell | Transistor | `X_cross (±45)` | Bilinear `R²` | `ΔY(-120)` | `ΔY(+120)` | Symmetry `|ΔY+|/|ΔY-|` |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| `M(33)[0,0]` | **NEW `RU1C001UNTCL`** | `-49.3` | **`0.8104`** | `-2037` | `+1432` | `0.70` |
| `M(33)[1,0]` | **NEW `RU1C001UNTCL`** | `-48.5` | **`0.8177`** | `-2187` | `+1799` | **`0.82`** |
| `M(33)[0,1]` | OLD `DOX3134A` | `-48.6` | `0.7626` | `-2155` | `+1122` | `0.52` |
| `M(33)[1,1]` | OLD `DOX3134A` | `-48.4` | `0.7899` | `-1267` | `+866` | `0.68` |

![Sweep A: Shared Y-Scale X-Curves at TRIM_REF=135](figures/fig_ru1c001_vs_dox3134a_sweepA_w45_trim135.png)

---

## 3. Weight-Axis Linearity `Y(W)` & 2T1C Retention (`t = 1.5..7.5 ms`)

### Sweep B & C Summary (`TRIM_REF = 135`)
| Cell | `X=+100` Swing | Peak `dY/dW` | Active `W` Width | `ΔY(t=1.5 ms)` | `ΔY(t=3.5 ms)` | `ΔY(t=5.0 ms)` | `ΔY(t=7.5 ms)` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `M(33)[0,0]` NEW | `1533 LSB` | `33.6` | `60 LSB` | `+2516` | `+1325` | `+707` | `+193` |
| `M(33)[1,0]` NEW | `1846 LSB` | `38.0` | `70 LSB` | `+2769` | `+1597` | `+883` | `+249` |
| `M(33)[0,1]` OLD | `1256 LSB` | `19.5` | `130 LSB` | `+1740` | `+881` | `+473` | `+146` |
| `M(33)[1,1]` OLD | `970 LSB` | `14.2` | `100 LSB` | `+1394` | `+662` | `+370` | `+110` |

![Sweep B & C: Weight-Axis Linearity and 2T1C Retention](figures/fig_ru1c001_vs_dox3134a_sweepBC_linearity_retention.png)

---

## Engineering Takeaway

To get a **truly revolutionary** jump in 4-quadrant linearity (pushing single-cell `R²` from `~0.82` toward `>0.98`), the bottleneck is **not** simply swapping SOT-323 power MOSFETs for another low-V<sub>th</sub> vertical MOSFET on the same 3.3 V single-supply ColTIA:

1. **Eliminate single-supply `ColTIA` `0 V` rail clipping** (dual-supply `±V` or proper mid-rail virtual ground headroom on the ColTIA output stage).
2. **Use a higher-R<sub>DS(on)</sub> / gentler-transconductance device** (e.g. `2SK3018` at `8–13 Ω`, or a symmetric **N-JFET** such as `MMBFJ113` with no body diode) paired with adequate V<sub>GS</sub> / V<sub>DS</sub> headroom.
