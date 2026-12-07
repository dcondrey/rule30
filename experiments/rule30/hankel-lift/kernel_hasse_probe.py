"""Where the deep invariant factor of the marked Hankel matrix is decided.

H(v) = sum_k v^k H_k with v = u + 1 and H_k the Hankel matrix of the Hasse coefficient
A_k = z^k CT_x(B P^k) (B the lone-seed diagram, P its adjacent-11 field). For each order N with a
kernel direction n of H_0 = H_N(c): the Smith exponents of the Schur complement of H(v) on ker H_0
(these are the nonzero elementary-divisor exponents), the deep direction n_deep in ker H_0 carrying the
largest exponent, and for it
  direct(k)   first k with n^T H_k n != 0        (the quadratic form alone),
  vector(k)   first k with H_k n != 0            (the image alone),
  outside(k)  first k with H_k n not in im H_0   (what the Schur complement sees first),
  im_chain    for each k < exponent whether the Schur-corrected image vanishes mod v^(k+1).
Usage: kernel_hasse_probe.py RULE T K N [N ...]; writes kernel_hasse_probe_<rule>_T<T>.json."""
import json, sys
import numpy as np
from scipy.signal import fftconvolve

RULE = int(sys.argv[1]); T = int(sys.argv[2]); K = int(sys.argv[3]); ORDERS = [int(a) for a in sys.argv[4:]]
X = 2 * T + 1
MASK = (1 << K) - 1
f = {30: lambda a, b, c: a ^ (b | c), 190: lambda a, b, c: (a ^ b) | c}[RULE]

x = {0: 1}; rows = []
for n in range(T + 1):
    rows.append(dict(x)); lo, hi = min(x) - 1, max(x) + 1
    x = {j: 1 for j in range(lo, hi + 1) if f(x.get(j - 1, 0), x.get(j, 0), x.get(j + 1, 0))}
centre = [rows[n].get(0, 0) for n in range(T + 1)]
B = np.zeros((X, T + 1), np.uint8); P = np.zeros((X, T + 1), np.uint8)
for t in range(T + 1):
    for j in rows[t]:
        B[j + T, t] = 1
        if rows[t].get(j + 1, 0): P[j + T, t] = 1


def mul(a, b):
    full = np.rint(fftconvolve(a.astype(np.float64), b.astype(np.float64))).astype(np.int64) & 1
    return full[T:T + X, :T + 1].astype(np.uint8)


# Generic route (any rule with the one-cell terms a + b + c): E = 1/B + Q, C(u, z) = CT_x 1 / (Q + u E),
# computed as bivariate (x, u) series per z-degree as in divisor_profile.py, then re-expanded at u = 1 + v.
UB = T // 2 + 2


def mul2(a, b):
    full = np.rint(fftconvolve(a.astype(np.float64), b.astype(np.float64))).astype(np.int64) & 1
    return full[T:T + X, :UB].astype(np.uint8)


def inv_series(M):
    one = np.zeros((X, UB), np.uint8); one[T, 0] = 1
    out = [one]
    for n in range(1, T + 1):
        acc = np.zeros((X, UB), np.uint8)
        for k in range(1, n + 1): acc ^= mul2(M[k], out[n - k])
        out.append(acc)
    return out


Bz = []
for n in range(T + 1):
    a = np.zeros((X, UB), np.uint8); a[:, 0] = B[:, n]; Bz.append(a)
Binv = inv_series(Bz)
Qz = [np.zeros((X, UB), np.uint8) for _ in range(T + 1)]; Qz[0][T, 0] = 1
for d_ in (-1, 0, 1): Qz[1][T + d_, 0] = 1
Mz = []
for n in range(T + 1):
    m = Qz[n].copy(); m[:, 1:] ^= (Binv[n] ^ Qz[n])[:, :-1]; Mz.append(m)
Gu = inv_series(Mz)
c_u = [int(sum(int(Gu[n][T, b]) << b for b in range(UB))) for n in range(T + 1)]
assert [bin(p).count("1") & 1 for p in c_u] == centre


