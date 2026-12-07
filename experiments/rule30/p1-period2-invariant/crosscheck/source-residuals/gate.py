"""Gate the numpy kernel against psi_kernel.Endpoint / psi on all words n <= NMAX."""
from __future__ import annotations

import sys
from itertools import product

import numpy as np

sys.path.insert(0, "experiments/rule30/p1-period2-invariant/crosscheck/source-residuals")
import kernel_np as K  # noqa: E402
from psi_kernel import CONE, BOUNDARY, Endpoint, psi  # noqa: E402

NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 10

print("CONE =", CONE)
print("BOUNDARY =", BOUNDARY)
print("CONE[1]==CONE[3]:", CONE[1] == CONE[3], "== (3,2,1,0):", CONE[1] == (3, 2, 1, 0))
print("CONE[1][x]==CONE[2][x] for x in {0,1}:", [CONE[1][x] == CONE[2][x] for x in range(4)])


def ref_run(word, c, cap=3):
    """Reference wide-grammar run written directly from the definition with psi_kernel.Endpoint."""
    n = len(word)
    e = Endpoint()
    for s in word:
        e.append(s)
    last = word[-1]
    rho = 0
    while rho < cap:
        chosen = None
        for s in (1, 2):
            _, nd = e.peek(s)
            if nd[n] == c:
                assert chosen is None
                chosen = s
        if chosen is None:
            break
        if chosen == 1 and last == 1:
            break
        e.append(chosen)
        last = chosen
        rho += 1
    return rho


col, diag = K.empty_state()
total_states = 0
total_rho = 0
for n in range(1, NMAX + 1):
    col, diag = K.extend_level(col, diag)
    N = 1 << n
    words = [tuple(1 + ((w >> (n - 1 - k)) & 1) for k in range(n)) for w in range(N)]
    for w, word in enumerate(words):
        e = Endpoint()
        for s in word:
            e.append(s)
        assert list(col[:, w]) == e.column, (word, list(col[:, w]), e.column)
        assert list(diag[:, w]) == e.diagonal, (word, list(diag[:, w]), e.diagonal)
        total_states += 1
    cells, blocked, syms = K.forced_run(col, diag, n, 3)
    r2 = K.rho_from(cells, blocked, 2)
    r3 = K.rho_from(cells, blocked, 3)
    for w, word in enumerate(words):
        assert r2[w] == ref_run(word, 2), (word, r2[w], ref_run(word, 2))
        assert r3[w] == ref_run(word, 3), (word, r3[w], ref_run(word, 3))
        q, _ = psi(word)
        assert tuple(syms[:, w]) == q[:3], (word, syms[:, w], q)
        total_rho += 1
    # E(p) raw
    E = K.count_distinct_states(col, diag)
    print(f"n={n:2d} states ok={N} E(p)={E}")
print(f"gate passed: {total_states} states, {total_rho} words' rho_2, rho_3 and forced symbols agree with psi_kernel")
