#!/usr/bin/env python3
"""Referee check 4: loose ends.

(i) 896-periodicity for FIXED patterns S (the [U over C] claim is for every S,
    the document's census only tests the forced pattern): my lockstep, twelve
    patterns, k = 2..60 against k + 896.
(ii) minimal periods among divisors of 896 (not just "not 224"): cut vector,
    forced symbols, k_E(2), k_E(3), on k = 2..1000 from the kernel.
(iii) the T-row convention: cut cell of the m-th forced append is
    diagonal[2k] after 2k+m appends, i.e. T[2k+m-1][2k] under the document's
    own convention diagonal[j] = T[L-1][j]; the document writes T[2k+m][2k].
    Exhibited numerically by reading the same cell two ways.
Exit 0 iff (i) and (ii) pass; (iii) is informational.
"""
from __future__ import annotations

import os
import sys
from itertools import product

P1 = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, P1)
from psi_kernel import BOUNDARY, CONE, Endpoint  # noqa: E402

D = tuple(int(c) for c in "2120030303000312031112300323")
FAILS: list[str] = []


def ok(name: str, cond: bool, detail: str = "") -> None:
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail else ""), flush=True)
    if not cond:
        FAILS.append(name)


def walkers_seed(symbols):
    prev_col: list[int] = []
    vals = []
    for l, s in enumerate(symbols, start=1):
        new = [0] * l
        new[l - 1] = BOUNDARY[s]
        for o in range(l - 2, -1, -1):
            new[o] = CONE[prev_col[o + 1]][new[o + 1]]
        vals.append(new[0])
        prev_col = new + [s]
    return vals


def lockstep_run(k, symbols):
    m = len(symbols)
    x = walkers_seed(symbols)
    n = 2 * k
    for t in range(n):
        z = D[t % 28]
        for l in range(m - 1, 0, -1):
            x[l] = CONE[x[l - 1]][x[l]]
        x[0] = CONE[z][x[0]]
    for j in range(n):
        z = D[(n + j) % 28]
        for l in range(m - 1, 0, -1):
            x[l] = CONE[x[l - 1]][x[l]]
        x[0] = CONE[z][x[0]]
    return tuple(x)


# (i)
pats = [(1, 1, 1, 1, 1, 1), (2, 2, 2, 2, 2, 2), (1, 2, 1, 2, 1, 2), (2, 1, 2, 1, 2, 1),
        (1, 1, 2, 2, 1, 1), (2, 2, 1, 1, 2, 2), (1, 2, 2, 1, 2, 2), (2, 1, 1, 2, 1, 1),
        (1, 1, 1, 2, 2, 2), (2, 2, 2, 1, 1, 1), (1, 2, 2, 2, 2, 1), (2, 1, 1, 1, 1, 2)]
bad = [(S, k) for S in pats for k in range(2, 61) if lockstep_run(k, S) != lockstep_run(k + 896, S)]
ok("V_S(k+896)=V_S(k)_twelve_fixed_patterns_k=2..60", not bad, str(bad[:3]))
# and 448 is NOT a period for every fixed pattern (so the 448 is a fact about the forced pattern, not about F)
viol448 = [(S, k) for S in pats for k in range(2, 61) if lockstep_run(k, S) != lockstep_run(k + 448, S)]
print(f"fixed patterns with V_S(k+448) != V_S(k) somewhere in k=2..60: {sorted(set(S for S, _ in viol448))}")

# (ii)
def forced_kernel(e, depth=6):
    n = e.length
    ee = e.clone()
    syms, cuts = [], []
    for _ in range(depth):
        cands = [(s, dia[n]) for s in (1, 2) for _, dia in (ee.peek(s),) if dia[n] >> 1 == 1]
        assert len(cands) == 1
        s, c = cands[0]
        ee.append(s)
        syms.append(s)
        cuts.append(c)
    return tuple(syms), tuple(cuts)


def k_e(cuts, c):
    return next((j for j, cell in enumerate(cuts) if (cell & 1) != (c & 1)), len(cuts))


KMAX = 1000
e = Endpoint()
e.append(1)
e.append(2)
data = {}
for k in range(2, KMAX + 1):
    e.append(1)
    e.append(2)
    data[k] = forced_kernel(e)
divs = [p for p in range(1, 897) if 896 % p == 0]


def minimal(seq_by_k):
    for p in divs:
        if all(seq_by_k[k] == seq_by_k[k + p] for k in range(2, KMAX - p + 1)):
            return p
    return None


pV = minimal({k: data[k][1] for k in data})
pS = minimal({k: data[k][0] for k in data})
p2 = minimal({k: k_e(data[k][1], 2) for k in data})
p3 = minimal({k: k_e(data[k][1], 3) for k in data})
print(f"minimal periods among divisors of 896 on k=2..{KMAX}: cut vector {pV}, forced symbols {pS}, k_E(2) {p2}, k_E(3) {p3}")
ok("minimal_periods_448_224_28_224", (pV, pS, p2, p3) == (448, 224, 28, 224))

# (iii)
k = 5
e = Endpoint()
for _ in range(k):
    e.append(1)
    e.append(2)
syms, cuts = forced_kernel(e)
ee = e.clone()
rows = []
for m, s in enumerate(syms, start=1):
    ee.append(s)
    L = ee.length                      # = 2k + m appends so far
    rows.append((m, L - 1, ee.diagonal[2 * k]))
print(f"k={k}: cut cell of m-th forced append = diagonal[2k] after L=2k+m appends = T[L-1][2k]: {[(m, f'T[{r}][{2*k}]', v) for m, r, v in rows]}")
print(f"       document writes T[2k+m][2k] = T[{[2*k+m for m in range(1,7)]}][{2*k}]; under its own convention (line 45) the rows are {[2*k+m-1 for m in range(1,7)]}")
ok("cut_cells_read_back_agree_with_forced_kernel", tuple(v for _, _, v in rows) == cuts)

print()
if FAILS:
    print(f"REFEREE CHECK 4 FAILED: {FAILS}")
    sys.exit(1)
print("REFEREE CHECK 4: all pass")
sys.exit(0)
