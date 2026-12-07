"""Shifted identity S_(n+2)(s) = run_c(e_1..e_(n+1)) and cut'_0 = c at widths 19..30, beyond
the document's exhaustive range. Seeds with pins k <= n+1 are constructed, not hoped for:
choose l_0..l_(2n+3) with l_odd = 1, read the row-0 cells at -1..-(2n+4) off the cone
(x(0,-m) is a bijective function of l_(m-1) given the earlier l), keep the ones whose
width is w, fill the remaining cells at random."""
import random
import sys

from mine import S, endpoint_word, evolve, halfplane, triangle
from psi_kernel import Endpoint
from seam_history_inheritance import run as sh_run

rng = random.Random(1930)
fails = 0
bad = None
n_s = 0
hist = {}
by_w = {}
while n_s < 600:
    w = rng.randint(19, 30)
    n = (w - 3) // 2
    c = 2 if w % 2 else 3
    col = {-1: 1}
    for t in range(0, 2 * n + 4):
        col[t] = rng.randint(0, 1) if t % 2 == 0 else 1
    X = halfplane(col)
    inner = [X[(0, i)] for i in range(-(2 * n + 4), 0)]  # positions -(2n+4)..-1
    if c == 2:
        if inner[0] != 0 or inner[1] != 1:  # width 2n+3: x(0,-(2n+4)) = 0, x(0,-(2n+3)) = 1
            continue
        row0 = inner[1:]
    else:
        if inner[0] != 1:  # width 2n+4
            continue
        row0 = inner
    assert len(row0) == w and row0[0] == 1
    rows, colf = evolve(row0, 2 * (n + 3 * n + 14) + 2)
    assert colf[:2 * n + 4] == [col[t] for t in range(0, 2 * n + 4)]
    e = endpoint_word(colf)
    assert all(s in (1, 2) for s in e[:n + 2])
    n_s += 1
    by_w[w] = by_w.get(w, 0) + 1
    W2 = tuple(e[1:n + 2])
    st = Endpoint()
    for s in W2:
        st.append(s)
    r, f = sh_run(st, W2, n + 1, c, "wide", 3 * (n + 1) + 8)
    hist[r] = hist.get(r, 0) + 1
    if r != S(e, n + 2) or f != tuple(e[n + 2:n + 2 + r]):
        bad = bad or ("shifted run", w, row0, W2, r, S(e, n + 2))
    if triangle(tuple(e[1:n + 3]))[(n + 1, n + 1)] != c:
        bad = bad or ("cut0' via triangle", w, row0)
    row1 = rows[1]
    x1 = lambda i: row1[len(row1) + i] if -len(row1) <= i <= -1 else 0  # noqa: E731
    if 2 * x1(-(2 * n + 4)) + x1(-(2 * n + 5)) != c:
        bad = bad or ("cut0' via row 1", w, row0)
    if not any(a == b == 1 for a, b in zip(e[:n + 2], e[1:n + 2])) and S(e, 0) != n + 2 + S(e, n + 2):
        bad = bad or ("S0 split", w, row0)
print(f"{n_s} constructed seeds with pins k <= n+1, widths {dict(sorted(by_w.items()))}")
print(f"shifted run histogram {dict(sorted(hist.items()))}")
print("PASS" if bad is None else f"FAIL {bad}", "shifted identity, cut'_0 = c (two ways), S_0 = n+2+S_(n+2), w = 19..30")
fails += bad is not None
print("I10-SHIFT RESULT:", "ALL PASS" if fails == 0 else f"{fails} FAILURES")
sys.exit(1 if fails else 0)
