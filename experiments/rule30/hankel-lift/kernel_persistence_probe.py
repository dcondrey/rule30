"""Exponent against age for every kernel direction of the centre Hankel matrix, order by order.

H(v) = sum_k v^k H_k with v = u + 1 as in kernel_hasse_probe.py. At each order N the Schur complement of
H(v) on ker H_0 = ker H_N(c) carries the nonzero elementary-divisor exponents, and its Smith column matrix
gives the exponent filtration F_e = {n in ker H_0 : some lift of n is annihilated mod v^e}, with
dim F_e = #{exponents >= e}. A direction n of ker H_N survives to N + 1 iff its zero-padded extension lies
in ker H_(N+1), which is one new linear condition (row N of H_(N+1)); so the age of a direction is its number
of trailing zeros, the age filtration is A_a = {n : n_(N-a) = ... = n_(N-1) = 0}, and the whole picture is
the joint filtration dim(F_e cap A_a). When the nullity is at most ENUM_MAX the probe also enumerates every
nonzero kernel vector with its exact age, exponent, survival and exponent at the next order.
Usage: kernel_persistence_probe.py RULE T K NMAX; writes kernel_persistence_probe_<rule>_T<T>.json."""
import json, sys
import numpy as np
from scipy.signal import fftconvolve

RULE = int(sys.argv[1]); T = int(sys.argv[2]); K = int(sys.argv[3]); NMAX = int(sys.argv[4])
ENUM_MAX = 12
X = 2 * T + 1
MASK = (1 << K) - 1
f = {30: lambda a, b, c: a ^ (b | c), 190: lambda a, b, c: (a ^ b) | c}[RULE]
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



def gf2_rank(vecs):
    rows = [int("".join(map(str, v)), 2) for v in vecs if any(v)]
    r = 0
    while rows:
        p = max(rows); rows.remove(p)
        if p == 0: continue
        r += 1; hb = p.bit_length() - 1
        rows = [x ^ p if x >> hb & 1 else x for x in rows]
    return r


def schur_filtration(N):
    """Kernel basis of H_N(c), Schur exponents, and the exponent filtration as lists of 0/1 vectors."""
    H = [[c_v[i + j] for j in range(N)] for i in range(N)]
    H0 = [[c_v[i + j] & 1 for j in range(N)] for i in range(N)]
    ker, piv = gf2_kernel_and_pivots(H0)
    d = len(ker)
    if d == 0: return ker, [], {}
    cols = [[1 if i == p else 0 for i in range(N)] for p in piv] + ker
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
    exps = [K if e is None else e for e in exps]
    dirs = []
    for i in range(d):
        coeff = [V[t][i] & 1 for t in range(d)]
        nv = [0] * N
        for t in range(d):
            if coeff[t]: nv = [a ^ b for a, b in zip(nv, ker[t])]
        assert any(nv)
        dirs.append(nv)
    assert gf2_rank(dirs) == d
    levels = sorted(set(exps))
    filt = {e: [dirs[i] for i in range(d) if exps[i] >= e] for e in levels}
    return ker, exps, filt


def in_span(vecs, w):
    return gf2_rank(vecs + [w]) == gf2_rank(vecs)


def exponent_of(filt, n):
    return max((e for e, vs in filt.items() if in_span(vs, n)), default=0)


def trailing_zeros(n):
    a = 0
    for x in reversed(n):
        if x: break
        a += 1
    return a