def to_v(p):
    # u = 1 + v: [v^m] = sum_b C(b, m) [u^b] mod 2, odd iff m is a submask of b (Lucas)
    out = 0; b = 0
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
hasse = [np.array([c_v[n] >> k & 1 for n in range(T + 1)], np.uint8) for k in range(K)]
assert all(int(hasse[1][n]) == (centre[n] ^ centre[n // 2]) for n in range(1, T + 1))

if RULE == 30:
    # Rule 30 only: Q B = 1 + z P, so a_k[n] = [z^n] A_k = [x^0 z^(n-k)] B P^k, the adjacent-11 field
    BPk = B.copy()
    for k in range(K):
        a = np.zeros(T + 1, np.uint8)
        if k <= T: a[k:] = BPk[T, :T + 1 - k]
        assert (a == hasse[k]).all(), k
        if k < K - 1: BPk = mul(BPk, P)


def val(a):
    return (a & -a).bit_length() - 1 if a else None


def pmul(a, b):
    r = 0
    while b:
        if b & 1: r ^= a
        a <<= 1; b >>= 1
    return r


def smul(a, b):
    return pmul(a, b) & MASK


def inv_unit(a):
    inv = 1
    for n in range(1, K):
        s = 0
        for k in range(1, n + 1):
            if a >> k & 1 and inv >> (n - k) & 1: s ^= 1
        inv |= s << n
    return inv


def smith(A, track=False):
    """Smith exponents of a square matrix over GF(2)[[v]]; with track, also the column-operation
    matrix V (A V = row-equivalent diagonal) so column i of V spans the direction with exponent i."""
    A = [r[:] for r in A]; N = len(A)
    V = [[1 << 0 if i == j else 0 for j in range(N)] for i in range(N)] if track else None
    exps = []; prec = K
    for k in range(N):
        best = None
        for i in range(k, N):
            for j in range(k, N):
                e = val(A[i][j])
                if e is not None and (best is None or e < best[0]): best = (e, i, j)
        if best is None or best[0] >= prec:
            exps += [None] * (N - k); break
        e, i, j = best
        A[k], A[i] = A[i], A[k]
        for r in A: r[k], r[j] = r[j], r[k]
        if track:
            for r in V: r[k], r[j] = r[j], r[k]
        exps.append(e)
        pinv = inv_unit(A[k][k] >> e)
        for i in range(k + 1, N):
            if A[i][k]:
                fac = smul(A[i][k] >> e, pinv)
                A[i] = [A[i][j] ^ smul(fac, A[k][j]) for j in range(N)]
        for j in range(k + 1, N):
            if A[k][j]:
                fac = smul(A[k][j] >> e, pinv)
                for i in range(N): A[i][j] ^= smul(fac, A[i][k])
                if track:
                    for i in range(N): V[i][j] ^= smul(fac, V[i][k])
        prec -= e
    return (exps, V) if track else exps


def gf2_kernel_and_pivots(M):
    """Row-reduce the 0/1 matrix M; return kernel basis vectors and pivot columns."""
    M = [r[:] for r in M]; N = len(M); piv = []; r = 0
    for c in range(N):
        p = next((i for i in range(r, N) if M[i][c]), None)
        if p is None: continue
        M[r], M[p] = M[p], M[r]
        for i in range(N):
            if i != r and M[i][c]: M[i] = [a ^ b for a, b in zip(M[i], M[r])]
        piv.append(c); r += 1
    free = [c for c in range(N) if c not in piv]
    ker = []
    for fc in free:
        vec = [0] * N; vec[fc] = 1
        for i, pc in enumerate(piv): vec[pc] = M[i][fc]
        ker.append(vec)
    return ker, piv


def in_image(M0, w):
    """Is the 0/1 vector w in the column space of the 0/1 matrix M0?"""
    N = len(M0); aug = [M0[i][:] + [w[i]] for i in range(N)]
    r = 0
    for c in range(N):
        p = next((i for i in range(r, N) if aug[i][c]), None)
        if p is None: continue
        aug[r], aug[p] = aug[p], aug[r]
        for i in range(N):
            if i != r and aug[i][c]: aug[i] = [a ^ b for a, b in zip(aug[i], aug[r])]
        r += 1
    return all(not (row[N] and not any(row[:N])) for row in aug)


def probe(N):
    H = [[c_v[i + j] for j in range(N)] for i in range(N)]
    H0 = [[c_v[i + j] & 1 for j in range(N)] for i in range(N)]
    ker, piv = gf2_kernel_and_pivots(H0)
    d = len(ker)
    out = dict(N=N, rank=N - d, nullity=d, exponents_full=sorted(e for e in smith(H) if e))
    if d == 0: return out
    # basis change: columns = pivot rows of H0 (an invertible block of H_RR(0)) then the kernel vectors
    cols = [[1 if i == p else 0 for i in range(N)] for p in piv] + ker
    # G = Wt H W with W the change of basis (entries 0/1), over GF(2)[[v]]
    HW = [[0] * N for _ in range(N)]
    for i in range(N):
        for j in range(N):
            s = 0
            for t in range(N):
                if cols[j][t]: s ^= H[i][t]
            HW[i][j] = s
    G = [[0] * N for _ in range(N)]
    for i in range(N):
        for j in range(N):
            s = 0
            for t in range(N):
                if cols[i][t]: s ^= HW[t][j]
            G[i][j] = s
    r = N - d
    # Schur complement on the kernel block: S = G_KK - G_KR G_RR^-1 G_RK, G_RR unit mod v
    # invert G_RR over GF(2)[[v]] by Gauss-Jordan (its constant term is invertible)
    A = [G[i][:r] + [1 << 0 if i == j else 0 for j in range(r)] for i in range(r)]
    for c in range(r):
        p = next(i for i in range(c, r) if A[i][c] & 1)
        A[c], A[p] = A[p], A[c]
        pinv = inv_unit(A[c][c])
        A[c] = [smul(pinv, a) for a in A[c]]
        for i in range(r):
            if i != c and A[i][c]:
                fac = A[i][c]
                A[i] = [a ^ smul(fac, b) for a, b in zip(A[i], A[c])]
    Ginv = [row[r:] for row in A]
    GRK = [[G[i][r + j] for j in range(d)] for i in range(r)]
    GKR = [[G[r + i][j] for j in range(r)] for i in range(d)]
    tmp = [[0] * d for _ in range(r)]
    for i in range(r):
        for j in range(d):
            s = 0
            for t in range(r): s ^= smul(Ginv[i][t], GRK[t][j])
            tmp[i][j] = s
    S = [[G[r + i][r + j] for j in range(d)] for i in range(d)]
    for i in range(d):
        for j in range(d):
            s = 0
            for t in range(r): s ^= smul(GKR[i][t], tmp[t][j])
            S[i][j] ^= s
    exps, V = smith(S, track=True)
    out["exponents_schur"] = exps
    top = max(range(d), key=lambda i: (exps[i] is None, exps[i] or 0))
    # deep direction: column top of V, reduced mod v, expressed in ker coordinates then in Z^N
    coeff = [V[i][top] & 1 for i in range(d)]
    n_deep = [0] * N
    for i in range(d):
        if coeff[i]: n_deep = [a ^ b for a, b in zip(n_deep, ker[i])]
    assert all(sum(H0[i][j] & n_deep[j] for j in range(N)) % 2 == 0 for i in range(N))
    out["deep_exponent"] = exps[top]
    out["deep_direction"] = "".join(map(str, n_deep))
    out["deep_support"] = [i for i in range(N) if n_deep[i]]
    # the deep direction's quadratic form, image and image-outside-im H0, order by order
    Hk = [[[int(hasse[k][i + j]) for j in range(N)] for i in range(N)] for k in range(min(K, 2 * N))]
    def img(k): return [sum(Hk[k][i][j] & n_deep[j] for j in range(N)) % 2 for i in range(N)]
    def quad(k): return sum(n_deep[i] & img(k)[i] for i in range(N)) % 2
    direct = next((k for k in range(len(Hk)) if quad(k)), None)
    vector = next((k for k in range(len(Hk)) if any(img(k))), None)
    outside = next((k for k in range(len(Hk)) if not in_image(H0, img(k))), None)
    out.update(direct_first_k=direct, vector_first_k=vector, outside_image_first_k=outside)
    # full series H(v) n_deep: valuation after Schur correction equals the exponent when top is unique
    Hn = [0] * N
    for i in range(N):
        s = 0
        for j in range(N):
            if n_deep[j]: s ^= H[i][j]
        Hn[i] = s
    out["val_H_n_entries_min"] = min((val(a) for a in Hn if a), default=None)
    q = 0
    for i in range(N):
        if n_deep[i]: q ^= Hn[i]
    out["val_quadratic_form"] = val(q)
    # the other kernel directions, for contrast
    others = []
    for i in range(d):
        if i == top: continue
        cf = [V[t][i] & 1 for t in range(d)]
        nv = [0] * N
        for t in range(d):
            if cf[t]: nv = [a ^ b for a, b in zip(nv, ker[t])]
        if not any(nv): continue
        imk = lambda k: [sum(Hk[k][a][b] & nv[b] for b in range(N)) % 2 for a in range(N)]
        others.append(dict(exponent=exps[i], support=[t for t in range(N) if nv[t]],
                           direct_first_k=next((k for k in range(len(Hk)) if sum(nv[a] & imk(k)[a] for a in range(N)) % 2), None),
                           outside_image_first_k=next((k for k in range(len(Hk)) if not in_image(H0, imk(k))), None)))
    out["other_directions"] = others
    return out


results = []
for N in ORDERS:
    res = probe(N); results.append(res)
    print(json.dumps(res), flush=True)
json.dump(dict(rule=RULE, T=T, K=K, results=results), open(f"kernel_hasse_probe_{RULE}_T{T}.json", "w"), indent=1)
