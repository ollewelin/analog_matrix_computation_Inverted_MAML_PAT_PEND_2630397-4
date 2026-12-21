#!/usr/bin/env python3
"""Compute and plot least-squares linear trends for COMP ON (green) vs COMP OFF (red)."""
import glob
import json
import os
import sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
LOG_DIR = REPO_ROOT / "FPGA_code" / "logs" / "allday_1stage_k1"


def main():
    args = [a for a in sys.argv[1:] if a != "--no-show"]
    no_show = "--no-show" in sys.argv[1:]

    if args:
        json_path = Path(args[0])
    else:
        files = sorted(glob.glob(str(LOG_DIR / "*.json")), key=os.path.getmtime)
        if not files:
            print(f"No JSON logs found in {LOG_DIR}")
            sys.exit(1)
        json_path = Path(files[-1])

    d = json.load(open(json_path))
    cps = d.get("checkpoints", [])
    if len(cps) < 2:
        print(f"{json_path.name}: behöver minst 2 checkpoints (har {len(cps)})")
        return

    t = np.array([cp["cum_min"] for cp in cps], dtype=float)
    on = np.array([cp["frz"]["true_enob"] for cp in cps], dtype=float)
    off = np.array([cp["off"]["true_enob"] for cp in cps], dtype=float)
    lift = on - off

    t_full = np.array([0.0] + t.tolist(), dtype=float)
    diff_full = np.array([0.0] + lift.tolist(), dtype=float)
    net_area = float(np.trapz(diff_full, t_full))

    m_on, b_on = np.polyfit(t, on, 1)
    m_off, b_off = np.polyfit(t, off, 1)
    m_lift, _ = np.polyfit(t, lift, 1)

    print(f"Fil: {json_path.name} ({len(cps)} CPs, {t[0]:.0f}..{t[-1]:.0f} min)")
    print(f"  COMP ON  (grön): mean={on.mean():+.3f}b | LS={m_on*60:+.3f} b/tim | {m_on*t[0]+b_on:+.3f} -> {m_on*t[-1]+b_on:+.3f}b")
    print(f"  COMP OFF (röd) : mean={off.mean():+.3f}b | LS={m_off*60:+.3f} b/tim | {m_off*t[0]+b_off:+.3f} -> {m_off*t[-1]+b_off:+.3f}b")
    print(f"  LIFT (ON - OFF): mean={lift.mean():+.3f}b ({lift.mean()*6.0206:+.2f} dB) | LS={m_lift*60:+.3f} b/tim | NetArea={net_area:+.2f} bit·min | Wins={int(np.sum(lift>0))}/{len(cps)}")

    fig, ax = plt.subplots(figsize=(10.5, 5.5), facecolor="#0d1117")
    ax.set_facecolor("#161b22")
    ax.grid(True, alpha=0.25, color="#8b949e")
    ax.tick_params(colors="#c9d1d9")
    for sp in ax.spines.values():
        sp.set_color("#30363d")

    ax.plot(t, on, "o-", color="#10b981", lw=2, ms=5, label=f"COMP ON (mean {on.mean():+.3f}b)")
    ax.plot(t, m_on * t + b_on, "--", color="#6ee7b7", lw=2.4, label=f"ON LS: {m_on*60:+.3f} b/tim")
    ax.plot(t, off, "o-", color="#ef4444", lw=2, ms=5, label=f"COMP OFF (mean {off.mean():+.3f}b)")
    ax.plot(t, m_off * t + b_off, "--", color="#fca5a5", lw=2.4, label=f"OFF LS: {m_off*60:+.3f} b/tim")
    ax.axhline(0.0, color="#64748b", ls=":", lw=1.0)
    ax.set_title(
        f"{json_path.stem} | LS-trend ({t[0]:.0f}..{t[-1]:.0f}m) | NetArea={net_area:+.2f} bit·min | LIFT-lutning={m_lift*60:+.3f} b/tim",
        color="#f0f6fc", fontsize=10.5,
    )
    ax.set_xlabel("Tid (min)", color="#c9d1d9")
    ax.set_ylabel("ÄKTA ENOB (bits)", color="#c9d1d9")
    ax.legend(facecolor="#0d1117", edgecolor="#30363d", labelcolor="#c9d1d9", ncol=2)
    plt.tight_layout()
    out_png = "/tmp/latest_ls_trend.png"
    plt.savefig(out_png, dpi=150)
    print(f"Plott sparad: {out_png}")
    if not no_show:
        plt.show()


if __name__ == "__main__":
    main()
