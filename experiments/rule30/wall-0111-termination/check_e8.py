"""Independent check of E8 for m = 1..4 by exhaustive simulation (no SAT solver).

Usage: uv run --offline --no-project --with numpy python -B check_e8.py [WMAX=21]
For every seed y < 2^WMAX: the H-visits in blocks 0..28m for m = 1..4, compared with the motif
pattern 1 + {0, 10, 13, 16, 26} + 28 i. Reports the least width carrying each m. Writes check_e8.json.
"""
import json
import sys
from multiprocessing import Pool

from wlib import G, in_H

WMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 21
MS = (1, 2, 3, 4)
PAT = {m: sorted(1 + o + 28 * i for i in range(m) for o in (0, 10, 13, 16, 26)) for m in MS + (5,)}
CH = 1 << 15


def work(lo):
    best = {m: None for m in MS}
    for y in range(lo, lo + CH):
        z, vis = y, []
        for k in range(28 * max(MS) + 1):
            if in_H(z):
                vis.append(k)
                if vis != PAT[5][:len(vis)]:
                    break
            z = G(z)
        w = y.bit_length()
        for m in MS:
            T = 28 * m
            if [k for k in vis if k <= T] == PAT[m] and len(vis) >= len(PAT[m]):
                if best[m] is None or w < best[m][0]:
                    best[m] = (w, y)
    return best


if __name__ == "__main__":
    res = {m: None for m in MS}
    with Pool(4) as p:
        for b in p.imap_unordered(work, range(0, 1 << WMAX, CH)):
            for m in MS:
                if b[m] and (res[m] is None or b[m] < res[m]):
                    res[m] = b[m]
    out = {"WMAX": WMAX, "least_width": {m: (res[m][0] if res[m] else None) for m in res},
           "witness": {m: (res[m][1] if res[m] else None) for m in res}}
    json.dump(out, open("check_e8.json", "w"), indent=1)
    print(out)
