#!/usr/bin/env python3
"""Watch the active run JSON: print initial M(3) & M(8), then print whenever M(3) changes."""
import glob
import json
import os
import sys
import time
from pathlib import Path
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
LOG_DIR = REPO_ROOT / "FPGA_code" / "logs" / "allday_1stage_k1"


def print_matrices(cp, w3, w8):
    print(
        f"\n=== CP {cp['cp']} (t={cp['cum_min']:.1f}m, steps={cp['total_steps']}) | "
        f"ON={cp['frz']['true_enob']:+.3f}b OFF={cp['off']['true_enob']:+.3f}b ==="
    )
    print("M(3) [8x6]:")
    for r in range(8):
        print(f"  R{r}: [{', '.join(f'{int(v):+4d}' for v in w3[r])}]")
    print("M(8) [7x6]:")
    for r in range(7):
        print(f"  R{r}: [{', '.join(f'{int(v):+4d}' for v in w8[r])}]")


def main():
    args = [a for a in sys.argv[1:] if a != "--once"]
    once = "--once" in sys.argv[1:]

    if args:
        json_path = Path(args[0])
    else:
        files = sorted(glob.glob(str(LOG_DIR / "*.json")), key=os.path.getmtime)
        if not files:
            print(f"Inga JSON-loggar hittades i {LOG_DIR}")
            sys.exit(1)
        json_path = Path(files[-1])

    print(f"[*] Bevakar: {json_path.name} (Ctrl+C för att avsluta)")
    last_cp = 0
    w3_init = None
    w3_prev = None
    warned_30m = False

    while True:
        try:
            d = json.load(open(json_path))
            cps = d.get("checkpoints", [])
            if cps:
                cp = cps[-1]
                if cp["cp"] != last_cp:
                    last_cp = cp["cp"]
                    w3 = np.array(cp["w_m3"], dtype=int)
                    w8 = np.array(cp["w_m8"], dtype=int)
                    if w3_init is None:
                        w3_init = w3.copy()
                        w3_prev = w3.copy()
                        print_matrices(cp, w3, w8)
                    elif not np.array_equal(w3, w3_prev):
                        diffs = []
                        for r in range(8):
                            for c in range(6):
                                if w3[r, c] != w3_prev[r, c]:
                                    diffs.append(f"M3[{r},{c}]: {w3_prev[r,c]:+d}->{w3[r,c]:+d}")
                        print(f"\n[!] M(3) ÄNDRADES vid CP {cp['cp']} ({cp['cum_min']:.1f}m): {', '.join(diffs)}")
                        print_matrices(cp, w3, w8)
                        w3_prev = w3.copy()
                    else:
                        print(f"[t={cp['cum_min']:5.1f}m | CP {cp['cp']:2d}] M(3) oförändrad (0/{48}) | M8 max={cp['m8_max']} | ON={cp['frz']['true_enob']:+.3f}b", flush=True)
                        if (not warned_30m) and cp["cum_min"] >= 30.0 and np.array_equal(w3, w3_init):
                            warned_30m = True
                            print("[!] VARNING: 30 minuter har gått och M(3) har inte flyttat sig alls — dags att avbryta!")
        except Exception:
            pass
        if once:
            break
        time.sleep(5)


if __name__ == "__main__":
    main()
