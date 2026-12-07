"""The source-basis congruence lifted to the marked Hankel matrix, and the Hasse expansion of the marked moments.

With v = u + 1, Lambda_v(Y^n) = c_n(v) the marked centre and m_n(v) = Lambda_v(q_n(Y + 1)), the same unit
triangular basis change and one elimination give L(v) H_(N+1)(v) L(v)^T = diag(1, S_N(v)) over GF(2)[v],
S_N(v)(i, j) = m_(i+j) + m_|i-j| + m_i m_j, so the Smith exponents of H_(N+1)(v) are those of S_N(v) plus one
zero and det S_N(v) = D_(N+1)(u). For the moments, with w the diagram's time variable, Q B = 1 + w P defining
the source field P (eta_t(j) = s_(t+1)(j) + s_t(j-1) + s_t(j) + s_t(j+1); the adjacent-11 field for Rule 30)
and Phi(x^j w^t) = z^(t+|j|) / D^t, D = 1 + z + z^2, the marked moment series is
    M(v, z) = 1 + Phi((1 + w P) / (1 + v w P)) = u * sum_(k>=0) v^k T_(k+1),   T_k = Phi(w^k P^k),
so the k-th Hasse coefficient of M / u is the (k+1)-fold product of the source field under the geometric
weight, with neither the diagram B nor the free propagator present. Both are checked here as exact
polynomial identities for every rule with linear part a + b + c, and the Schur-complement probe of
kernel_hasse_probe.py is rerun on S_N(v) at the orders carrying the deep factors.
Usage: marked_source_basis_check.py T [N ...]; writes marked_source_basis_check.json."""
import json, sys
import numpy as np
from scipy.signal import fftconvolve

T = int(sys.argv[1]) if len(sys.argv) > 1 else 128
ORDERS = [int(a) for a in sys.argv[2:]] or [11, 23, 56, 57]
U = T // 2 + 2; X = 2 * T + 1
K = 2 * U  # exact: every polynomial in v here has degree below U
MASK = (1 << K) - 1
NMAX = (T - 1) // 2
RULES = {30: lambda a, b, c: a ^ (b | c), 190: lambda a, b, c: (a ^ b) | c,
         158: lambda a, b, c: a ^ b ^ c ^ (b & c) ^ (a & b & c), 150: lambda a, b, c: a ^ b ^ c}


def mul(a, b):
    full = np.rint(fftconvolve(a.astype(np.float64), b.astype(np.float64))).astype(np.int64) & 1
    return full[T:T + X, :U].astype(np.uint8)


def mul_xt(a, b):
    """Product of (x, time) arrays, time truncated to T."""
    full = np.rint(fftconvolve(a.astype(np.float64), b.astype(np.float64))).astype(np.int64) & 1
    return full[T:T + X, :T + 1].astype(np.uint8)


def inv_series(M):
    one = np.zeros((X, U), np.uint8); one[T, 0] = 1
    out = [one]
    for n in range(1, T + 1):
        acc = np.zeros((X, U), np.uint8)
        for k in range(1, n + 1): acc ^= mul(M[k], out[n - k])
        out.append(acc)
    return out


def pmul(a, b):
    r = 0
    while b:
        if b & 1: r ^= a
        a <<= 1; b >>= 1
    return r


def to_v(p):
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


def shift1(p):
    """p(Y + 1)."""
    return to_v(p)


def q_polys(n):
    q = [0, 2]
    while len(q) <= n: q.append((q[-1] << 1) ^ q[-2])
    return q


def val(a):
    return (a & -a).bit_length() - 1 if a else None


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
    A = [r[:] for r in A]; N = len(A)
    V = [[1 if i == j else 0 for j in range(N)] for i in range(N)] if track else None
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


def polymat(entries, N):
    """N x N matrix whose (i, j) entry is entries(i, j), an int polynomial in v."""
    return [[entries(i, j) for j in range(N)] for i in range(N)]


def pmatmul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    out = [[0] * m for _ in range(n)]
    for i in range(n):
        Ai = A[i]
        for t in range(k):
            a = Ai[t]
            if a:
                Bt = B[t]
                for j in range(m):
                    if Bt[j]: out[i][j] ^= pmul(a, Bt[j])
    return out


