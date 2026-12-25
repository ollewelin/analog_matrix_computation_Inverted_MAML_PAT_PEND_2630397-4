#!/home/olle/anaconda3/bin/python
"""
live_gui_10strata_waterfall.py
Real-time 2x2 Dark-Mode Live Monitor for 10-Strata Temporal Sweeps (R56 / R57):
  - Top-Left:     Mean TRUE ENOB vs. Time (OFF red / ON cyan, like original GUI)
  - Top-Right:    2D Color-Coded Waterfall Heatmap (Stratum delay ms vs. Time min)
  - Bottom-Left:  Per-Stratum Profile: Mean ENOB across all 10 Delay Times (OFF vs. ON)
  - Bottom-Right: Mean RMSE (LSB) vs. Time + M(3)/M(8) Max Weight Readout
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

LOG_DIR = Path(__file__).resolve().parent.parent / "logs" / "allday_1stage_k1"


def find_latest_json():
    files = sorted(glob.glob(str(LOG_DIR / "*[Ss]trata*.json")), key=os.path.getmtime)
    return Path(files[-1]) if files else None


def main():
    plt.style.use("dark_background")
    fig, axs = plt.subplots(2, 2, figsize=(14.5, 8.6))
    fig.patch.set_facecolor("#0a0e16")
    fig.subplots_adjust(left=0.06, right=0.92, top=0.90, bottom=0.09, wspace=0.24, hspace=0.34)
    cax = fig.add_axes([0.932, 0.56, 0.014, 0.34])
    fig.canvas.manager.set_window_title("10-Strata Temporal Sweep Live Waterfall Monitor")

    last_sig = [None]

    def update(_frame):
        p = find_latest_json()
        if not p or not p.exists():
            return
        try:
            d = json.loads(p.read_text())
        except Exception:
            return
        cps = d.get("checkpoints", [])
        strata_us = d.get("strata_us", [])
        if not cps or not strata_us:
            return
        sig = (str(p), len(cps), cps[-1].get("total_steps", 0))
        if sig == last_sig[0]:
            return
        last_sig[0] = sig

        strata_ms = [u / 1000.0 for u in strata_us]
        t_cp = np.array([c["t_min"] for c in cps], dtype=float)
        mean_e = np.array([c["mean_enob"] for c in cps], dtype=float)
        mean_r = np.array([c["mean_rmse"] for c in cps], dtype=float)
        is_on = np.array([bool(c["train_on"]) for c in cps])
        m3_max = cps[-1]["m3_max"]
        m8_max = cps[-1]["m8_max"]
        trend = [b for b in d.get("t120_trend_curve", []) if b.get("cnt", 0) > 0]
        total_min_axis = max(20.5, float(d.get("total_min", 20)) + 0.5)

        # Build 2D ENOB matrix [n_strata x n_cp]
        Z = np.full((len(strata_us), len(cps)), np.nan)
        for j, c in enumerate(cps):
            ps = c.get("per_stratum", {})
            for i, u in enumerate(strata_us):
                if str(u) in ps:
                    Z[i, j] = ps[str(u)]["true_enob"]

        cur_state = "ON" if is_on[-1] else "OFF"
        fig.suptitle(
            f"10-Strata Live Monitor  |  {d.get('run_name', p.name)}  |  "
            f"CP {cps[-1]['cp']}/{d.get('total_min', 20)} ({cur_state})  |  Mean ENOB={mean_e[-1]:+.3f} b  |  "
            f"RMSE={mean_r[-1]:.1f} LSB  |  M3≤{m3_max} M8≤{m8_max}",
            fontsize=11.5, fontweight="bold", color="#e2e8f0", y=0.97
        )

        # 1. Top-Left: Mean TRUE ENOB vs Time + Yellow T120 Fine Trend
        ax = axs[0, 0]
        ax.clear(); ax.set_facecolor("#0f172a")
        ax.plot(t_cp, mean_e, color="#94a3b8", lw=1.2, alpha=0.5)
        ax.scatter(t_cp[~is_on], mean_e[~is_on], color="#ef4444", s=45, zorder=4, label="Training OFF (Frozen)")
        ax.scatter(t_cp[is_on], mean_e[is_on], color="#22d3ee", s=50, zorder=4, label="Training ON (M3+M8)")
        if trend:
            t_tr = [b["t_min"] for b in trend]
            e_tr = [b["enob"] for b in trend]
            tv = sum(b["cnt"] for b in trend)
            ax.plot(t_tr, e_tr, color="#facc15", lw=1.8, alpha=0.95, zorder=3, label=f"T120 Fine Trend ({len(trend)} bins, {tv:,} vecs)")
        for xv in d.get("vlines_min", [5, 10, 15]):
            ax.axvline(xv, color="#eab308", ls="--", lw=1.0, alpha=0.7)
        ax.axhline(0, color="#64748b", ls=":", lw=1.0)
        ax.set_title("Mean TRUE ENOB Across All 10 Strata + Yellow T120 Trend", fontsize=10, color="#e2e8f0")
        ax.set_xlabel("Time (min)"); ax.set_ylabel("Mean TRUE ENOB (bits)")
        ax.set_xlim(0, total_min_axis); ax.grid(alpha=0.25); ax.legend(loc="best", fontsize=7.8)

        # 2. Top-Right: 2D Color-Coded Waterfall Heatmap (x-axis in actual Time min)
        ax = axs[0, 1]
        ax.clear(); ax.set_facecolor("#0f172a")
        dt_cp = float(t_cp[1] - t_cp[0]) if len(t_cp) > 1 else float(t_cp[0])
        extent = [max(0.0, float(t_cp[0]) - dt_cp), float(t_cp[-1]), -0.5, len(strata_ms) - 0.5]
        im = ax.imshow(Z, aspect="auto", origin="lower", cmap="RdYlGn", vmin=-1.5, vmax=2.0, extent=extent)
        cax.clear()
        cb = fig.colorbar(im, cax=cax)
        cb.set_label("ENOB (bits)", fontsize=8.5)
        ax.set_yticks(range(len(strata_ms)))
        ax.set_yticklabels([f"{m:.3f}" for m in strata_ms], fontsize=7.5)
        for xv in d.get("vlines_min", [5, 10, 15]):
            ax.axvline(xv, color="white", ls="--", lw=1.1, alpha=0.85)
        ax.set_title("2D Waterfall: TRUE ENOB (Stratum ms vs. Time min)", fontsize=10, color="#e2e8f0")
        ax.set_xlabel("Time (min)"); ax.set_ylabel("Snapshot Delay (ms)")

        # 3. Bottom-Left: Per-Stratum Profile (OFF mean vs ON mean)
        ax = axs[1, 0]
        ax.clear(); ax.set_facecolor("#0f172a")
        x_idx = np.arange(len(strata_ms))
        off_cols = Z[:, ~is_on] if np.any(~is_on) else np.full((len(strata_ms), 1), np.nan)
        on_cols = Z[:, is_on] if np.any(is_on) else np.full((len(strata_ms), 1), np.nan)
        off_prof = np.nanmean(off_cols, axis=1)
        on_prof = np.nanmean(on_cols, axis=1)
        ax.bar(x_idx - 0.18, np.nan_to_num(off_prof, nan=0.0), 0.35, color="#dc2626", alpha=0.85, label="OFF Mean")
        if np.any(is_on):
            ax.bar(x_idx + 0.18, np.nan_to_num(on_prof, nan=0.0), 0.35, color="#06b6d4", alpha=0.9, label="ON Mean")
        ax.axhline(0, color="white", lw=0.7, alpha=0.5)
        ax.set_xticks(x_idx)
        ax.set_xticklabels([f"{m:.2f}" for m in strata_ms], fontsize=7.8, rotation=20)
        ax.set_title("Per-Stratum Performance Profile (Mean ENOB vs. Delay ms)", fontsize=10, color="#e2e8f0")
        ax.set_xlabel("Snapshot Delay (ms)"); ax.set_ylabel("Mean TRUE ENOB (bits)")
        ax.grid(axis="y", alpha=0.25); ax.legend(loc="best", fontsize=8)

        # 4. Bottom-Right: Mean RMSE (LSB) vs Time
        ax = axs[1, 1]
        ax.clear(); ax.set_facecolor("#0f172a")
        ax.plot(t_cp, mean_r, color="#94a3b8", lw=1.2, alpha=0.5)
        ax.scatter(t_cp[~is_on], mean_r[~is_on], color="#ef4444", s=45, zorder=4, label="Training OFF RMSE")
        ax.scatter(t_cp[is_on], mean_r[is_on], color="#22d3ee", s=50, zorder=4, label="Training ON RMSE")
        for xv in d.get("vlines_min", [5, 10, 15]):
            ax.axvline(xv, color="#eab308", ls="--", lw=1.0, alpha=0.7)
        ax.set_title("Mean Measured Error (RMSE, LSB) Across All 10 Strata", fontsize=10, color="#e2e8f0")
        ax.set_xlabel("Time (min)"); ax.set_ylabel("Mean RMSE (LSB)")
        ax.set_xlim(0, total_min_axis); ax.grid(alpha=0.25); ax.legend(loc="best", fontsize=8)

    _ani = FuncAnimation(fig, update, interval=3000, cache_frame_data=False)
    update(0)
    plt.show()


if __name__ == "__main__":
    main()
