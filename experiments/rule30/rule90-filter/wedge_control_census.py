#!/usr/bin/env python3
"""Binary-wedge horizon M_c(n) for Rule 30 and for the three control rules.

The wedge construction of RESULTS-BINARY-WEDGE-HORIZON.md and psi_kernel.py is
rebuilt here with the local rule as a parameter.  A radius-one rule of the form
p XOR g(q,r) acts on the pair-coded state (c,d)=(x_{i-1},x_{i-2}) driven by the
symbol (a,b)=(x_i,x_{i+1}) as

    (c,d) -> (c XOR g(a,b), d XOR g(c,a))

which is a permutation of the state for every symbol (left-permutivity of the
rule).  INVERSE, BOUNDARY=INVERSE[3] and CONE[l][r]=INVERSE[swap(l)][r] are then
defined exactly as in psi_kernel.py, and the column/anti-diagonal recurrence is
copied unchanged.  With g=OR the tables coincide with psi_kernel.py (asserted).

For every binary source W in {1,2}^n the continuation is forced symbol by symbol:
the unique binary symbol whose newest depth-n cell has high bit one (uniqueness is
asserted per rule), and b_c(W) is the number of leading forced cells equal to c.
M_c(n)=max_W b_c(W).  The run is bit-sliced over all 2^n sources at once.

    uv run --no-project python wedge_control_census.py --max-n 16 --rules 30,210,90,150
"""
from __future__ import annotations

import argparse
import sys
import time

RULES = {
    30: lambda q, r: q | r,
    210: lambda q, r: (1 - q) & r,
    90: lambda q, r: r,
    150: lambda q, r: q ^ r,
}


def tables(g):
    def carry(symbol, state):
        a, b = symbol >> 1, symbol & 1
        c, d = state >> 1, state & 1
        return 2 * (c ^ g(a, b)) + (d ^ g(c, a))

    forward = tuple(tuple(carry(s, st) for st in range(4)) for s in range(4))
    inverse = []
    for row in forward:
        assert sorted(row) == [0, 1, 2, 3], "not left-permutive"
        inv = [0] * 4
        for st, nxt in enumerate(row):
            inv[nxt] = st
        inverse.append(tuple(inv))
    inverse = tuple(inverse)
    boundary = inverse[3]
    swap = lambda s: 2 * (s & 1) + (s >> 1)
    cone = tuple(tuple(inverse[swap(l)][r] for r in range(4)) for l in range(4))
    return forward, inverse, boundary, cone


def rule30_tables_match():
    sys.path.insert(0, "experiments/rule30/p1-period2-invariant")
    import psi_kernel  # noqa

    _, inv, bnd, cone = tables(RULES[30])
    assert inv == psi_kernel.INVERSE and bnd == psi_kernel.BOUNDARY and cone == psi_kernel.CONE
    return True


class Sliced:
    """Bit-sliced four-state cell over N sources: (H plane, L plane)."""

    def __init__(self, cone, boundary, full):
        self.full = full
        self.boundary = boundary
        # precompute per (l,r) output bits
        self.cone = cone

    def apply_cone(self, l, r):
        lH, lL = l
        rH, rL = r
        full = self.full
        nlH, nlL, nrH, nrL = full ^ lH, full ^ lL, full ^ rH, full ^ rL
        selL = ((nlH & nlL), (nlH & lL), (lH & nlL), (lH & lL))
        selR = ((nrH & nrL), (nrH & rL), (rH & nrL), (rH & rL))
        oH = oL = 0
        for a in range(4):
            for b in range(4):
                out = self.cone[a][b]
                if out == 0:
                    continue
                m = selL[a] & selR[b]
                if out & 2:
                    oH |= m
                if out & 1:
                    oL |= m
        return oH, oL

    def apply_boundary(self, s):
        sH, sL = s
        full = self.full
        nsH, nsL = full ^ sH, full ^ sL
        sel = ((nsH & nsL), (nsH & sL), (sH & nsL), (sH & sL))
        oH = oL = 0
        for st in range(4):
            out = self.boundary[st]
            if out & 2:
                oH |= sel[st]
            if out & 1:
                oL |= sel[st]
        return oH, oL


class Endpoint:
    def __init__(self, ops: Sliced):
        self.ops = ops
        self.column: list = []
        self.diagonal: list = []
        self.length = 0

    def peek(self, symbol):
        ops = self.ops
        length = self.length
        column = self.column
        new_column = [None] * (length + 1)
        new_column[length] = ops.apply_boundary(symbol)
        for i in range(length - 1, -1, -1):
            new_column[i] = ops.apply_cone(column[i + 1], new_column[i + 1])
        new_diag = [None] * (length + 1)
        new_diag[0] = new_column[0]
        for i in range(length):
            new_diag[i + 1] = ops.apply_cone(self.diagonal[i], new_diag[i])
        return new_column, new_diag

    def commit(self, symbol, new_column, new_diag):
        self.column = new_column + [symbol]
        self.diagonal = new_diag
        self.length += 1


