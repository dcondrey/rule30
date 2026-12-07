"""Check: Q B = 1 + z P; C(u,z) = CT_x B / (1 + (u+1) z P); A_1 = odd-excursion parity; A_2 formula (5);
Rule 190: row formula, centre (1110)^inf, marked series via the cubic, marked Hankel determinants nonzero with
ord_{u+1} >= 2(N-4). Writes source_control_check.json."""
import json, sys
import numpy as np
from scipy.signal import fftconvolve
T = 36; U = T + 3; X = 2 * T + 1
def mul(a, b):
    f = np.rint(fftconvolve(a.astype(float), b.astype(float))).astype(np.int64) & 1
    return f[T:T + X, :U].astype(np.uint8)
def inv_series(M):
    one = np.zeros((X, U), np.uint8); one[T, 0] = 1; out = [one]
    for n in range(1, T + 1):
        acc = np.zeros((X, U), np.uint8)
        for k in range(1, n + 1): acc ^= mul(M[k], out[n - k])
        out.append(acc)
    return out
def diagram(f):
    x = {0: 1}; rows = []
    for n in range(T + 1):
        rows.append(dict(x)); lo, hi = min(x) - 1, max(x) + 1
        x = {j: 1 for j in range(lo, hi + 1) if f(x.get(j - 1, 0), x.get(j, 0), x.get(j + 1, 0))}
    return rows
def series(rows, pair=False):
    out = []
    for n in range(T + 1):
        a = np.zeros((X, U), np.uint8)
        for j in rows[n]:
            if not pair: a[j + T, 0] = 1
            elif rows[n].get(j + 1, 0): a[j + T, 0] = 1
        out.append(a)
    return out
def pstr(p):
    return "0" if p == 0 else "+".join(("1" if i == 0 else "u" if i == 1 else f"u^{i}") for i in range(p.bit_length()) if p >> i & 1)
def pmul(a, b):
    r = 0
    while b:
        if b & 1: r ^= a
        a <<= 1; b >>= 1
    return r
def pdivmod(a, b):
    q = 0; db = b.bit_length()
    while a and a.bit_length() >= db:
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
                num = pmul(A[i][j], A[k][k]) ^ pmul(A[i][k], A[k][j]); q, r = pdivmod(num, prev); assert r == 0; A[i][j] = q
        prev = A[k][k]
    return A[n - 1][n - 1]
def ord1(D):
    k = 0
    while D:
        q, r = pdivmod(D, 3)
        if r: return k
        D = q; k += 1
    return None
