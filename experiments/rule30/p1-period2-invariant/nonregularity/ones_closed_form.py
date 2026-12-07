"""Closed form of the Endpoint state on the constant prefixes 1^m and 2^m.

Coordinates (psi_kernel.py): after appending e_0..e_u the state holds
T[u][d] for -u-1 <= d <= u, with column[i] = T[u][-i] (i = 0..u+1) and
diagonal[k] = T[u][k] (k = 0..u); T[u][-u-1] = e_u, T[u][-u] = BOUNDARY[e_u]
= e_u XOR 3, and T[u][d+1] = CONE[T[u-1][d]][T[u][d]] for -u <= d < u.

Closed form (sym in {1, 2}, W = sym^m, u = m - 1):

    T[m-1][d] = sym            if (m + d) is even
              = sym XOR 3      if (m + d) is odd,      for -m <= d <= m-1.

Proof by induction on m. Base m = 1: T[0][-1] = sym, T[0][0] = sym XOR 3.
Step: T[m][-m-1] = sym and T[m][-m] = sym XOR 3 hold by construction, and
for -m <= d < m the recurrence reads the previous column, which by the
hypothesis alternates with the opposite phase, so the two table entries

    CONE[sym XOR 3][sym] == sym XOR 3      (d + m + 1 even, d + m odd)
    CONE[sym][sym XOR 3] == sym            (d + m + 1 odd,  d + m even)

carry the alternation one cell further.  Those two entries per symbol are
the whole finite check: the two-letter transducer reading (sym, sym XOR 3)
returns the state sym XOR 3 to itself after one period.  The virtual left
parent 3 of column 0 never enters because the stored range is d <= u.

Corollary (cut after sym^m s, s in {0,1,2,3}): the last column reads m
periods of (sym, sym XOR 3) from the state s XOR 3, so
cut(sym^m s) = P_sym^m(s XOR 3) with P_1 = CONE[2] o CONE[1] = (0 1)(2)(3)
and P_2 = CONE[1] o CONE[2] = (0)(1)(2 3).  Hence for every m >= 1:
1^m is in neither L_1(2) nor L_1(3) (cut 2 needs s = 1, inadmissible after
a 1; cut 3 needs s = 0, not binary); 2^m is in L_1(2) iff m is even and
in L_1(3) iff m is odd.

Exit status 0 iff every check passes.
"""
from __future__ import annotations

import sys

sys.path.insert(0, "experiments/rule30/p1-period2-invariant")
from psi_kernel import BOUNDARY, CONE, Endpoint  # noqa: E402

M = int(sys.argv[1]) if len(sys.argv) > 1 else 200
failures = 0


def report(ok: bool, text: str) -> None:
    global failures
    print(("PASS " if ok else "FAIL ") + text)
    if not ok:
        failures += 1


def closed_form_cell(sym: int, m: int, d: int) -> int:
    return sym if (m + d) % 2 == 0 else sym ^ 3


def compose(*maps):
    def f(x):
        for g in maps:
            x = g[x]
        return x

    return tuple(f(x) for x in range(4))


# 1. The finite transducer check that carries the induction.
for sym in (1, 2):
    report(BOUNDARY[sym] == sym ^ 3, f"base: BOUNDARY[{sym}] == {sym ^ 3}")
    report(CONE[sym ^ 3][sym] == sym ^ 3, f"step: CONE[{sym ^ 3}][{sym}] == {sym ^ 3}")
    report(CONE[sym][sym ^ 3] == sym, f"step: CONE[{sym}][{sym ^ 3}] == {sym}")
    # one period of the two-letter transducer returns sym^3 to itself and emits (sym, sym^3)
    state = sym ^ 3
    emitted = []
    for letter in (sym, sym ^ 3):
        state = CONE[letter][state]
        emitted.append(state)
    report(
        state == sym ^ 3 and emitted == [sym, sym ^ 3],
        f"period: reading ({sym},{sym ^ 3}) from {sym ^ 3} emits {emitted} and returns to {state}",
    )

# 2. The closed form against psi_kernel.Endpoint, both symbols, m <= M.
for sym in (1, 2):
    e = Endpoint()
    bad = None
    for m in range(1, M + 1):
        e.append(sym)
        if len(e.column) != m + 1 or len(e.diagonal) != m:
            bad = ("shape", m, len(e.column), len(e.diagonal))
            break
        for i in range(m + 1):
            if e.column[i] != closed_form_cell(sym, m, -i):
                bad = ("column", m, i, e.column[i])
                break
        if bad:
            break
        for k in range(m):
            if e.diagonal[k] != closed_form_cell(sym, m, k):
                bad = ("diagonal", m, k, e.diagonal[k])
                break
        if bad:
            break
    report(bad is None, f"closed form on {sym}^m for all m <= {M} (column and diagonal); first failure: {bad}")

# 3. Corollary: the cut after sym^m s for every s, and membership of sym^m itself.
P = {1: compose(CONE[1], CONE[2]), 2: compose(CONE[2], CONE[1])}
report(P[1] == (1, 0, 2, 3), f"P_1 = CONE[2] o CONE[1] = {P[1]} = (0 1)(2)(3)")
report(P[2] == (0, 1, 3, 2), f"P_2 = CONE[1] o CONE[2] = {P[2]} = (0)(1)(2 3)")


def power(perm, n):
    out = tuple(range(4))
    for _ in range(n):
        out = tuple(perm[x] for x in out)
    return out


def in_L1(e: Endpoint, last: int, c: int) -> int:
    n = e.length
    for s in (1, 2):
        _, nd = e.peek(s)
        if nd[n] == c:
            return 0 if (s == 1 and last == 1) else 1
    return 0


for sym in (1, 2):
    e = Endpoint()
    bad = None
    for m in range(1, M + 1):
        e.append(sym)
        pm = power(P[sym], m)
        for s in range(4):
            _, nd = e.peek(s)
            if nd[m] != pm[s ^ 3]:
                bad = ("cut", m, s, nd[m], pm[s ^ 3])
                break
        if bad:
            break
        want = {1: (0, 0), 2: (1 - m % 2, m % 2)}[sym]
        got = (in_L1(e, sym, 2), in_L1(e, sym, 3))
        if got != want:
            bad = ("membership", m, got, want)
            break
    report(bad is None, f"cut({sym}^m s) == P_{sym}^m(s XOR 3) for all s and m <= {M}, and [{sym}^m in L_1(2)], [{sym}^m in L_1(3)] == "
           + ("(0, 0)" if sym == 1 else "([m even], [m odd])") + f"; first failure: {bad}")

print(f"ones_closed_form: {failures} failures, M={M}")
sys.exit(1 if failures else 0)
