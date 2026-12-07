"""Referee check of RESULTS-ONES-NONREGULARITY.md section 2.1 and its corollary.

Independent of ones_closed_form.py: the closed form is evaluated straight from
the Endpoint arrays with the boundary cells d = -m and d = m-1 asserted by
name, for m <= 400 (document checked 200), and the corollary 1^m not in L_1(c)
is checked with in_L1 imported from crosscheck/source-residuals/oracle_1m.py
for m <= 3000 (document checked 200).  Exit 0 iff every check passes.
"""
from __future__ import annotations

import sys

P1 = "experiments/rule30/p1-period2-invariant"
sys.path.insert(0, P1)
sys.path.insert(0, P1 + "/crosscheck/source-residuals")
from psi_kernel import BOUNDARY, CONE, Endpoint  # noqa: E402

_argv = sys.argv
sys.argv = ["oracle_1m", "1", "1"]  # keep the module's top-level census trivial
import oracle_1m  # noqa: E402

sys.argv = _argv
in_L1 = oracle_1m.in_L1

MMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 400
MORACLE = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
fails = 0


def rep(ok, msg):
    global fails
    print(("PASS " if ok else "FAIL ") + msg, flush=True)
    fails += 0 if ok else 1


# The CONE table the document prints, re-derived from psi_kernel.
rep(CONE == ((0, 1, 3, 2), (3, 2, 1, 0), (3, 2, 0, 1), (3, 2, 1, 0)), f"CONE == document table: {CONE}")
rep(tuple(BOUNDARY) == (3, 2, 1, 0), f"BOUNDARY == XOR 3: {BOUNDARY}")

# 1. closed form, cell by cell, with the two ends named.
for sym in (1, 2):
    e = Endpoint()
    bad = None
    for m in range(1, MMAX + 1):
        e.append(sym)
        # T[m-1][d] = column[-d] for d <= 0, diagonal[d] for d >= 0
        def T(d):
            return e.column[-d] if d <= 0 else e.diagonal[d]

        if T(-m) != sym:
            bad = ("d=-m", m, T(-m))
            break
        if T(m - 1) != (sym ^ 3):
            bad = ("d=m-1", m, T(m - 1))
            break
        if e.column[0] != e.diagonal[0]:
            bad = ("d=0 mismatch column[0] vs diagonal[0]", m)
            break
        for d in range(-m, m):
            want = sym if (m + d) % 2 == 0 else sym ^ 3
            if T(d) != want:
                bad = ("cell", m, d, T(d), want)
                break
        if bad:
            break
    rep(bad is None, f"closed form sym={sym}: T[m-1][d] = sym iff m+d even on -m<=d<=m-1, m<={MMAX}, ends d=-m (sym) and d=m-1 (sym^3) asserted; first failure {bad}")

# 2. corollary: cut(sym^m s) for all four s, from peek directly, m <= MMAX
for sym in (1, 2):
    e = Endpoint()
    bad = None
    for m in range(1, MMAX + 1):
        e.append(sym)
        cuts = {s: e.peek(s)[1][m] for s in range(4)}
        if sym == 1:
            want_ok = cuts[1] == 2 and cuts[0] == 3 and cuts[2] in (0, 1) and cuts[3] in (0, 1)
        else:
            # P_2 = (0)(1)(2 3): cut(2^m s) = P_2^m(s XOR 3)
            want_ok = cuts[1] == (2 if m % 2 == 0 else 3) and cuts[2] == 1 and cuts[3] == 0 and cuts[0] == (3 if m % 2 == 0 else 2)
        if not want_ok:
            bad = (m, cuts)
            break
    rep(bad is None, f"corollary cuts sym={sym}, m<={MMAX}: cut(1^m 1)=2, cut(1^m 0)=3, cut(1^m 2),cut(1^m 3) in {{0,1}} / cut(2^m 1)=2 iff m even; first failure {bad}")

# 3. membership of 1^m and 2^m under the oracle's in_L1, m <= MORACLE
for sym in (1, 2):
    e = Endpoint()
    bad = None
    for m in range(1, MORACLE + 1):
        e.append(sym)
        got = (in_L1(e, sym, 2), in_L1(e, sym, 3))
        want = (0, 0) if sym == 1 else (1 - m % 2, m % 2)
        if got != want:
            bad = (m, got, want)
            break
    rep(bad is None, f"oracle_1m.in_L1: [{sym}^m in L_1(2)], [{sym}^m in L_1(3)] == {'(0,0)' if sym == 1 else '([m even],[m odd])'} for 1<=m<={MORACLE}; first failure {bad}")

# 4. m = 0 for the record (the document claims m >= 1 only)
e = Endpoint()
print(f"      note: empty prefix: in_L1(empty, last=None, 2)={in_L1(e, None, 2)}, in_L1(empty, None, 3)={in_L1(e, None, 3)} (not a claim of the document)")

print(f"check_closed_form: {fails} failures")
sys.exit(1 if fails else 0)