out = {}
for name, f in (("30", lambda a, b, c: a ^ (b | c)), ("190", lambda a, b, c: (a ^ b) | c)):
    rows = diagram(f); B = series(rows); P = series(rows, pair=True)
    Q = [np.zeros((X, U), np.uint8) for _ in range(T + 1)]; Q[0][T, 0] = 1
    for d in (-1, 0, 1): Q[1][T + d, 0] = 1
    # QB vs 1 + zP
    QB = [np.zeros((X, U), np.uint8) for _ in range(T + 1)]
    for n in range(T + 1):
        for k in range(0, min(n, 1) + 1): QB[n] ^= mul(Q[k], B[n - k])
    rhs = [np.zeros((X, U), np.uint8) for _ in range(T + 1)]; rhs[0][T, 0] = 1
    for n in range(1, T + 1): rhs[n] = P[n - 1]
    qb_ok = all((QB[n] == rhs[n]).all() for n in range(T + 1))
    # C(u,z) = CT_x B / (1 + (u+1) z P): denominator D[n] = [n==0] + (1+u) P[n-1]
    Den = [np.zeros((X, U), np.uint8) for _ in range(T + 1)]; Den[0][T, 0] = 1
    for n in range(1, T + 1):
        Den[n] = P[n - 1].copy(); Den[n][:, 1:] ^= P[n - 1][:, :-1]
    Dinv = inv_series(Den)
    Cu = [np.zeros((X, U), np.uint8) for _ in range(T + 1)]
    for n in range(T + 1):
        for k in range(n + 1): Cu[n] ^= mul(B[k], Dinv[n - k])
    c = [int(sum(int(Cu[n][T, b]) << b for b in range(U))) for n in range(T + 1)]
    centre = [rows[n].get(0, 0) for n in range(T + 1)]
    res = dict(QB_eq_1_plus_zP=qb_ok, c_at_1_is_centre=[bin(v).count("1") & 1 for v in c] == centre, centre=centre[:16])
    if name == "30":
        prev = json.load(open("excursion_check.json"))["c_marked"]
        res["matches_monomial_engine"] = all(pstr(c[n]) == prev[n] for n in range(len(prev)))
        # Hasse coefficients: c_n(1+eps): A_m(n) = sum_b C(b,m) c_n^(b)
        from math import comb
        A = lambda m, n: sum(comb(b, m) & 1 for b in range(U) if c[n] >> b & 1) & 1
        res["A1_is_odd_parity"] = all(A(1, n) == (centre[n] ^ centre[n // 2]) for n in range(1, T + 1))
        s = lambda t, j: rows[t].get(j, 0) if 0 <= t <= T else 0
        A2f = lambda n: sum(s(t, j) & s(t, j + 1) & s(n - 2 - 2 * t, -2 * j) for t in range(0, (n - 2) // 2 + 1) for j in range(-T, T + 1)) & 1
        res["A2_formula_5"] = all(A(2, n) == A2f(n) for n in range(2, T + 1))
    else:
        res["row_formula_7"] = all(set(rows[t]) == {j for j in range(-t, t + 1) if (j + t) % 4 != 3} for t in range(T + 1))
        res["centre_1110"] = centre == [(1, 1, 1, 0)[n % 4] for n in range(T + 1)]
        # marked series via cubic: s^3 + s + u z^2 s^2 + z^2 + (1+u) z^3 = 0, C = (1+z+s)/(1+s^2); solve s as series in z with poly-in-u coeffs
        # iterate s <- s^3 + u z^2 s^2 + z^2 + (1+u) z^3  (char 2 rearrangement of the cubic), as truncated series
        def smul(a, b):
            r = [0] * (T + 1)
            for i in range(T + 1):
                if a[i]:
                    for j in range(T + 1 - i): r[i + j] ^= pmul(a[i], b[j])
            return r
        s_ = [0] * (T + 1)
        for _ in range(T + 2):
            s3 = smul(smul(s_, s_), s_); s2 = smul(s_, s_)
            new = [0] * (T + 1)
            for i in range(T + 1): new[i] = s3[i] ^ (pmul(s2[i - 2], 2) if i >= 2 else 0)
            new[2] ^= 1; new[3] ^= 3
            s_ = new
        num = [0] * (T + 1); num[0] ^= 1; num[1] ^= 1
        for i in range(T + 1): num[i] ^= s_[i]
        den = smul(s_, s_); den[0] ^= 1
        inv = [1] + [0] * T
        for n in range(1, T + 1):
            v = 0
            for k in range(1, n + 1): v ^= pmul(den[k], inv[n - k])
            inv[n] = v
        c190 = smul(num, inv)
        res["cubic_series_matches_marked_returns"] = all(c190[n] == c[n] for n in range(T + 1))
        tab = []
        for N in range(1, 15):
            D = bareiss([[c[i + j] for j in range(N)] for i in range(N)]); o = ord1(D) if D else None
            tab.append((N, D != 0, o, None if o is None else o >= 2 * (N - 4)))
        res["marked_dets_N_nonzero_ord_bound"] = tab
    out[name] = res
    print(name, {k: v for k, v in res.items() if k not in ("centre",)}, flush=True)
json.dump(out, open("source_control_check.json", "w"), indent=1, default=str)
