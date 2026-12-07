"""Minimum coherent mass M(n) on the linear controls, and the mass-two full-row coherence of Rule 90/210.

Coherence at time n (archive convention, quarter-wave-min-mass/RESULTS.md): a seed supported in [1-n, 0]
whose time-n row is 1 at every site i = 1 mod 4 and 0 at every site i = 3 mod 4 for 1 <= i <= n.
For a linear rule the constraints are affine over F_2, so M(n) is the minimum weight of an affine
subspace, enumerated directly.  For Rule 90 the seed {0,-2} is proved coherent on the entire row at
every t = 2^r - 3 (see ROUTE-p2-spatial.md); the script checks that statement and the same claim for
Rule 210, whose orbit from a one-parity-class seed is the Rule 90 orbit.
"""
import sys
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spatial_identity import step  # noqa: E402


def linear_rows(rule, n):
    """time-n rows of the unit seeds at physical positions -k, k=0..n-1 (row = bits at i=1..n)."""
    cols = []
    L = 2 * n + 8
    for k in range(n):
        x = np.zeros(L, dtype=np.int64)
        origin = n + 3
        x[origin - k] = 1
        for _ in range(n):
            x = step(rule, x)
        cols.append(x[origin + 1:origin + n + 1].copy())
    return np.array(cols).T  # (n sites) x (n unknowns)


def min_mass_linear(rule, n, dmax=24):
    A = linear_rows(rule, n)
    sites = [i for i in range(1, n + 1) if i % 2 == 1]
    M = A[[i - 1 for i in sites]] % 2
    b = np.array([1 if i % 4 == 1 else 0 for i in sites])
    # Gaussian elimination over F_2 on [M | b]
    M = M.copy()
    b = b.copy()
    rows, cols = M.shape
    piv_cols = []
    r = 0
    for c in range(cols):
        p = next((i for i in range(r, rows) if M[i, c]), None)
        if p is None:
            continue
        M[[r, p]] = M[[p, r]]
        b[[r, p]] = b[[p, r]]
        for i in range(rows):
            if i != r and M[i, c]:
                M[i] ^= M[r]
                b[i] ^= b[r]
        piv_cols.append(c)
        r += 1
    if any(b[r:]):
        return None, None
    free = [c for c in range(cols) if c not in piv_cols]
    if len(free) > dmax:
        return "dim>%d" % dmax, len(free)
    best = None
    for vals in product((0, 1), repeat=len(free)):
        x = np.zeros(cols, dtype=np.int64)
        x[free] = vals
        for i, c in enumerate(piv_cols):
            x[c] = (b[i] + int(np.dot(M[i, free], x[free]))) % 2
        w = int(x.sum())
        if best is None or w < best:
            best = w
    return best, len(free)


def full_row_coherent(rule, r):
    t = (1 << r) - 3
    L = 2 * t + 12
    x = np.zeros(L, dtype=np.int64)
    origin = t + 5
    x[origin] = 1
    x[origin - 2] = 1
    for _ in range(t):
        x = step(rule, x)
    pos = x[origin + 1:origin + t + 1]
    i = np.arange(1, t + 1)
    ok = bool(np.all(pos[i % 4 == 1] == 1) and np.all(pos[i % 4 != 1] == 0))
    return t, ok


def main():
    for rule in (90, 150):
        vals = []
        for n in range(1, 42, 4):
            m, d = min_mass_linear(rule, n)
            vals.append(f"M({n})={m}(dim {d})")
        print(f"rule {rule}: " + " ".join(vals))
    for rule in (90, 210):
        print(f"rule {rule}: seed {{0,-2}} fully coherent on [1,t] at t=2^r-3: "
              + " ".join(f"r={r}:t={t}:{ok}" for r, (t, ok) in ((r, full_row_coherent(rule, r)) for r in range(2, 14))))


if __name__ == "__main__":
    sys.exit(main())
