#!/usr/bin/env python3
"""
Clean Live Monitor GUI for 1-Stage K=1 TRUE-ENOB All-Day Sweep (DISPLAY=:1).
Displays ONLY honest, signal-relative metrics:
  - TRUE ENOB = log2(sig_RMS / RMSE) (COMP ON vs COMP OFF)
  - Real correlation corr(y, z_target) & raw sig_RMS vs RMSE (LSB)
  - Latest T120 1/100 verified hardware truth vector (z_target vs ADC49)
  - Per-column TRUE ENOB (Col 0..5) + active weight magnitudes & run scoreboard
"""
import glob
import json
import os
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
LOG_DIR = REPO_ROOT / "FPGA_code" / "logs" / "allday_1stage_k1"


def find_latest_json():
    files = sorted(glob.glob(str(LOG_DIR / "*.json")), key=os.path.getmtime)
    return files[-1] if files else None


def main():
    plt.style.use("dark_background")
    fig, axes = plt.subplots(2, 2, figsize=(15, 8.8))
    fig.patch.set_facecolor("#0b0f17")
    ax_enob, ax_corr, ax_spot, ax_cols = axes.flat

    def update(_frame):
        latest = find_latest_json()
        for ax in (ax_enob, ax_corr, ax_spot, ax_cols):
            ax.clear()
            ax.set_facecolor("#111827")
            ax.grid(True, alpha=0.22, linestyle="--")

        if not latest:
            fig.suptitle("1-Stage K=1 TRUE-ENOB Monitor — Waiting for first checkpoint (2 min)...", fontsize=13, fontweight="bold", color="#f8fafc")
            return

        try:
            with open(latest) as f:
                d = json.load(f)
        except Exception:
            return

        run_name = Path(latest).stem
        cfg = d.get("config", {})
        cps = d.get("checkpoints", [])
        off0 = d.get("initial_off", {})
        spots = d.get("spot_checks_1in100", [])

        fig.canvas.manager.set_window_title(f"1-Stage K=1 TRUE-ENOB Live Monitor | {run_name}")
        fig.suptitle(
            f"1-Stage K=1 TRUE-ENOB Monitor | {run_name}  "
            f"(LR={cfg.get('lr')}, Mom={cfg.get('mom')}, L2={cfg.get('l2')}, t={cfg.get('delay_us',5000)/1000:.1f}ms, Heaters OFF)",
            fontsize=12.5, fontweight="bold", color="#f8fafc",
        )

        # --- Panel 1: Cumulative TRUE ENOB (ON vs OFF) ---
        t_x = [0.0] + [c["cum_min"] for c in cps]
        off_enob = [off0.get("true_enob", 0.0)] + [c["off"]["true_enob"] for c in cps]
        on_enob = [off0.get("true_enob", 0.0)] + [c["frz"]["true_enob"] for c in cps]
        ax_enob.axhline(0.0, color="#94a3b8", linestyle=":", linewidth=1.2, label="0.0 b (SNR = 0 dB)")
        ax_enob.plot(t_x, off_enob, "r--o", linewidth=1.8, markersize=5, label="COMP OFF (20 fresh vecs)")
        ax_enob.plot(t_x, on_enob, "#22d3ee", marker="o", linewidth=2.4, markersize=6, label="COMP ON FRZ (40 fresh vecs)")
        if len(t_x) > 1:
            ax_enob.fill_between(t_x, off_enob, on_enob, where=(np.array(on_enob) >= np.array(off_enob)),
                                 color="#10b981", alpha=0.22, interpolate=True)
            ax_enob.fill_between(t_x, off_enob, on_enob, where=(np.array(on_enob) < np.array(off_enob)),
                                 color="#ef4444", alpha=0.18, interpolate=True)
            tr_curve = d.get("t120_trend_curve", [])
            if tr_curve:
                tr_t = [p["t_min"] for p in tr_curve]
                tr_e = [p["enob"] for p in tr_curve]
                tr_cnt = sum(p["cnt"] for p in tr_curve)
                ax_enob.plot(tr_t, tr_e, color="#facc15", linewidth=2.2, marker=".", markersize=4,
                             label=f"T120 Fine Trend ({len(tr_curve)} bins, {tr_cnt} vecs)")
            last = cps[-1]
            ax_enob.set_title(
                f"ÄKTA ENOB = log2(sig_RMS/RMSE) | Now: ON={last['frz']['true_enob']:+.3f}b vs OFF={last['off']['true_enob']:+.3f}b "
                f"(Lift {last['lift_snr_db']:+.2f} dB | M3≤{last['m3_max']} M8≤{last['m8_max']})",
                fontsize=10.5, color="#e2e8f0",
            )
        else:
            ax_enob.set_title("ÄKTA ENOB = log2(sig_RMS/RMSE) — Waiting for CP 1 (2 min)...", fontsize=10.5)
        ax_enob.set_xlabel("Cumulative Training Time (min)")
        ax_enob.set_ylabel("TRUE ENOB (bits)")
        ax_enob.legend(loc="best", fontsize=8.5)

        # --- Panel 2: Correlation & sig_RMS vs RMSE ---
        off_corr = [off0.get("mean_corr", 0.0)] + [c["off"]["mean_corr"] for c in cps]
        on_corr = [off0.get("mean_corr", 0.0)] + [c["frz"]["mean_corr"] for c in cps]
        ax_corr.plot(t_x, off_corr, "r--s", linewidth=1.6, markersize=5, label="corr(y, x·W) OFF")
        ax_corr.plot(t_x, on_corr, "#a78bfa", marker="s", linewidth=2.3, markersize=6, label="corr(y, x·W) ON (FRZ)")
        ax_corr.set_ylim(-0.2, 1.05)
        ax_corr.set_xlabel("Cumulative Training Time (min)")
        ax_corr.set_ylabel("Mean 6-Col Correlation")
        if cps:
            last = cps[-1]
            ax_corr.set_title(
                f"Real Vector Correlation | ON sig={last['frz']['sig_rms']:.1f} LSB vs RMSE={last['frz']['rmse']:.1f} LSB (AC={last['frz']['ac_rmse']:.1f})",
                fontsize=10.5, color="#e2e8f0",
            )
        else:
            ax_corr.set_title(f"Real Vector Correlation | Initial OFF sig={off0.get('sig_rms',0):.1f} vs RMSE={off0.get('rmse',0):.1f}", fontsize=10.5)
        ax_corr.legend(loc="lower right", fontsize=8.5)

        # --- Panel 3: Latest Verified 1/100 T120 Truth Spot-Check ---
        if spots:
            sp = spots[-1]
            cols = np.arange(6)
            bet = np.array(sp["beta"], dtype=float)
            zt = np.array(sp["z_target"], dtype=float) - bet
            ad = np.array(sp["adc49_sig"], dtype=float) - bet
            w = 0.36
            ax_spot.bar(cols - w / 2, zt, width=w, color="#38bdf8", label="Digital Truth (z_target - β)")
            ax_spot.bar(cols + w / 2, ad, width=w, color="#f59e0b", label="Physical Silicon (ADC49 - β)")
            ax_spot.axhline(0, color="#94a3b8", linewidth=0.8)
            ax_spot.set_xticks(cols)
            ax_spot.set_xticklabels([f"Col {i}" for i in range(6)])
            ax_spot.set_ylabel("AC Output (LSB relative to β)")
            ax_spot.set_title(
                f"Latest 1/100 T120 Truth Spot (epoch={sp['epoch']}) | x_in={sp['x_ref']}",
                fontsize=10, color="#e2e8f0",
            )
            ax_spot.legend(loc="best", fontsize=8.5)
        else:
            ax_spot.set_title("1/100 T120 Truth Spot-Check (updating every 100 steps)", fontsize=10.5)

        # --- Panel 4: Cumulative Mean Per-Column TRUE ENOB (CP 1..N) ---
        cols = np.arange(6)
        w = 0.36
        if cps:
            e_off = np.mean([cp["off"]["col_enobs"] for cp in cps], axis=0)
            e_on = np.mean([cp["frz"]["col_enobs"] for cp in cps], axis=0)
            last = cps[-1]
            t_arr = np.array([0.0] + [cp["cum_min"] for cp in cps], dtype=float)
            diff_arr = np.array([0.0] + [cp["frz"]["true_enob"] - cp["off"]["true_enob"] for cp in cps], dtype=float)
            net_area = float(np.trapz(diff_arr, t_arr))
            ax_cols.bar(cols - w / 2, e_off, width=w, color="#ef4444", alpha=0.75, label=f"COMP OFF (mean {np.mean(e_off):+.2f}b)")
            ax_cols.bar(cols + w / 2, e_on, width=w, color="#10b981", alpha=0.85, label=f"COMP ON (mean {np.mean(e_on):+.2f}b)")
            ax_cols.set_title(
                f"Cumulative Mean Per-Column ÄKTA ENOB (CP 1..{last['cp']}, {last['cum_min']:.0f} min) | Net Area: {net_area:+.2f} bit·min",
                fontsize=10.0, color="#e2e8f0",
            )
        elif off0.get("col_enobs"):
            ax_cols.bar(cols, off0["col_enobs"], width=0.5, color="#ef4444", alpha=0.75, label="Initial COMP OFF")
            ax_cols.set_title("Per-Column ÄKTA ENOB (Initial OFF Baseline)", fontsize=10.5)
        ax_cols.axhline(0.0, color="#94a3b8", linestyle=":", linewidth=1.0)
        ax_cols.set_xticks(cols)
        ax_cols.set_xticklabels([f"Col {i}" for i in range(6)])
        ax_cols.set_ylabel("TRUE ENOB (bits)")
        ax_cols.legend(loc="best", fontsize=8.5)

        plt.tight_layout(rect=[0, 0, 1, 0.94])

    _ani = FuncAnimation(fig, update, interval=5000, cache_frame_data=False)
    plt.show()


if __name__ == "__main__":
    main()
