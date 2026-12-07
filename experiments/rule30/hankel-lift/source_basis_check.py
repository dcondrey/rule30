"""Independent check of the physical source basis (external note, 2026-10-04).

With q_0 = 0, q_1 = Y, q_(n+1) = Y q_n + q_(n-1) (so q_n(x + 1/x) = x^n + x^-n and q_i q_j = q_(i+j) + q_|i-j|),
Lambda(Y^n) = c_n the moment functional of the centre column, m_0 = 0 and m_n = Lambda(q_n(Y + 1)) for
n >= 1, the source matrix S_N(i, j) = m_(i+j) + m_|i-j| + m_i m_j (1 <= i, j <= N) satisfies
H_(N+1)(c) ~ diag(1, S_N) over GF(2), so rank H_(N+1) = 1 + rank S_N and det H_(N+1) = det S_N. Checked
here for every rule with linear part a + b + c by an explicit congruence (the unit lower-triangular basis
change followed by the row-1 elimination) rather than by comparing ranks. The moments come a second way
from the actual source eta_t(j) = s_(t+1)(j) + s_t(j-1) + s_t(j) + s_t(j+1) (the adjacent-11 field for
Rule 30): M(z) = sum_(t, j) eta_t(j) z^(t+|j|+1) / (1 + z + z^2)^(t+1). Also checked: the Rule 30 row at
every t >= 2 reads 110 inward from the left edge and (1, t mod 2, t mod 2) from the right, the Rule 158 rows
are (1110)^k 1 and 111 (0011)^k, and every Rule-30-then-Rule-150 hybrid centre tested is aperiodic over its
horizon (the all-time claims rest on the note's written proofs). Usage: source_basis_check.py [T]; writes
source_basis_check.json."""
import json, sys

T = int(sys.argv[1]) if len(sys.argv) > 1 else 128
RULES = {30: lambda a, b, c: a ^ (b | c), 190: lambda a, b, c: (a ^ b) | c,
         158: lambda a, b, c: (a ^ b ^ c ^ (b & c) ^ (a & b & c)), 150: lambda a, b, c: a ^ b ^ c}


def rows_of(f, T, seed=None):
    x = dict(seed) if seed else {0: 1}; out = []
    for _ in range(T + 1):
        out.append(dict(x)); lo, hi = min(x) - 1, max(x) + 1
        x = {j: 1 for j in range(lo, hi + 1) if f(x.get(j - 1, 0), x.get(j, 0), x.get(j + 1, 0))}
    return out


# polynomials over GF(2) packed in ints
def pmul(a, b):
    r = 0
    while b:
        if b & 1: r ^= a
        a <<= 1; b >>= 1
    return r


def shift1(p):
    """p(Y + 1)."""
    out = 0; n = 0
    while p:
        if p & 1:
            sub = n
            while True:
                out ^= 1 << sub
                if sub == 0: break
                sub = (sub - 1) & n
        p >>= 1; n += 1
    return out


def q_polys(n):
    q = [0, 2]
    while len(q) <= n: q.append((q[-1] << 1) ^ q[-2])
    return q


def moment(p, c):
    s = 0; n = 0
    while p:
        if p & 1: s ^= c[n]
        p >>= 1; n += 1
    return s


def rank2(M):
    M = [int("".join(map(str, r)), 2) for r in M]; r = 0
    while M:
        p = max(M); M.remove(p)
        if not p: continue
        r += 1; hb = p.bit_length() - 1
        M = [x ^ p if x >> hb & 1 else x for x in M]
    return r


def matmul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    return [[sum(A[i][t] & B[t][j] for t in range(k)) & 1 for j in range(m)] for i in range(n)]


def congruence(c, N):
    """Explicit L with L H_(N+1) L^T = diag(1, S_N); returns (holds, S_N)."""
    H = [[c[i + j] for j in range(N + 1)] for i in range(N + 1)]
    q = q_polys(2 * N); m = [0] + [moment(shift1(q[n]), c) for n in range(1, 2 * N + 1)]
    # basis row n = coefficients of q_n(Y + 1) (row 0 = 1), unit lower triangular
    P = [[1] + [0] * N] + [[shift1(q[n]) >> k & 1 for k in range(N + 1)] for n in range(1, N + 1)]
    E = [[1 if i == j else 0 for j in range(N + 1)] for i in range(N + 1)]
    for i in range(1, N + 1): E[i][0] = m[i]
    L = matmul(E, P)
    G = matmul(matmul(L, H), [list(r) for r in zip(*L)])
    S = [[m[i + j] ^ m[abs(i - j)] ^ (m[i] & m[j]) for j in range(1, N + 1)] for i in range(1, N + 1)]
    target = [[1] + [0] * N] + [[0] + S[i] for i in range(N)]
    return G == target, S, m


