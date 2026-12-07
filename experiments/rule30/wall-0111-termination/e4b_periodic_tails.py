"""E4b: spatially periodic infinite rows w^infinity for every word w of length 1..PMAX.

Usage: uv run --offline --no-project --with numpy python -B e4b_periodic_tails.py [PMAX=10] [T=2000]
Same truncation as e4_infinite_tails.py. Records rows with an H-visit in blocks [T/2, T) and rows never
certified by T. Writes e4b_periodic_tails.json.
"""
import json
import sys

from wlib import G, in_H, certified

PMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 10
T = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
N = 4 * T + 64
mask = (1 << N) - 1
late, uncert, n = [], [], 0
for p in range(1, PMAX + 1):
    for w in range(1 << p):
        n += 1
        y = 0
        for i in range(0, N, p):
            y |= w << i
        y &= mask
        v, c, lastv = 0, None, None
        for k in range(T):
            if c is None and certified(y):
                c = k
            if in_H(y):
                lastv = k
                v += k >= T // 2
            y = G(y) & mask
        if v:
            late.append({"p": p, "w": w, "late_visits": v, "last_visit": lastv})
        if c is None:
            uncert.append({"p": p, "w": w})
out = {"PMAX": PMAX, "T": T, "rows": n, "rows_with_late_visit": len(late), "uncertified": len(uncert),
       "late_examples": late[:20], "uncertified_examples": uncert[:20]}
json.dump(out, open("e4b_periodic_tails.json", "w"), indent=1)
print({k: out[k] for k in ("rows", "rows_with_late_visit", "uncertified")}, late[:5])
