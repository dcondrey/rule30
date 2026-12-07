"""Pooled (cross-length) Nerode signature counts, the p=6 column-only pair, S/E ratios."""
from __future__ import annotations

import sys

import numpy as np

SCR = "experiments/rule30/p1-period2-invariant/crosscheck/source-residuals"
sys.path.insert(0, SCR)
import kernel_np as K  # noqa: E402

NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 20
Z = np.load(f"{SCR}/rho_levels_{NMAX}.npz")
rho = {c: {n: Z[f"r{c}_{n}"] for n in range(1, NMAX + 1)} for c in (2, 3)}


def sig_rows(p, q, member_fn):
    blocks = [member_fn(p + l).reshape(1 << p, 1 << l).astype(np.uint8) for l in range(1, q + 1)]
    return np.packbits(np.hstack(blocks), axis=1)


print("pooled distinct signatures over prefixes of length 1..P vs sum of per-length counts, q=9")
for m in (1, 2, 3):
    for c in (2, 3):
        fn = lambda n, m=m, c=c: rho[c][n] >= m
        for P in (8, 11):
            allrows = []
            per = []
            for p in range(1, P + 1):
                R = sig_rows(p, 9, fn)
                per.append(len(np.unique(R, axis=0)))
                allrows.append(R)
            pooled = len(np.unique(np.vstack(allrows), axis=0))
            print(f"m={m} c={c} P={P}: pooled={pooled} sum={sum(per)} per-length={per}")

print("\np=6 raw pairs merged by column-only identification, and p=5 pair needing both:")
col, diag = K.all_words_state(6)
from collections import defaultdict  # noqa: E402

for p, mode in ((6, "col"), (5, "both"), (5, "diag"), (6, "diag")):
    col, diag = K.all_words_state(p)
    rc, rd = K.reduce_key(col, diag, mode)
    groups = defaultdict(dict)
    for w in range(1 << p):
        groups[(rc[:, w].tobytes(), rd[:, w].tobytes())].setdefault((col[:, w].tobytes(), diag[:, w].tobytes()), w)
    for g in groups.values():
        if len(g) > 1:
            ws = list(g.values())
            words = ["".join(str(1 + ((w >> (p - 1 - k)) & 1)) for k in range(p)) for w in ws]
            print(f"  p={p} mode={mode}: words {words}")
            for w in ws:
                print(f"     col={list(map(int, col[:, w]))} diag={list(map(int, diag[:, w]))}")

print("\nS_1/E and E13/E per p:")
E = {}
E13 = {}
for p in range(4, 12):
    col, diag = K.all_words_state(p)
    E[p] = K.count_distinct_states(col, diag)
    E13[p] = K.count_distinct_states(*K.reduce_key(col, diag, "both"))
    print(f"p={p}: E13/E={E13[p] / E[p]:.3f}")