def source_moments(rows, nmax):
    """m_n from the actual source field via M(z) = sum eta_t(j) z^(t+|j|+1) / D^(t+1), D = 1 + z + z^2."""
    D = 0b111
    Dinv = [1]  # 1/D as a series mod z^(nmax+1)
    for n in range(1, nmax + 1):
        s = Dinv[n - 1] ^ (Dinv[n - 2] if n >= 2 else 0)
        Dinv.append(s)
    Dinv_p = sum(b << i for i, b in enumerate(Dinv))
    mask = (1 << (nmax + 1)) - 1
    M = 0; powD = Dinv_p
    for t in range(len(rows) - 1):
        if t + 1 > nmax: break
        cur, nxt = rows[t], rows[t + 1]
        lo, hi = min(cur) - 1, max(cur) + 1
        for j in range(lo, hi + 1):
            eta = nxt.get(j, 0) ^ cur.get(j - 1, 0) ^ cur.get(j, 0) ^ cur.get(j + 1, 0)
            if eta and t + abs(j) + 1 <= nmax:
                M ^= (powD << (t + abs(j) + 1)) & mask
        powD = pmul(powD, Dinv_p) & mask
    return [M >> n & 1 for n in range(nmax + 1)]


def is_eventually_periodic(seq, max_period, max_pre):
    for pre in range(max_pre):
        for p in range(1, max_period + 1):
            if all(seq[i] == seq[i + p] for i in range(pre, len(seq) - p)): return True
    return False


out = dict(T=T, rules={})
for rule, f in RULES.items():
    rows = rows_of(f, T)
    c = [r.get(0, 0) for r in rows]
    NMAX = (T - 1) // 2
    ranksH, ranksS, cong_ok = [], [], True
    m = None
    for N in range(0, NMAX + 1):
        ok, S, m = congruence(c, N)
        cong_ok &= ok
        ranksH.append(rank2([[c[i + j] for j in range(N + 1)] for i in range(N + 1)]))
        ranksS.append(rank2(S) if N else 0)
    assert cong_ok and all(h == 1 + s for h, s in zip(ranksH, ranksS))
    ms = source_moments(rows, 2 * NMAX)
    assert ms[:len(m)] == m, (rule, ms[:12], m[:12])
    out["rules"][rule] = dict(congruence_orders=NMAX, moments=m[:33], source_moments_agree_to=2 * NMAX,
                              rank_H=ranksH, rank_S=ranksS)
    print(rule, "congruence to order", NMAX, "ranks H", ranksH[:12], "S", ranksS[:12], flush=True)

# edge identities and the hybrid shutdown
rows30 = rows_of(RULES[30], T)
edges = all(([rows30[t].get(min(rows30[t]) + k, 0) for k in range(3)] == [1, 1, 0] and
             [rows30[t].get(max(rows30[t]) - k, 0) for k in range(3)] == [1, t % 2, t % 2]) for t in range(2, T + 1))
asym = all(any(rows30[t].get(j, 0) != rows30[t].get(-j, 0) for j in range(1, max(rows30[t]) + 2)) for t in range(2, T + 1))
rows158 = rows_of(RULES[158], T)
def word158(t):
    k = t // 2
    return "1110" * k + "1" if t % 2 == 0 else "111" + "0011" * k
r158 = all("".join(str(rows158[t].get(j, 0)) for j in range(min(rows158[t]), max(rows158[t]) + 1)) == word158(t) for t in range(T + 1))
centre158 = [r.get(0, 0) for r in rows158]
hyb = {}
for rule in (30, 158):
    hyb[rule] = {}
    for sw in (2, 3, 4, 8, 16, 32):
        start = rows_of(RULES[rule], sw)[sw]
        tail = [r.get(0, 0) for r in rows_of(RULES[150], 4 * T, seed=start)]
        hyb[rule][sw] = dict(periodic_within=is_eventually_periodic(tail, 64, 64), tail_len=len(tail))
out.update(rule30_edge_identities=edges, rule30_rows_asymmetric_from_t2=asym, rule158_rows_match=r158,
           rule158_centre_1110=all(centre158[t] == int("1110"[t % 4]) for t in range(T + 1)), hybrid_centres=hyb)
print(json.dumps({k: v for k, v in out.items() if k != "rules"}))
assert edges and asym and r158 and not any(v["periodic_within"] for d in hyb.values() for v in d.values())
json.dump(out, open("source_basis_check.json", "w"), indent=1)