def schur_probe(Hpoly, hasse, N, label):
    """kernel_hasse_probe.py's probe on an arbitrary N x N polynomial matrix with Hasse components hasse[k]."""
    H = [[Hpoly[i][j] for j in range(N)] for i in range(N)]
    H0 = [[H[i][j] & 1 for j in range(N)] for i in range(N)]
    ker, piv = gf2_kernel_and_pivots(H0)
    d = len(ker)
    out = dict(matrix=label, N=N, rank=N - d, nullity=d, exponents_full=sorted(e for e in smith(H) if e))
    if d == 0: return out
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
    A = [G[i][:r] + [1 if i == j else 0 for j in range(r)] for i in range(r)]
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
    coeff = [V[i][top] & 1 for i in range(d)]
    n_deep = [0] * N
    for i in range(d):
        if coeff[i]: n_deep = [a ^ b for a, b in zip(n_deep, ker[i])]
    assert all(sum(H0[i][j] & n_deep[j] for j in range(N)) % 2 == 0 for i in range(N))
    out["deep_exponent"] = exps[top]
    out["deep_direction"] = "".join(map(str, n_deep))
    Hk = [[[int(hasse[k][i][j]) for j in range(N)] for i in range(N)] for k in range(len(hasse))]
    def img(k, nv): return [sum(Hk[k][i][j] & nv[j] for j in range(N)) % 2 for i in range(N)]
    def quad(k, nv): return sum(nv[i] & img(k, nv)[i] for i in range(N)) % 2
    def firsts(nv):
        return dict(direct_first_k=next((k for k in range(len(Hk)) if quad(k, nv)), None),
                    vector_first_k=next((k for k in range(len(Hk)) if any(img(k, nv))), None),
                    outside_image_first_k=next((k for k in range(len(Hk)) if not in_image(H0, img(k, nv))), None))
    out.update(firsts(n_deep))
    others = []
    for i in range(d):
        if i == top: continue
        cf = [V[t][i] & 1 for t in range(d)]
        nv = [0] * N
        for t in range(d):
            if cf[t]: nv = [a ^ b for a, b in zip(nv, ker[t])]
        if not any(nv): continue
        others.append(dict(exponent=exps[i], direction="".join(map(str, nv)), **firsts(nv)))
    out["other_directions"] = others
    return out


def phi_table(P, kmax):
    """T_k = Phi(w^k P^k) for k = 0..kmax as int polynomials in z mod z^(T+1)."""
    zmask = (1 << (T + 1)) - 1
    Dinv = [1]
    for n in range(1, T + 1): Dinv.append(Dinv[n - 1] ^ (Dinv[n - 2] if n >= 2 else 0))
    Dinv_p = sum(b << i for i, b in enumerate(Dinv))
    Dpow = [1]
    for s in range(1, T + 2): Dpow.append(pmul(Dpow[-1], Dinv_p) & zmask)
    out = []; Pk = np.zeros((X, T + 1), np.uint8); Pk[T, 0] = 1
    for k in range(kmax + 1):
        acc = 0
        for jx, t in zip(*np.nonzero(Pk)):
            s = int(t) + k + abs(int(jx) - T)
            if s <= T: acc ^= (Dpow[int(t) + k] << s) & zmask
        out.append(acc)
        Pk = mul_xt(Pk, P)
    return out


