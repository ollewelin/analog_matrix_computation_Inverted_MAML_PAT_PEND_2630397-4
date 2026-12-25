#!/home/olle/anaconda3/bin/python
"""
watch_m3_m8_live.py
Live terminal watcher that prints M(3) [6x6] and M(8) [7x6] side-by-side
plus changed cells and clamp counts every time a new checkpoint is written.
Usage:
    /home/olle/anaconda3/bin/python -u FPGA_code/scripts/watch_m3_m8_live.py
"""

import glob
import json
import os
import sys
import time
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent.parent / "logs" / "allday_1stage_k1"


def find_latest():
    files = sorted(glob.glob(str(LOG_DIR / "*.json")), key=os.path.getmtime)
    return Path(files[-1]) if files else None


def fmt_side_by_side(m3, m8):
    lines = [f"{'M(3) [6x6]:':<38s}  M(8) [7x6]:"]
    for r in range(6):
        s3 = f"  R{r}: [" + ", ".join(f"{int(v):+3d}" for v in m3[r]) + "]"
        s8 = f"  R{r}: [" + ", ".join(f"{int(v):+3d}" for v in m8[r]) + "]"
        lines.append(f"{s3:<38s}{s8}")
    lines.append(f"{'':<38s}  R6: [" + ", ".join(f"{int(v):+3d}" for v in m8[6]) + "]")
    return "\n".join(lines)


def main():
    p = Path(sys.argv[1]) if len(sys.argv) > 1 else find_latest()
    if not p or not p.exists():
        print("[!] Hittade ingen JSON-logg att bevaka.")
        sys.exit(1)
    print(f"[*] Bevakar: {p.name} (Ctrl+C för att avsluta)")

    last_cp = -1
    prev_m3 = None
    prev_m8 = None
    while True:
        try:
            d = json.loads(p.read_text())
        except Exception:
            time.sleep(2.0)
            continue
        cps = d.get("checkpoints", [])
        w_clamp = int(d.get("w_clamp", d.get("config", {}).get("w_clamp", 45)))
        if cps and cps[-1]["cp"] != last_cp:
            c = cps[-1]
            last_cp = c["cp"]
            m3 = c["w_m3"][:6]
            m8 = c["w_m8"]
            c3 = sum(1 for row in m3 for v in row if abs(v) >= w_clamp)
            c8 = sum(1 for row in m8 for v in row if abs(v) >= w_clamp)
            t_min = c.get("t_min", c.get("cum_min", 0))
            enob = c.get("mean_enob", c.get("frz", {}).get("true_enob", 0.0))
            rmse = c.get("mean_rmse", c.get("frz", {}).get("rmse", 0.0))
            state = "ON" if c.get("train_on", True) else "OFF"

            diffs = []
            if prev_m3 is not None:
                for r in range(6):
                    for col in range(6):
                        if m3[r][col] != prev_m3[r][col]:
                            diffs.append(f"M3[{r},{col}]:{prev_m3[r][col]:+d}->{m3[r][col]:+d}")
                for r in range(7):
                    for col in range(6):
                        if m8[r][col] != prev_m8[r][col]:
                            diffs.append(f"M8[{r},{col}]:{prev_m8[r][col]:+d}->{m8[r][col]:+d}")

            print(f"\n=== CP {last_cp} (t={t_min:.1f}m | {state}) | ENOB={enob:+.3f}b | RMSE={rmse:.1f} LSB | Clamped(±{w_clamp}): M3={c3}/36 M8={c8}/42 ===")
            if diffs:
                shown = ", ".join(diffs[:18]) + (f" ... (+{len(diffs)-18} till)" if len(diffs) > 18 else "")
                print(f"[Δ {len(diffs)} ändrade]: {shown}")
            elif prev_m3 is not None:
                print("[Δ 0 ändrade]")
            print(fmt_side_by_side(m3, m8))
            prev_m3 = [row[:] for row in m3]
            prev_m8 = [row[:] for row in m8]
        time.sleep(2.0)


if __name__ == "__main__":
    main()
