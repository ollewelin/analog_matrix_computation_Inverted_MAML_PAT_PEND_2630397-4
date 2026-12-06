# Release Package: Card 2 (`1k / 1k`) 5-Strata Temporal Compensation `[5.00 .. 6.00 ms]` & 50% Weight Freeze (`2026-12-06`)

**Hardware:** Card 2 (`1k / 1k` 50/50 Passive Summing Attenuator, Dual-2T1C Crossbar, Trion T120F324 Master SoC + T20F256 Controller)  
**Firmware:** `HW_LOGIC: 0x20261128` | `T120_SOC_ETH_FW v2.2-MAML` (Crystal-Locked `10.000 ms` Hardware Frame Engine)  
**Dataset:** `reports_and_logs/card2_temporal_5strata_5to6ms_integral_frz50_r20_2.json` (`6,038` pairs, 5 strata `[5.00, 5.25, 5.50, 5.75, 6.00 ms]`, `ΔT = 1.00 ms`, `0` frozen weight diffs)  
**License & Notice:** `SHL-2.1` | *INVERTED MAML ANALOG MATRIX — PATENT PENDING SE 2630397-4*

---

## Key Verified Results (`6,038` Pairs, Cool-Start Cold DC Cal)

| Metric (`[5.00 .. 6.00 ms]`, `ΔT = 1.00 ms`) | `OFF` (Center) | `ON Frozen` (`LR = 0`) | Improvement |
| :--- | :---: | :---: | :---: |
| **Timeline (`P10` vs `P11`, 5-Strata Integral)** — ENOB Area | `5.44 bit·ms` | **`7.09 bit·ms`** | **`+1.66 bit·ms`** |
| **Timeline (`P10` vs `P11`, 5-Strata Integral)** — Loss Area | `109,458 LSB²·ms` | **`53,514 LSB²·ms`** | **`2.05×` reduction** |
| **2D Frozen Temporal Profile (`P10` vs `P11`, `LR=0`)** — ENOB Area | `5.73 bit·ms` | **`7.38 bit·ms`** | **`+1.65 bit·ms`** |
| **2D Frozen Temporal Profile (`P10` vs `P11`, `LR=0`)** — Loss Area | `105,167 LSB²·ms` | **`50,104 LSB²·ms`** | **`2.10×` reduction** |
| **Late-Stage Thermal Hold (`P14 OFF` vs `P13 ON Frozen`)** — ENOB Area | `5.30 bit·ms` | **`7.34 bit·ms`** | **`+2.04 bit·ms`** |
| **Late-Stage Thermal Hold (`P14 OFF` vs `P13 ON Frozen`)** — Loss Area | `117,773 LSB²·ms` | **`49,424 LSB²·ms`** | **`2.38×` reduction** |

![Live GUI 5-Strata Temporal Area ENOB Lift Monitor](figures/fig_temporal_5strata_live_gui_capture.jpg)

---

## Exact Reproducible Terminal Commands (`5.00 .. 6.00 ms`)

### Terminal 1 — Start Live GUI (`Training ON` / `Frozen LR=0` / `Reglering OFF` Zones + 2D Area Lift)
```bash
/home/olle/anaconda3/bin/python FPGA_code/temporal_5strata/temporal_5strata_live_gui.py
```

### Terminal 2 — Run 5-Strata `[5.00 .. 6.00 ms]` Temporal Bit-Slicing + 60% Thermal Stress + 50% Weight Freeze
*(Allow Card 2 to cool to room temperature before starting so `Cold DC Cal` captures a genuine cold baseline.)*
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

### Optional Step 3 — Regenerate Plots & Complete 9-Page Technical Report (with all 180 Colored Weights)
```bash
/home/olle/anaconda3/bin/python FPGA_code/temporal_5strata/generate_temporal_5strata_report.py \
  --json FPGA_code/logs/bit_slicing/card2_temporal_5strata_5to6ms_integral_frz50_r20_2.json
/home/olle/anaconda3/bin/python FPGA_code/temporal_5strata/generate_temporal_technical_report.py
```

---

## Package Contents
- `pc_python/`: `run_temporal_5strata_bitslicing.py`, `temporal_5strata_live_gui.py`, `generate_temporal_5strata_report.py`, `generate_temporal_technical_report.py`
- `reports_and_logs/`: `INVERTED_MAML_CARD2_TEMPORAL_5TO6MS_TECHNICAL_REPORT.{md,pdf}` (9 pages, all 180 colored weights), `CARD2_TEMPORAL_5STRATA_5TO6MS_REPORT.pdf`, `card2_temporal_5strata_5to6ms_integral_frz50_r20_2.json`
- `figures/`: Live GUI capture, real bench oscilloscope capture (`10.0 ms` refresh), 2D ENOB/Loss Area plot, 16-minute integral timeline, and all 5 colored 180-weight trajectory plots (`all_weights`, `w8_msb_by_col`, `w8_lsb_by_col`, `w3_msb_by_col`, `w3_lsb_by_col`).
