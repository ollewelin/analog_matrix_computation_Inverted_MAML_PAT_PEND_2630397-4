#!/usr/bin/env python3
"""Isolated Live GUI for 5-Strata Temporal Bit-Slicing [5.0 .. 6.0 ms].

Displays:
  1. 5-Strata ENOB Area (bit*ms) timeline with clear vertical transition lines & shaded zones:
       - Green solid line  : Training ON (Active)
       - Yellow dashed line: Frozen Trained Weights (LR=0)
       - Red solid line    : Reglering OFF (Center)
  2. 2D Temporal Profile ENOB(t) across [5.00 .. 6.00 ms] with shaded Area ENOB Lift (bit*ms)
Reads from FPGA_code/temporal_5strata/temporal_live_status.json (or falls back to
the latest saved temporal JSON log for offline replay/inspection).
"""

import json
import os
import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

LIVE_JSON = "FPGA_code/temporal_5strata/temporal_live_status.json"
FALLBACK_JSON = "FPGA_code/logs/bit_slicing/card2_temporal_5strata_5to6ms_integral_frz50_r20.json"

# Default 14-phase schedule (minutes) used if live status JSON omits state flags
DEFAULT_SCHEDULE = [
    (0.0, 0.5, True, 0.25, "P1"),
    (0.5, 1.0, False, None, "P2"),
    (1.0, 3.0, True, 2.0, "P3"),
    (3.0, 3.5, False, None, "P4"),
    (3.5, 5.5, True, 4.5, "P5"),
    (5.5, 6.0, False, None, "P6"),
    (6.0, 8.0, True, 7.0, "P7"),
    (8.0, 8.5, False, None, "P8"),
    (8.5, 10.5, True, 9.5, "P9"),
    (10.5, 11.0, False, None, "P10"),
    (11.0, 13.0, True, 12.0, "P11"),
    (13.0, 13.5, False, None, "P12"),
    (13.5, 15.5, True, 14.5, "P13"),
    (15.5, 16.0, False, None, "P14"),
]


def compute_area_lift(delays_ms, y_on, y_off):
    if len(delays_ms) < 2:
        return 0.0, 0.0
    area = float(np.trapz(np.array(y_on) - np.array(y_off), x=np.array(delays_ms)))
    mean_lift = area / max(1e-6, delays_ms[-1] - delays_ms[0])
    return area, mean_lift


def infer_state(r: dict) -> str:
    """Return 'OFF', 'TRAIN', 'FROZEN', or 'FROZEN_M8_ONLY' for a history sample."""
    if "reglering_on" in r:
        if not r["reglering_on"]:
            return "OFF"
        if r.get("m3_centered_hold"):
            return "FROZEN_M8_ONLY"
        return "FROZEN" if r.get("weights_frozen_hold") else "TRAIN"
    tm = float(r["elapsed_s"]) / 60.0
    for t0, t1, reg, t_frz, _lbl in DEFAULT_SCHEDULE:
        if t0 <= tm < t1:
            if not reg:
                return "OFF"
            return "FROZEN" if (t_frz is not None and tm >= t_frz) else "TRAIN"
    return "OFF"


