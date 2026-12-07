"""Independent check of the excursion selection rule (external note, 2026-10-04).

Reduced monomial graph of the Koopman lift; an edge from a singleton to a multi-cell monomial carries a
formal marker u. c_n(u) = marked count of length-n returns {0} -> {0} over GF(2)[u]. Checks: c_n(1) is the
centre column; J = C(u,z)^(-1) = 1 + z + (terms with odd powers of u only); the marked leading Hankel
determinants D_N(u) for N <= 5; the Hankel reduction H_N(A) = beta^(N-1) H_(N-1)(B) on random series; and
that Rule 210 has no marked return at all. Monomials are bitmasks; K is computed by a Moebius transform.
Writes excursion_check.json."""
import json, sys, random
from itertools import permutations
import numpy as np

OFF = 40
RULE = {30: lambda a, b, c: a ^ (b | c), 210: lambda a, b, c: a ^ ((1 - b) & c)}
_cache = {}

def K(mask, rule):
    low = (mask & -mask).bit_length() - 1; canon = mask >> low
    key = (canon, rule)
    if key not in _cache:
        pos = [i for i in range(canon.bit_length()) if canon >> i & 1]      # positions relative to low
        n = pos[-1] + 3                                                     # variables: rel -1 .. max+1 -> index 0..n-1
        idx = np.arange(1 << n, dtype=np.int64); bit = lambda k: (idx >> k) & 1
        g = np.ones(1 << n, dtype=np.uint8)
        for p in pos:
            g &= RULE[rule](bit(p), bit(p + 1), bit(p + 2)).astype(np.uint8)
        g = g.reshape([2] * n)
        for k in range(n):
            sl1 = [slice(None)] * n; sl0 = [slice(None)] * n; sl1[n - 1 - k] = 1; sl0[n - 1 - k] = 0
            g[tuple(sl1)] ^= g[tuple(sl0)]
        _cache[key] = [int(v) for v in np.nonzero(g.reshape(-1))[0]]       # masks relative to (low - 1)
    return [(m << low) >> 1 for m in _cache[key]]

def marked_returns(rule, T):
    root = 1 << OFF; state = {root: 1}; out = []
    for n in range(T + 1):
        out.append(state.get(root, 0))
        if n == T: break
        new = {}
        for A, w in state.items():
            single = A & (A - 1) == 0
            for B in K(A, rule):
                ww = w << 1 if (single and B & (B - 1)) else w
                v = new.get(B, 0) ^ ww
                if v: new[B] = v
                else: new.pop(B, None)
        state = new
    return out, len(state)

def pmul(a, b):
    r = 0
    while b:
        if b & 1: r ^= a
        a <<= 1; b >>= 1
    return r

def pdet(M):
    n = len(M); tot = 0
    for perm in permutations(range(n)):
        t = 1
        for i in range(n): t = pmul(t, M[i][perm[i]])
        tot ^= t
    return tot

def pstr(p):
    return "0" if p == 0 else "+".join(("1" if i == 0 else "u" if i == 1 else f"u^{i}") for i in range(p.bit_length()) if p >> i & 1)

T = int(sys.argv[1]) if len(sys.argv) > 1 else 8
c, nstate = marked_returns(30, T)
centre = [bin(x).count("1") & 1 for x in c]
J = [1]
for n in range(1, T + 1):
    v = 0
    for k in range(1, n + 1): v ^= pmul(c[k], J[n - k])
    J.append(v)
even_bits = sum(1 << i for i in range(0, 64, 2))
J_ok = J[0] == 1 and J[1] == 1 and all((J[n] & even_bits) == 0 for n in range(2, T + 1))
D = {N: pstr(pdet([[c[i + j] for j in range(N)] for i in range(N)])) for N in range(1, T // 2 + 2)}
c210, _ = marked_returns(210, T)
# Hankel reduction on random GF(2) series with a0 = 1
rng = random.Random(4); red_ok = True
def det2(M):
    M = [r[:] for r in M]; n = len(M)
    for col in range(n):
        p = next((r for r in range(col, n) if M[r][col]), None)
        if p is None: return 0
        M[col], M[p] = M[p], M[col]
        for r in range(col + 1, n):
            if M[r][col]: M[r] = [x ^ y for x, y in zip(M[r], M[col])]
    return 1
for _ in range(300):
    L = 16; alpha, beta = rng.getrandbits(1), 1; Bs = [rng.getrandbits(1) for _ in range(L)]
    den = [1, alpha] + [beta & b for b in Bs]                      # 1 + alpha z + beta z^2 B
    A = [1]
    for n in range(1, L):
        A.append(sum(den[k] & A[n - k] for k in range(1, n + 1)) & 1)
    for N in range(2, 7):
        red_ok &= det2([[A[i + j] for j in range(N)] for i in range(N)]) == det2([[Bs[i + j] for j in range(N - 1)] for i in range(N - 1)])
out = dict(T=T, final_marked_monomials=nstate, c_marked=[pstr(x) for x in c], centre_from_marks=centre,
           J=[pstr(x) for x in J], J_only_odd_marker_powers=J_ok, D_marked=D,
           rule210_marked_returns=[pstr(x) for x in c210], hankel_reduction_random=red_ok)
print(json.dumps(out, indent=1)); json.dump(out, open("excursion_check.json", "w"), indent=1)
