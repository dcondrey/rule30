"""I1: T[u][d] = 2 x(t,i) + x(t,i-1) at (t,i) = (u-d-1, -(u+d+2)), random binary endpoints
of length 12..16 (document: exhaustive to 10). My half-plane, my triangle from CONE, my tables.
Also: my tables equal psi_kernel's; my half-plane is inverted exactly by forward Rule 30;
my triangle equals psi_kernel.Endpoint's column/diagonal."""
import random
import sys

from mine import (MY_BOUNDARY, MY_CONE, chart, col_from_endpoint, halfplane, pair, triangle,
                  evolve, cell, random_binary)
from psi_kernel import BOUNDARY, CONE, Endpoint

fails = 0

print("MY_CONE     =", MY_CONE)
print("psi CONE    =", CONE)
print("MY_BOUNDARY =", MY_BOUNDARY, " psi BOUNDARY =", BOUNDARY)
if MY_CONE != CONE or MY_BOUNDARY != BOUNDARY:
    print("FAIL tables differ")
    fails += 1
else:
    print("PASS my tables derived from Rule 30 equal psi_kernel.CONE and BOUNDARY")

rng = random.Random(20260916)
cells = 0
ends = 0
first_bad = None
first_bad_kernel = None
first_bad_inv = None
for length in range(12, 17):
    for _ in range(120):
        e = random_binary(length, rng)
        ends += 1
        col = col_from_endpoint(e)
        X = halfplane(col)
        T = triangle(e)
        # self-consistency: forward Rule 30 from the cone's row 0 reproduces the column and cone
        t_max = max(col)
        row0 = [X[(0, i)] for i in range(-(t_max + 1), 0)]
        rows, colf = evolve(row0, t_max)
        for t in range(t_max + 1):
            if colf[t] != col[t]:
                first_bad_inv = first_bad_inv or (e, t)
            for i in range(-(t_max + 1) + t, 1):
                if cell(rows, t, i) != X[(t, i)]:
                    first_bad_inv = first_bad_inv or (e, t, i)
        # I1 on every triangle cell
        for (u, d), v in T.items():
            t, i = chart(u, d)
            cells += 1
            if pair(X, t, i) != v:
                first_bad = first_bad or (e, u, d, v, pair(X, t, i))
        # my triangle equals the kernel's Endpoint
        st = Endpoint()
        for u, s in enumerate(e):
            st.append(s)
            for k in range(u + 2):
                if st.column[k] != T[(u, -k)]:
                    first_bad_kernel = first_bad_kernel or (e, u, -k)
            for k in range(u + 1):
                if st.diagonal[k] != T[(u, k)]:
                    first_bad_kernel = first_bad_kernel or (e, u, k)

print(f"random binary endpoints length 12..16: {ends} endpoints, {cells} triangle cells")
print("PASS" if first_bad_inv is None else f"FAIL {first_bad_inv}", "half-plane inverted by forward Rule 30")
print("PASS" if first_bad is None else f"FAIL {first_bad}", "I1 chart on every cell")
print("PASS" if first_bad_kernel is None else f"FAIL {first_bad_kernel}", "my recurrence triangle == psi_kernel.Endpoint")
fails += (first_bad is not None) + (first_bad_kernel is not None) + (first_bad_inv is not None)

# Edge claims: e_u = pair(2u,-1) = (1-rho_u, rho_u); T[u][-u] = pair(2u-1,-2); d = u is t = -1
bad = None
for length in (12, 16):
    for _ in range(50):
        e = random_binary(length, rng)
        X = halfplane(col_from_endpoint(e))
        for u, s in enumerate(e):
            rho = 1 if s == 1 else 0
            if pair(X, 2 * u, -1) != s or (X[(2 * u, -1)], X[(2 * u, -2)]) != (1 - rho, rho):
                bad = bad or ("I2", e, u)
            if pair(X, 2 * u - 1, -2) != MY_BOUNDARY[s]:
                bad = bad or ("I3-edge", e, u)
            if chart(u, u)[0] != -1 or chart(u, -u - 1) != (2 * u, -1) or chart(u, -u) != (2 * u - 1, -2):
                bad = bad or ("chart-edges", u)
print("PASS" if bad is None else f"FAIL {bad}", "I2 endpoint symbol, boundary edge, d=u is t=-1")
fails += bad is not None

print("I1 RESULT:", "ALL PASS" if fails == 0 else f"{fails} FAILURES")
sys.exit(1 if fails else 0)
