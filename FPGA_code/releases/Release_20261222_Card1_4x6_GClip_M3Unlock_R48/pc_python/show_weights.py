#!/usr/bin/env python3
"""Print the latest M(3) [8x6] and M(8) [7x6] weight matrices from the active 1-stage run."""
import glob
import json
import os
import sys
from pathlib import Path
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
LOG_DIR = REPO_ROOT / "FPGA_code" / "logs" / "allday_1stage_k1"


def main():
    if len(sys.argv) > 1:
        json_path = Path(sys.argv[1])
    else:
        files = sorted(glob.glob(str(LOG_DIR / "*.json")), key=os.path.getmtime)
        if not files:
            print(f"No JSON logs found in {LOG_DIR}")
            sys.exit(1)
        json_path = Path(files[-1])

    d = json.load(open(json_path))
    cps = d.get("checkpoints", [])
    if not cps:
        print(f"{json_path.name}: waiting for first checkpoint...")
        return

    cp1 = cps[0]
    cp = cps[-1]
    w3_1 = np.array(cp1["w_m3"], dtype=int)
    w3_n = np.array(cp["w_m3"], dtype=int)
    w8_1 = np.array(cp1["w_m8"], dtype=int)
    w8_n = np.array(cp["w_m8"], dtype=int)

    print(f"Fil: {json_path.name}")
    print(
        f"CP {cp['cp']} (t={cp['cum_min']:.1f}m, steps={cp['total_steps']}): "
        f"ON={cp['frz']['true_enob']:+.3f}b (corr={cp['frz']['mean_corr']:.3f}) | "
        f"OFF={cp['off']['true_enob']:+.3f}b (corr={cp['off']['mean_corr']:.3f}) | "
        f"LIFT={cp['lift_snr_db']:+.2f}dB"
    )
    print(
        f"Rörelse sedan CP 1: "
        f"M(3) max|Δw|={int(np.max(np.abs(w3_n - w3_1)))} LSB ({int(np.sum(w3_n != w3_1))}/48) | "
        f"M(8) max|Δw|={int(np.max(np.abs(w8_n - w8_1)))} LSB ({int(np.sum(w8_n != w8_1))}/42)"
    )

    print(f"\nM(3) [8x6] (max={cp['m3_max']}, clamped={cp.get('m3_clamped', 0)}):")
    for r, row in enumerate(cp["w_m3"]):
        print(f"  R{r}: [{', '.join(f'{v:+4d}' for v in row)}]")

    print(f"\nM(8) [7x6] (max={cp['m8_max']}, clamped={cp.get('m8_clamped', 0)}):")
    for r, row in enumerate(cp["w_m8"]):
        print(f"  R{r}: [{', '.join(f'{v:+4d}' for v in row)}]")


if __name__ == "__main__":
    main()
