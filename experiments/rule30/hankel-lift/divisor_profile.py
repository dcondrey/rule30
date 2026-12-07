"""Elementary-divisor profile of the marked Hankel matrices at u = 1.

H_N(u) = (c_(i+j)(u)) over GF(2)[u]. Localized at the prime u + 1 it is equivalent to
diag((u+1)^e_1, ..., (u+1)^e_N) with sum e_i = ord_(u+1) D_N; the number of e_i = 0 is the rank of the
actual Hankel matrix H_N(c), so ord >= 2 * nullity is the rank bound and the question of whether
N - ord/2 is unbounded is the question of how the excess sum e_i - 2 * nullity behaves. Computed by
Smith elimination over GF(2)[[v]], v = u + 1, at precision K bits. Rule 30 and Rule 190 both go through
E = 1/B + Q from the lone-seed diagram. Writes divisor_profile_<rule>_T<T>.json."""
import json, sys
import numpy as np
from scipy.signal import fftconvolve

RULE = int(sys.argv[1]) if len(sys.argv) > 1 else 30
T = int(sys.argv[2]) if len(sys.argv) > 2 else 64
K = int(sys.argv[3]) if len(sys.argv) > 3 else 128
U = T // 2 + 2; X = 2 * T + 1
MASK = (1 << K) - 1
f = {30: lambda a, b, c: a ^ (b | c), 190: lambda a, b, c: (a ^ b) | c}[RULE]


def mul(a, b):
    full = np.rint(fftconvolve(a.astype(np.float64), b.astype(np.float64))).astype(np.int64) & 1
    return full[T:T + X, :U].astype(np.uint8)


def inv_series(M):
    one = np.zeros((X, U), np.uint8); one[T, 0] = 1
    out = [one]
    for n in range(1, T + 1):
        acc = np.zeros((X, U), np.uint8)
        for k in range(1, n + 1): acc ^= mul(M[k], out[n - k])
        out.append(acc)
    return out


x = {0: 1}; rows = []
for n in range(T + 1):
    rows.append(dict(x)); lo, hi = min(x) - 1, max(x) + 1
    x = {j: 1 for j in range(lo, hi + 1) if f(x.get(j - 1, 0), x.get(j, 0), x.get(j + 1, 0))}
centre = [rows[n].get(0, 0) for n in range(T + 1)]
B = []
for n in range(T + 1):
    a = np.zeros((X, U), np.uint8)
    for j in rows[n]: a[-j + T, 0] = 1
    B.append(a)
Binv = inv_series(B)
Q = [np.zeros((X, U), np.uint8) for _ in range(T + 1)]; Q[0][T, 0] = 1
for d in (-1, 0, 1): Q[1][T + d, 0] = 1
E = [Binv[n] ^ Q[n] for n in range(T + 1)]
M = []
for n in range(T + 1):
    m = Q[n].copy(); m[:, 1:] ^= E[n][:, :-1]
    M.append(m)
Gu = inv_series(M)
c_u = [int(sum(int(Gu[n][T, b]) << b for b in range(U))) for n in range(T + 1)]
assert [bin(v).count("1") & 1 for v in c_u] == centre


def pmul(a, b):
    r = 0
    while b:
        if b & 1: r ^= a
        a <<= 1; b >>= 1
    return r


# u = 1 + v: coefficient of v^m is sum_b C(b, m) [u^b] mod 2; by Lucas C(b, m) is odd iff m is a submask of b
def to_v(p):
    out = 0
    b = 0
    while p:
        if p & 1:
            sub = b
            while True:
                out ^= 1 << sub
                if sub == 0: break
                sub = (sub - 1) & b
        p >>= 1; b += 1
    return out


c_v = [to_v(p) & MASK for p in c_u]


def val(a):
    return (a & -a).bit_length() - 1 if a else None


def inv_unit(a):
    # a odd; series inverse mod v^K
    inv = 1
    for n in range(1, K):
        s = 0
        for k in range(1, n + 1):
            if a >> k & 1 and inv >> (n - k) & 1: s ^= 1
        inv |= s << n
    return inv


def smul(a, b):
    return pmul(a, b) & MASK


def profile(N):
    A = [[c_v[i + j] for j in range(N)] for i in range(N)]
    exps = []
    prec = K
    for k in range(N):
        best = None
        for i in range(k, N):
            for j in range(k, N):
                v = val(A[i][j])
                if v is not None and (best is None or v < best[0]): best = (v, i, j)
        if best is None or best[0] >= prec:
            exps += [None] * (N - k); break
        e, i, j = best
        A[k], A[i] = A[i], A[k]
        for r in A: r[k], r[j] = r[j], r[k]
        exps.append(e)
        piv = A[k][k] >> e
        pinv = inv_unit(piv)
        for i in range(k + 1, N):
            if A[i][k]:
                fac = smul(A[i][k] >> e, pinv)
                A[i] = [A[i][j] ^ smul(fac, A[k][j]) for j in range(N)]
        for j in range(k + 1, N):
            if A[k][j]:
                fac = smul(A[k][j] >> e, pinv)
                for i in range(N): A[i][j] ^= smul(fac, A[i][k])
        prec -= e
    return exps


table = []
for N in range(1, T // 2 + 2):
    ex = profile(N)
    nz = [e for e in ex if e]
    rank = sum(1 for e in ex if e == 0)
    tot = None if any(e is None for e in ex) else sum(ex)
    table.append(dict(N=N, rank=rank, nullity=N - rank, exponents=sorted(nz, key=lambda e: (e is None, e)), ord=tot,
                      excess=None if tot is None else tot - 2 * (N - rank)))
    print(N, "rank", rank, "exps", table[-1]["exponents"], "ord", tot, "excess", table[-1]["excess"], flush=True)
json.dump(dict(rule=RULE, T=T, K=K, table=table), open(f"divisor_profile_{RULE}_T{T}.json", "w"), indent=1)