def main():
    plt.style.use("dark_background")
    fig, (ax_tl, ax_2d) = plt.subplots(2, 1, figsize=(13, 8.4), gridspec_kw={"height_ratios": [1.35, 1.0]})
    fig.canvas.manager.set_window_title("Inverted MAML: 5-Strata Temporal Area ENOB Lift Monitor")

    def update(_frame):
        src = LIVE_JSON if os.path.exists(LIVE_JSON) else (FALLBACK_JSON if os.path.exists(FALLBACK_JSON) else None)
        if not src:
            return
        try:
            with open(src) as f:
                d = json.load(f)
        except Exception:
            return

        hist = d.get("history", [])
        tp = d.get("temporal_profiles", {})
        meta = d.get("metadata", {})
        n_strata = int(meta.get("num_strata", 5))
        t_min_ms = float(meta.get("t_min_us", 5000)) / 1000.0
        t_max_ms = float(meta.get("t_max_us", 6000)) / 1000.0
        win_lbl = f"{n_strata}-Strata [{t_min_ms:.2f}..{t_max_ms:.2f} ms]"
        fig.canvas.manager.set_window_title(f"Inverted MAML: {win_lbl} Temporal ENOB Monitor")
        ax_tl.clear()
        ax_2d.clear()

        if hist:
            t_min = [r["elapsed_s"] / 60.0 for r in hist]
            comb = [r["combined_enob_raw"] for r in hist]
            states = [infer_state(r) for r in hist]

            # Build contiguous state segments for shaded regions & vertical transition lines
            segs = []
            seg_start = 0
            for i in range(1, len(states)):
                if states[i] != states[seg_start]:
                    segs.append((t_min[seg_start], t_min[i], states[seg_start]))
                    seg_start = i
            segs.append((t_min[seg_start], t_min[-1], states[seg_start]))

            seen = {"TRAIN": False, "FROZEN": False, "FROZEN_M8_ONLY": False, "OFF": False}
            style_map = {
                "TRAIN": ("#22c55e", "-", 0.10, "Training ON (Active)"),
                "FROZEN": ("#facc15", "--", 0.11, "Frozen M3+M8 (LR=0)"),
                "FROZEN_M8_ONLY": ("#e879f9", "-.", 0.13, "M3 Centered / M8 Only (LR=0)"),
                "OFF": ("#ef4444", "-", 0.14, "Reglering OFF (Center)"),
            }
            for t0, t1, st in segs:
                col, ls, alp, lbl = style_map[st]
                ax_tl.axvspan(t0, max(t1, t0 + 0.01), color=col, alpha=alp, linewidth=0)
                ax_tl.axvline(
                    t0, color=col, linestyle=ls, linewidth=1.7, alpha=0.92,
                    label=lbl if not seen[st] else None,
                )
                seen[st] = True

            ax_tl.plot(t_min, comb, color="#38bdf8", linewidth=1.5, label=f"Mean ENOB [{t_min_ms:.2f}..{t_max_ms:.2f} ms] (bits)")
            ax_tl.axhline(8.0, color="#94a3b8", linestyle=":", linewidth=1.0, label="8.0 bits Ref")

            # Phase labels along top
            y_lo = min(comb) - 0.35
            y_hi = max(comb) + 0.55
            ax_tl.set_ylim(y_lo, y_hi)
            t_max_cur = t_min[-1]
            for t0, t1, reg, _tf, plbl in DEFAULT_SCHEDULE:
                if t0 <= t_max_cur:
                    xm = min(0.5 * (t0 + t1), t_max_cur)
                    c_txt = "#4ade80" if reg else "#f87171"
                    ax_tl.text(xm, y_hi - 0.12, plbl, ha="center", va="top", fontsize=8, fontweight="bold", color=c_txt)

            cur_st = states[-1]
            cur_badge = {
                "TRAIN": "TRAINING ON",
                "FROZEN": "FROZEN M3+M8 (LR=0)",
                "FROZEN_M8_ONLY": "M3 CENTERED / M8 ONLY (LR=0)",
                "OFF": "REGLERING OFF (CENTER)",
            }[cur_st]
            ax_tl.set_title(
                f"{win_lbl} Temporal Timeline ({len(hist)} pairs) | NOW: {cur_badge}",
                fontweight="bold",
            )
            ax_tl.set_ylabel("Mean Combined ENOB (bits)")
            ax_tl.set_xlabel("Elapsed Time (min)")
            ax_tl.grid(True, alpha=0.22)
            ax_tl.legend(loc="lower left", fontsize=8.2, ncol=2, framealpha=0.82)

        # Show P10 vs P11 if present, else P4 vs P5
        pair = ("P10", "P11") if ("P10" in tp and "P11" in tp) else (("P4", "P5") if ("P4" in tp and "P5" in tp) else None)
        if pair:
            k_off, k_on = pair
            keys = sorted(tp[k_off], key=lambda s: int(s))
            xs = [tp[k_off][k]["delay_ms"] for k in keys]
            y_off = [tp[k_off][k]["comb_mean"] for k in keys]
            y_on = [tp[k_on][k]["comb_mean"] for k in keys]
            area, mean_lift = compute_area_lift(xs, y_on, y_off)
            ax_2d.plot(xs, y_on, "o-", color="#38bdf8", linewidth=2.2, label=f"{k_on} (Frozen Trained Weights, LR=0)")
            ax_2d.plot(xs, y_off, "s--", color="#ef4444", linewidth=2.0, label=f"{k_off} (Reglering OFF / Center)")
            ax_2d.fill_between(xs, y_off, y_on, color="#22c55e", alpha=0.28, label=f"ENOB Area Lift = {area:+.2f} bit·ms (avg {mean_lift:+.2f} b)")
            ax_2d.set_title(f"2D Temporal Area ENOB Lift: {k_on} vs {k_off} Across [{t_min_ms:.2f}..{t_max_ms:.2f} ms]", fontweight="bold")
            ax_2d.set_xlabel("Snapshot Delay After Refresh (ms)")
            ax_2d.set_ylabel("Combined ENOB (bits)")
            ax_2d.grid(True, alpha=0.25)
            ax_2d.legend(loc="best", fontsize=8.5)
        else:
            ax_2d.text(
                0.5, 0.5,
                f"Waiting for {win_lbl} 2D Temporal Sweep...",
                ha="center", va="center", transform=ax_2d.transAxes, color="#cbd5e1",
            )

        fig.subplots_adjust(left=0.07, right=0.98, top=0.94, bottom=0.07, hspace=0.30)

    _ani = FuncAnimation(fig, update, interval=2000, cache_frame_data=False)
    plt.show()


if __name__ == "__main__":
    main()