orders = list(range(1, NMAX + 1))
data = {N: schur_filtration(N) for N in orders}
results = []
for N in orders:
    ker, exps, filt = data[N]
    d = len(ker)
    out = dict(N=N, rank=N - d, nullity=d, exponents=sorted(exps))
    if d == 0:
        results.append(out); print(json.dumps(out), flush=True); continue
    # joint filtration dim(F_e cap A_a): A_a is cut out by the last a coordinates
    joint = {}
    for e, vs in filt.items():
        row = []
        for a in range(0, N + 1):
            # vectors of span(vs) with last a coordinates zero: dim = dim span - rank of the last-a projection
            proj = [v[N - a:] for v in vs] if a else []
            row.append(len(vs) - (gf2_rank(proj) if a else 0))
            if row[-1] == 0: break
        joint[e] = row
    out["joint_dim"] = {str(e): row for e, row in joint.items()}
    # per exponent level: the ages every direction of that level has at least, and the oldest direction in it
    out["age_min_by_level"] = {str(e): max(a for a, dim in enumerate(row) if dim == len(filt[e])) for e, row in joint.items()}
    out["age_max_by_level"] = {str(e): max(a for a, dim in enumerate(row) if dim > 0) for e, row in joint.items()}
    # survival into N + 1
    nxt = data.get(N + 1)
    if nxt is not None:
        ker1, exps1, filt1 = nxt
        pad = lambda n: n + [0]
        surv = {str(e): sum(1 for v in vs if in_span(ker1, pad(v))) for e, vs in filt.items()}
        out["survivors_dim_by_level"] = {str(e): gf2_rank([pad(v) for v in vs]) - gf2_rank([pad(v) for v in vs if not in_span(ker1, pad(v))]) if False else None for e, vs in filt.items()}
        # dim(pad(F_e) cap ker H_(N+1)) = dim F_e - rank of the new row N of H_(N+1) restricted to F_e
        newrow = [c_v[N + j] & 1 for j in range(N)]
        out["survivors_dim_by_level"] = {str(e): len(vs) - gf2_rank([[sum(a & b for a, b in zip(v, newrow)) % 2] for v in vs]) for e, vs in filt.items()}
        del surv
    if d <= ENUM_MAX:
        vecs = []
        for m in range(1, 1 << d):
            n = [0] * N
            for t in range(d):
                if m >> t & 1: n = [a ^ b for a, b in zip(n, ker[t])]
            e = exponent_of(filt, n); a = trailing_zeros(n)
            # multiplicity of the root z = 1 in the direction's polynomial sum n_i z^i
            p = sum(b << i for i, b in enumerate(n)); u1 = 0
            while p and not bin(p).count("1") & 1:
                q = 0; carry = 0  # synthetic division by 1 + z: q_i = p_0 + ... + p_i
                for i in range(p.bit_length() - 1):
                    carry ^= p >> i & 1; q |= carry << i
                p = q; u1 += 1
            rec = dict(support=[i for i in range(N) if n[i]], age=a, exponent=e, ord_one=u1)
            if nxt is not None:
                ker1, exps1, filt1 = nxt
                p = n + [0]
                rec["survives"] = in_span(ker1, p)
                rec["exponent_next"] = exponent_of(filt1, p) if rec["survives"] else None
            vecs.append(rec)
        out["directions"] = vecs
        out["max_exponent_by_age"] = {}
        for rec in vecs:
            k = str(rec["age"])
            out["max_exponent_by_age"][k] = max(out["max_exponent_by_age"].get(k, 0), rec["exponent"])
    results.append(out)
    print(json.dumps({k: v for k, v in out.items() if k != "directions"}), flush=True)
# lineages: every enumerated kernel vector followed from its age-0 order until it leaves the kernel
R = {r["N"]: r for r in results}
lineages = []
for N in orders:
    for v in R[N].get("directions", []):
        if v["age"]: continue
        traj = [v["exponent"]]; supp = v["support"]; n = N; cur = v; truncated = False
        while cur["survives"]:
            n += 1
            nxt = next((x for x in R.get(n, {}).get("directions", []) if x["support"] == supp and x["age"] == n - N), None)
            if nxt is None: truncated = True; break
            traj.append(nxt["exponent"]); cur = nxt
        lineages.append(dict(born=N, support=supp, exponents=traj, dies_after=n if not truncated else None, life=len(traj)))
print(json.dumps(dict(lineages=[(l["born"], l["exponents"], l["dies_after"]) for l in lineages])), flush=True)
json.dump(dict(rule=RULE, T=T, K=K, NMAX=NMAX, enum_max=ENUM_MAX, results=results, lineages=lineages),
          open(f"kernel_persistence_probe_{RULE}_T{T}.json", "w"), indent=1)
