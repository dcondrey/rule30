"""E4: rows with independent fair random cells at every position (infinite tails).

Usage: uv run --offline --no-project --with numpy python -B e4_infinite_tails.py [ROWS=1000] [T=2000] [SEED=20261007]
A row is simulated on 4T+64 cells; truncation errors move left one cell per update, so cells 1..64
(H needs 1..5, certificates at most 13+7m) are exact through block T. Records, per row, the H-visits
in blocks [T/2, T) and the first certified block. Writes e4_infinite_tails.json.
"""
import json
import random
import sys

from wlib import G, in_H, certified, cm_member

ROWS = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
T = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 20261007
rng = random.Random(SEED)
N = 4 * T + 64
late, cert_at, total = [], [], []
for r in range(ROWS):
    y = rng.getrandbits(N)
    mask = (1 << N) - 1
    v_late = v_all = 0
    c = None
    for k in range(T):
        if c is None and certified(y) and (cm_member(y) or 0) <= 6:
            c = k
        if in_H(y):
            v_all += 1
            v_late += k >= T // 2
        y = G(y) & mask
    late.append(v_late); cert_at.append(c); total.append(v_all)
out = {"rows": ROWS, "T": T, "seed": SEED,
       "rows_with_late_visit": sum(v > 0 for v in late),
       "rows_certified_by_T": sum(c is not None for c in cert_at),
       "late_visits_mean": sum(late) / ROWS, "late_visits_max": max(late),
       "visits_mean": sum(total) / ROWS,
       "certified_blocks_max": max((c for c in cert_at if c is not None), default=None),
       "certified_blocks_mean": sum(c for c in cert_at if c is not None) / max(1, sum(c is not None for c in cert_at)),
       "H4": "killed" if sum(v > 0 for v in late) > ROWS // 100 else "survives"}
json.dump(out, open("e4_infinite_tails.json", "w"), indent=1)
print(out)
