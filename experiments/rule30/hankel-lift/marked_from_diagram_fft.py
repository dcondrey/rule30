"""Marked return series from the lone-seed diagram alone.

G(x,1,z) = sum_{n,j} x_(-j)(n) x^j z^n is the diagram itself (the parity of paths {0} -> {j} of length n is
[X_j] K^n X_0, the centre cell at time n from a seed at j). Hence the multi-cell excursion series is
E = 1/G(x,1,z) + Q with Q = 1 + z(1 + x + 1/x), and C(u,z) = CT_x 1/(Q + u E). From it: marked returns c_n(u),
marked Hankel determinants D_N(u), their order of vanishing at u = 1, the certified rank N - ord/2, and the
true rank. Cross-checked against the direct monomial engine (excursion_check.json) for n <= 8.
Writes marked_from_diagram.json."""
import json, sys
import numpy as np
from scipy.signal import fftconvolve

T = int(sys.argv[1]) if len(sys.argv) > 1 else 30
U = T // 2 + 2; X = 2 * T + 1                      # x exponent j <-> row j + T ; u exponent <-> column

def mul(a, b):
    full = np.rint(fftconvolve(a.astype(np.float64), b.astype(np.float64))).astype(np.int64) & 1
    return full[T:T + X, :U].astype(np.uint8)

def inv_series(M):                                  # M[0] = 1
    one = np.zeros((X, U), np.uint8); one[T, 0] = 1
    out = [one]
    for n in range(1, T + 1):
        acc = np.zeros((X, U), np.uint8)
        for k in range(1, n + 1): acc ^= mul(M[k], out[n - k])
        out.append(acc)
    return out

# lone-seed diagram
x = {0: 1}; rows = []
for n in range(T + 1):
    rows.append(dict(x)); lo, hi = min(x) - 1, max(x) + 1
    x = {j: 1 for j in range(lo, hi + 1) if x.get(j - 1, 0) ^ (x.get(j, 0) | x.get(j + 1, 0))}
centre = [rows[n].get(0, 0) for n in range(T + 1)]
G = []
for n in range(T + 1):
    a = np.zeros((X, U), np.uint8)
    for j in rows[n]: a[-j + T, 0] = 1               # coefficient of x^(-j)... path {0}->{j'} with j' = -j
    G.append(a)
Ginv = inv_series(G)
Q = [np.zeros((X, U), np.uint8) for _ in range(T + 1)]; Q[0][T, 0] = 1
for d in (-1, 0, 1): Q[1][T + d, 0] = 1
E = [Ginv[n] ^ Q[n] for n in range(T + 1)]
assert not E[0].any() and not E[1].any()
M = []
for n in range(T + 1):
    m = Q[n].copy(); m[:, 1:] ^= E[n][:, :-1]        # + u E
    M.append(m)
Gu = inv_series(M)
c = [int(sum(int(Gu[n][T, b]) << b for b in range(U))) for n in range(T + 1)]

def pmul(a, b):
    r = 0
    while b:
        if b & 1: r ^= a
        a <<= 1; b >>= 1
    return r
def pdivmod(a, b):
    q = 0; db = b.bit_length()
    while a.bit_length() >= db and a:
        s = a.bit_length() - db; q ^= 1 << s; a ^= b << s
    return q, a
def bareiss(Mx):
    A = [r[:] for r in Mx]; n = len(A); prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            p = next((r for r in range(k + 1, n) if A[r][k]), None)
            if p is None: return 0
            A[k], A[p] = A[p], A[k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                num = pmul(A[i][j], A[k][k]) ^ pmul(A[i][k], A[k][j]); q, r = pdivmod(num, prev); assert r == 0
                A[i][j] = q
        prev = A[k][k]
    return A[n - 1][n - 1]
def rank2(Mx):
    A = [r[:] for r in Mx]; n = len(A); rk = 0
    for col in range(n):
        p = next((r for r in range(rk, n) if A[r][col]), None)
        if p is None: continue
        A[rk], A[p] = A[p], A[rk]
        for r in range(n):
            if r != rk and A[r][col]: A[r] = [a ^ b for a, b in zip(A[r], A[rk])]
        rk += 1
    return rk
def pstr(p):
    return "0" if p == 0 else "+".join(("1" if i == 0 else "u" if i == 1 else f"u^{i}") for i in range(p.bit_length()) if p >> i & 1)

prev = json.load(open("excursion_check.json"))["c_marked"]
agree = all(pstr(c[n]) == prev[n] for n in range(len(prev)))
table = []
for N in range(1, T // 2 + 2):
    D = bareiss([[c[i + j] for j in range(N)] for i in range(N)])
    nu = None
    if D:
        nu = 0; d = D
        while True:
            q, r = pdivmod(d, 3)                       # divide by u + 1
            if r: break
            d = q; nu += 1
    r = rank2([[centre[i + j] for j in range(N)] for i in range(N)])
    table.append(dict(N=N, D=pstr(D) if D.bit_length() < 40 else f"degree {D.bit_length()-1}, {bin(D).count('1')} terms",
                      ord_u_plus_1=nu, certified=None if nu is None else N - nu // 2, rank=r, det=int(r == N)))
out = dict(T=T, agrees_with_monomial_engine_to_8=agree, centre_from_c=[bin(v).count("1") & 1 for v in c] == centre, table=table)
print("agree with monomial engine (n<=8):", agree, "| c_n(1) = centre:", out["centre_from_c"])
for t in table: print(t["N"], "D=0" if t["D"] == "0" else "D!=0", "ord", t["ord_u_plus_1"], "certified", t["certified"], "rank", t["rank"])
json.dump(out, open(f"marked_from_diagram_T{T}.json", "w"), indent=1)
