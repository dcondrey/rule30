"""S_m(p; q) at q=7 for p=9..13 (the doc's p=12,13 extension) from the saved rho arrays."""
from __future__ import annotations

import sys

import numpy as np

SCR = "experiments/rule30/p1-period2-invariant/crosscheck/source-residuals"
sys.path.insert(0, SCR)
import kernel_np as K  # noqa: E402

NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 20
Z = np.load(f"{SCR}/rho_levels_{NMAX}.npz")
rho = {c: {n: Z[f"r{c}_{n}"] for n in range(1, NMAX + 1)} for c in (2, 3)}


def S(p, q, m, c):
    blocks = [(rho[c][p + l] >= m).reshape(1 << p, 1 << l).astype(np.uint8) for l in range(1, q + 1)]
    return K.count_distinct_rows_bits(np.hstack(blocks))


for q in (7, 8):
    print(f"q={q}")
    for p in range(9, 14):
        if p + q > NMAX:
            continue
        row = {f"m{m}c{c}": S(p, q, m, c) for m in (1, 2, 3) for c in (2, 3)}
        print(f"  p={p}: {row}")
print("E13(12)/E13(11), E13(13)/E13(12):", 1257 / 701, 2255 / 1257)
print("2255/2376, 1257/1329:", 2255 / 2376, 1257 / 1329)
