"""I3 sharpened. The triangle of a four-state endpoint e is compared with the half-plane of
the column read off e (l_2k = h, l_2k+1 = h XOR lo, centre t mod 2, l_-1 = 1), on ALL
cells. Claim to test: full agreement iff every symbol in {0,3} other than the last is
followed by a symbol in {0,1}. Reason: the only place the triangle assumes a pin is the
BOUNDARY feed INVERSE[3] at row u+1, whose true value with l_(2u+1) = 0 is
INVERSE[1]; the two agree exactly on R in {0,1}. The CONE recurrence assumes nothing."""
import itertools
import sys

from mine import chart, col_from_endpoint, halfplane, pair, triangle
from psi_kernel import INVERSE

print("INVERSE[1] =", INVERSE[1], " INVERSE[3] =", INVERSE[3],
      " agree at R =", [R for R in range(4) if INVERSE[1][R] == INVERSE[3][R]])
fails = 0
bad = None
n_e = n_full = n_pred = 0
for L in range(1, 8):
    for e in itertools.product(range(4), repeat=L):
        if all(s in (1, 2) for s in e):
            continue
        n_e += 1
        X = halfplane(col_from_endpoint(e))
        T = triangle(e)
        full = all(pair(X, *chart(u, d)) == v for (u, d), v in T.items())
        pred = all(e[u + 1] in (0, 1) for u in range(L - 1) if e[u] in (0, 3))
        n_full += full
        n_pred += pred
        if full != pred:
            bad = bad or (e, full, pred)
print(f"four-state endpoints with a 0 or 3, length <= 7: {n_e}; full agreement {n_full}; predicate {n_pred}")
print("PASS" if bad is None else f"FAIL {bad}",
      "triangle == read-off unpinned configuration iff every non-final 0/3 is followed by 0 or 1")
fails += bad is not None
print("I3-CHAR RESULT:", "ALL PASS" if fails == 0 else f"{fails} FAILURES")
sys.exit(1 if fails else 0)
