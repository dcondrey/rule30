"""Exact narrow-grammar D_n(c) beyond the census range, plus a structured family.

Part 1: D_n(c) = max_W rho_c(W) over every narrow-grammar source W in {1,2}^n,
        n = 16..NMAX_NARROW, using the census kernel of seam_history_inheritance
        (same run(), same sources()), with the (L1) floor D_(n-1)-2 and strictness.
Part 2: max rho over the near-alternating family (12)^* with <= 2 defects, both
        grammars and tails, n up to NMAX_FAMILY, a constructive candidate for an
        unbounded run.

Usage: uv run --no-project --with numpy python seam_history_narrow_growth.py [NMAX_NARROW=24] [NMAX_FAMILY=60]
"""
import os
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seam_history_inheritance as shi
from psi_kernel import Endpoint

NMAX_NARROW = int(sys.argv[1]) if len(sys.argv) > 1 else 24
NMAX_FAMILY = int(sys.argv[2]) if len(sys.argv) > 2 else 60


def rho_of(W, c, grammar):
    st = Endpoint()
    for s in W:
        st.append(s)
    n = len(W)
    r, _ = shi.run(st, W, n, c, grammar, n + 4)
    return r


t0 = time.monotonic()
print("== exact narrow D_n(c), n=16..%d, with D_(n-1)-2 floor and strictness ==" % NMAX_NARROW)
for c in (2, 3):
    prevD = None
    for n in range(16, NMAX_NARROW + 1):
        best, bestW, count = 0, None, 0
        for W, st in shi.sources(n, "narrow"):
            count += 1
            r, _ = shi.run(st, W, n, c, "narrow", n + 4)
            if r > best:
                best, bestW = r, W
        flag = "" if prevD is None else ("strict" if best > prevD - 2 else "TIGHT")
        print(f"narrow c={c} n={n:2d} words={count:7d} D={best:2d} floor={'' if prevD is None else prevD-2:>2} {flag} W*={''.join(map(str,bestW))} t={time.monotonic()-t0:.1f}s")
        prevD = best

print("\n== near-alternating family: max rho over (12)^* with <=2 defects, narrow and wide, n up to %d ==" % NMAX_FAMILY)


def alt(n, start):
    return tuple(start if i % 2 == 0 else 3 - start for i in range(n))


def family(n):
    seen = set()
    for start in (1, 2):
        base = alt(n, start)
        yield base
        for i in range(n):
            w = list(base); w[i] = 3 - w[i]; w = tuple(w)
            if w not in seen:
                seen.add(w); yield w
        for i in range(n):
            for j in range(i + 1, n):
                w = list(base); w[i] = 3 - w[i]; w[j] = 3 - w[j]; w = tuple(w)
                if w not in seen:
                    seen.add(w); yield w


for n in list(range(8, 31, 2)) + list(range(34, NMAX_FAMILY + 1, 6)):
    out = []
    for grammar in ("narrow", "wide"):
        for c in (2, 3):
            best, bestW = 0, None
            for W in family(n):
                if grammar == "narrow" and not shi.in_grammar(W, "narrow"):
                    continue
                r = rho_of(W, c, grammar)
                if r > best:
                    best, bestW = r, W
            out.append(f"{grammar[0]}{c}:{best:2d}")
    print(f"n={n:2d} " + " ".join(out) + f"  t={time.monotonic()-t0:.1f}s")