def census(rule: int, n: int, max_appends: int, sample: int = 0, seed: int = 0):
    """Exhaustive over {1,2}^n, or over ``sample`` pseudo-random sources when sample>0."""
    g = RULES[rule]
    _, _, boundary, cone = tables(g)
    if sample:
        import random
        rng = random.Random(seed)
        sources = [rng.getrandbits(n) for _ in range(sample)]
    else:
        sources = range(1 << n)
    N = len(sources)
    full = (1 << N) - 1
    ops = Sliced(cone, boundary, full)
    ep = Endpoint(ops)
    # source bit j of source s is symbol 2 where set, else 1
    for j in range(n):
        plane = 0
        for idx, s in enumerate(sources):
            if (s >> j) & 1:
                plane |= 1 << idx
        sym = (plane, full ^ plane)  # H=bit, L=1-bit
        col, diag = ep.peek(sym)
        ep.commit(sym, col, diag)
    zero = (0, 0)
    one = (0, full)
    two = (full, 0)
    alive = {2: full, 3: full}
    horizon = {2: 0, 3: 0}
    count_at = {2: N, 3: N}
    sat = {2: None, 3: None}
    for j in range(max_appends):
        col1, diag1 = ep.peek(one)
        col2, diag2 = ep.peek(two)
        h1 = diag1[n][0]
        h2 = diag2[n][0]
        assert (h1 ^ h2) == full, "high-bit forcing not unique/affine"
        sel2 = h2
        sel1 = full ^ h2
        symbol = (sel2, sel1)  # chosen 2 where h2, else 1 -> H=sel2, L=sel1
        col = [((a[0] & sel1) | (b[0] & sel2), (a[1] & sel1) | (b[1] & sel2)) for a, b in zip(col1, col2)]
        diag = [((a[0] & sel1) | (b[0] & sel2), (a[1] & sel1) | (b[1] & sel2)) for a, b in zip(diag1, diag2)]
        low = diag[n][1]
        ep.commit(symbol, col, diag)
        for c, match in ((2, full ^ low), (3, low)):
            if alive[c]:
                alive[c] &= match
                if alive[c]:
                    horizon[c] = j + 1
                    count_at[c] = bin(alive[c]).count("1")
    infinite = {c: bin(alive[c]).count("1") for c in (2, 3)}
    return horizon, count_at, infinite


PUBLISHED_30 = {1: (1, 2), 2: (2, 1), 3: (1, 4), 4: (2, 3), 5: (2, 8), 6: (9, 6), 7: (7, 6), 8: (6, 7),
                9: (5, 8), 10: (9, 9), 11: (9, 8), 12: (9, 11), 13: (10, 10), 14: (11, 11), 15: (11, 16),
                16: (14, 14), 17: (13, 13), 18: (17, 18)}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--max-n", type=int, default=14)
    ap.add_argument("--min-n", type=int, default=1)
    ap.add_argument("--rules", default="30,210,90,150")
    ap.add_argument("--appends-factor", type=int, default=3)
    ap.add_argument("--sample", type=int, default=0, help="random sources per n instead of all 2^n")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    assert rule30_tables_match()
    print("rule30 tables match psi_kernel.py")
    rules = [int(x) for x in args.rules.split(",")]
    for rule in rules:
        print(f"== rule {rule}: {RULES[rule].__doc__ or ''}")
        print("  n  M_2  #max2  M_3  #max3  alive-after-cap(2,3)  cap")
        for n in range(args.min_n, args.max_n + 1):
            cap = args.appends_factor * n + 4
            t0 = time.time()
            h, cnt, inf = census(rule, n, cap, args.sample, args.seed)
            flag = f"  sample={args.sample}" if args.sample else ""
            if rule == 30 and n in PUBLISHED_30 and not args.sample:
                flag = "  census-match" if (h[2], h[3]) == PUBLISHED_30[n] else f"  MISMATCH published {PUBLISHED_30[n]}"
            print(f"  {n:2d}  {h[2]:3d}  {cnt[2]:5d}  {h[3]:3d}  {cnt[3]:5d}  ({inf[2]},{inf[3]})  {cap}  {time.time()-t0:.1f}s{flag}", flush=True)


if __name__ == "__main__":
    main()