result = dict(T=T, NMAX=NMAX, rules={})
for rule, f in RULES.items():
    x = {0: 1}; rows = []
    for n in range(T + 1):
        rows.append(dict(x)); lo, hi = min(x) - 1, max(x) + 1
        x = {j: 1 for j in range(lo, hi + 1) if f(x.get(j - 1, 0), x.get(j, 0), x.get(j + 1, 0))}
    centre = [rows[n].get(0, 0) for n in range(T + 1)]
    B = []
    for n in range(T + 1):
        a = np.zeros((X, U), np.uint8)
        for j in rows[n]: a[j + T, 0] = 1
        B.append(a)
    Binv = inv_series(B)
    Q = [np.zeros((X, U), np.uint8) for _ in range(T + 1)]; Q[0][T, 0] = 1
    for d_ in (-1, 0, 1): Q[1][T + d_, 0] = 1
    E = [Binv[n] ^ Q[n] for n in range(T + 1)]
    Mz = []
    for n in range(T + 1):
        m = Q[n].copy(); m[:, 1:] ^= E[n][:, :-1]; Mz.append(m)
    Gu = inv_series(Mz)
    c_u = [int(sum(int(Gu[n][T, b]) << b for b in range(U))) for n in range(T + 1)]
    assert [bin(p).count("1") & 1 for p in c_u] == centre and max(p.bit_length() for p in c_u) < U
    c_v = [to_v(p) for p in c_u]
    # the source field eta from the rows, and the identity Q B = 1 + w P checked on the diagram
    P = np.zeros((X, T + 1), np.uint8)
    for t in range(T):
        cur, nxt = rows[t], rows[t + 1]
        for j in range(min(cur) - 2, max(cur) + 3):
            if nxt.get(j, 0) ^ cur.get(j - 1, 0) ^ cur.get(j, 0) ^ cur.get(j + 1, 0): P[j + T, t] = 1
    QB = [B[n] ^ (mul(Q[1], B[n - 1]) if n else 0) for n in range(T + 1)]
    assert QB[0][T, 0] == 1 and QB[0].sum() == 1
    assert all((QB[n + 1][:, 0] == P[:, n]).all() for n in range(T)), "Q B = 1 + w P"
    # marked moments and the marked congruence at the top order (its leading blocks are every smaller order)
    q = q_polys(2 * NMAX)
    def lam(p):
        s = 0; n = 0
        while p:
            if p & 1: s ^= c_v[n]
            p >>= 1; n += 1
        return s
    m = [0] + [lam(shift1(q[n])) for n in range(1, 2 * NMAX + 1)]
    N = NMAX
    H = polymat(lambda i, j: c_v[i + j], N + 1)
    Pm = [[1] + [0] * N] + [[shift1(q[n]) >> k & 1 for k in range(N + 1)] for n in range(1, N + 1)]
    Em = [[1 if i == j else 0 for j in range(N + 1)] for i in range(N + 1)]
    for i in range(1, N + 1): Em[i][0] = m[i]
    L = pmatmul(Em, Pm)
    G = pmatmul(pmatmul(L, H), [list(r) for r in zip(*L)])
    S = polymat(lambda i, j: m[i + j + 2] ^ m[abs(i - j)] ^ pmul(m[i + 1], m[j + 1]), N)
    target = [[1] + [0] * N] + [[0] + S[i] for i in range(N)]
    assert G == target, rule
    # Smith exponents at every order: S_N(v) against H_(N+1)(v), and det S_N(v) against the marked determinant
    smith_ok = True; profile = []
    for n in range(1, NMAX + 1):
        eH = smith([row[:n + 1] for row in H[:n + 1]]); eS = smith([row[:n] for row in S[:n]])
        eH = sorted(eH, key=lambda e: (e is None, e)); eS = sorted(eS, key=lambda e: (e is None, e))
        smith_ok &= eH == [0] + eS
        profile.append(dict(N=n, exponents_S=eS))
    assert smith_ok, rule
    # Hasse expansion of the marked moments: M(v, z) = u sum_k v^k T_(k+1)
    Tk = phi_table(P, U)
    orders = [val(t) for t in Tk]
    rhs = [0] * (T + 1)
    for k in range(U):
        for n in range(T + 1):
            if Tk[k + 1] >> n & 1: rhs[n] ^= (1 << k) ^ (1 << (k + 1))
    lhs = m + [0] * (T + 1 - len(m))
    hasse_ok = all(lhs[n] == rhs[n] for n in range(2 * NMAX + 1))
    assert hasse_ok, (rule, [(n, bin(lhs[n]), bin(rhs[n])) for n in range(2 * NMAX + 1) if lhs[n] != rhs[n]][:5])
    vdeg = [p.bit_length() - 1 for p in m]
    assert all(vdeg[n] <= n // 2 for n in range(2, len(m)) if m[n]), vdeg
    info = dict(congruence_order=N, smith_orders=NMAX, hasse_identity_to=2 * NMAX, T_k_orders=orders[:12],
                moments_u1=[p & 1 for p in m[:33]], moment_v_degree=vdeg[:33], profile=profile)
    if rule in (30, 190):
        hasse = []
        for k in range(U):
            hasse.append([[m[i + j + 2] >> k & 1 ^ m[abs(i - j)] >> k & 1 ^ ((pmul(m[i + 1], m[j + 1]) >> k) & 1)
                           for j in range(N)] for i in range(N)])
        hasse_H = [[[c_v[i + j] >> k & 1 for j in range(N + 1)] for i in range(N + 1)] for k in range(U)]
        probes = []
        for n in ORDERS:
            if n > NMAX: continue
            pS = schur_probe([row[:n] for row in S[:n]], [[row[:n] for row in hk[:n]] for hk in hasse], n, "S_N")
            pH = schur_probe([row[:n + 1] for row in H[:n + 1]], [[row[:n + 1] for row in hk[:n + 1]] for hk in hasse_H], n + 1, "H_(N+1)")
            assert pS["exponents_full"] == pH["exponents_full"]
            probes.append(dict(S=pS, H=pH))
            print(json.dumps(dict(rule=rule, S=pS, H={k: pH[k] for k in pH if k != "other_directions"})), flush=True)
        info["schur_probes"] = probes
    result["rules"][rule] = info
    print(rule, "congruence at order", N, "smith to", NMAX, "hasse identity to", 2 * NMAX, "T_k orders", orders[:8],
          "m(1)", info["moments_u1"][:12], flush=True)

json.dump(result, open("marked_source_basis_check.json", "w"), indent=1)
