"""Referee check of section 2.4: the certificates A[4..17] recomputed from scratch.

Independent of ones_separation.py: columns are rebuilt from the document's
recurrence, Phi is composed as a 4-cell permutation from CONE rows (not from
the affine model), the membership f_c(m) is read off the raw cells of column q,
and the claimed period L is tested numerically on a second full period in
addition to the anti-periodicity check on m < L.  For a <= ENDPOINT_A every
f_c(m), m < L + 2^a, is also compared with psi_kernel.Endpoint driven on the
actual word 1^m A[a]; for larger a a random sample of m <= 3000 is compared.
Exit 0 iff every check passes.

usage: check_certificates.py [AMAX=17] [ENDPOINT_A=9]
"""
from __future__ import annotations

import random
import sys
import time

P1 = "experiments/rule30/p1-period2-invariant"
sys.path.insert(0, P1)
from psi_kernel import CONE, Endpoint  # noqa: E402

AMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 17
ENDPOINT_A = int(sys.argv[2]) if len(sys.argv) > 2 else 9
AMIN = int(sys.argv[3]) if len(sys.argv) > 3 else 4
ENDPOINT_MCAP = 3000  # Endpoint is O(m^2) per prefix; sampled m above this are dropped
random.seed(916)
fails = 0

A = {
    4: "2112", 5: "21112", 6: "212112", 7: "2111112", 8: "21111112", 9: "211111112",
    10: "2211111112", 11: "21111121112", 12: "221111111112", 13: "2111112111112",
    14: "21211111111112", 15: "211121111111112", 16: "2111211111111112",
    17: "22111111211111112",
}
DOC = {  # (P, Phi, L) as the document's table 2.4 states them
    4: (32, (0, 0, 1), 32), 5: (64, (1, 0, 0), 64), 6: (128, (1, 0, 0), 128),
    7: (256, (1, 0, 1), 256), 8: (512, (0, 0, 1), 512), 9: (1024, (0, 0, 1), 1024),
    10: (2048, (1, 0, 0), 2048), 11: (4096, (1, 0, 1), 4096), 12: (8192, (1, 0, 0), 8192),
    13: (8192, (1, 1, 0), 16384), 14: (16384, (1, 1, 0), 32768), 15: (65536, (0, 0, 1), 65536),
    16: (131072, (0, 0, 1), 131072), 17: (262144, (1, 0, 0), 262144),
}


def rep(ok, msg):
    global fails
    print(("PASS " if ok else "FAIL ") + msg, flush=True)
    fails += 0 if ok else 1


def in_L1(e, last, c):
    n = e.length
    for s in (1, 2):
        _, nd = e.peek(s)
        if nd[n] == c:
            return 0 if (s == 1 and last == 1) else 1
    return 0


def hF(x):
    return x >> 1, (1 + (x >> 1) + (x & 1)) % 2


def affine_of_perm(p):
    """(alpha, beta, gamma) with p(h,F) = (h+alpha, F+beta h+gamma); asserts p is affine of that shape."""
    h0, F0 = hF(p[1])          # image of (0,0)
    alpha, gamma = h0, F0
    h1, F1 = hF(p[3])          # image of (1,1)
    beta = (F1 + 1 + gamma) % 2
    for x in range(4):
        h, F = hF(x)
        hh, FF = hF(p[x])
        assert (hh, FF) == ((h + alpha) % 2, (F + beta * h + gamma) % 2), (p, x)
    return (alpha, beta, gamma)


def perm_order(p):
    q, n = p, 1
    while q != (0, 1, 2, 3):
        q = tuple(p[q[x]] for x in range(4))
        n += 1
    return n


def build_columns(v, E):
    """cols[j][e + j + 1] = U(j, e) for e in [-j-1, E); cols[-1] is U(-1, .) at offset 0."""
    base = [1 + (e & 1) for e in range(E)]
    cols = []
    prev, poff = base, 0
    for j, sym in enumerate(v):
        off = j + 1
        col = [0] * (E + off)
        col[0], col[1] = sym, sym ^ 3
        c = col
        p = prev
        for e in range(-j, E - 1):
            c[e + off + 1] = CONE[p[e + poff]][c[e + off]]
        cols.append(col)
        prev, poff = col, off
    return base, cols


def memberships(v, cols, E, MM):
    """f_c(m), m < MM, from the raw cells of column q built on s in {1,2}."""
    q = len(v)
    prev, poff = cols[-1], q
    off = q + 1
    last = v[-1]
    f = {2: [0] * MM, 3: [0] * MM}
    for s in (1, 2):
        col = [0] * (E + off)
        col[0], col[1] = s, s ^ 3
        for e in range(-q, E - 1):
            col[e + off + 1] = CONE[prev[e + poff]][col[e + off]]
        for m in range(MM):
            cut = col[2 * m + q + off]
            if cut in (2, 3):
                f[cut][m] = 0 if (s == 1 and last == 1) else 1
    return f


def min_period(seq):
    n = len(seq)
    for p in range(1, n):
        if all(seq[i] == seq[i + p] for i in range(n - p)):
            return p
    return None


for a in range(AMIN, AMAX + 1):
    t0 = time.time()
    v = [int(ch) for ch in A[a]]
    q = len(v)
    rep(q == a, f"a={a}: |A[a]| = {q} == a")
    E = 2 ** (a + 4) + 64
    base, cols = build_columns(v, E)
    # tower period: least even P with tower(P) == tower(0)
    P = None
    for cand in range(2, E - 2, 2):
        if all(cols[j][cand + j + 1] == cols[j][j + 1] for j in range(q)):
            P = cand
            break
    rep(P is not None, f"a={a}: tower period found P={P}")
    if P is None:
        continue
    # consistency of the periodicity lemma over a second period, every column
    lemma_ok = all(cols[j][e + P + j + 1] == cols[j][e + j + 1] for j in range(q) for e in range(0, P))
    rep(lemma_ok, f"a={a}: tower(e+P) == tower(e) for all e in [0, P), all columns")
    # is P minimal among even periods? (any smaller even period would have been found first)
    # Phi as a permutation over [0, P) of column q-1
    top = cols[-1]
    off = q
    phi = (0, 1, 2, 3)
    for e in range(P):
        row = CONE[top[e + off]]
        phi = tuple(row[phi[x]] for x in range(4))
    phi_aff = affine_of_perm(phi)
    ordp = perm_order(phi)
    L = (P // 2) * ordp
    dP, dPhi, dL = DOC[a]
    rep((P, phi_aff, L) == (dP, dPhi, dL), f"a={a}: (P, Phi, L) = ({P}, {phi_aff}, {L}) vs document ({dP}, {dPhi}, {dL}); ord(Phi)={ordp}")
    AA = 2 ** a
    MM = 2 * L + AA + 1
    f = memberships(v, cols, E, MM)
    anti = all(f[c][m] != f[c][m + AA] for c in (2, 3) for m in range(L))
    rep(anti, f"a={a}: f_c(m + 2^{a}) != f_c(m) for all m < L={L}, both c")
    per = all(f[c][m] == f[c][m + L] for c in (2, 3) for m in range(L + AA))
    rep(per, f"a={a}: f_c(m + L) == f_c(m) for all m < L + 2^a (numerical consistency of the period lemma)")
    comp = all(f[2][m] != f[3][m] for m in range(MM))
    rep(comp, f"a={a}: f_3 = 1 - f_2 on m < {MM}")
    mp = {c: min_period(f[c][: 2 * L]) for c in (2, 3)}
    rep(mp[2] == 2 * AA and mp[3] == 2 * AA, f"a={a}: minimal period of f_c on [0, 2L) is {mp} (expected 2^(a+1) = {2 * AA} from anti-periodicity)")
    rep(L % (2 * AA) == 0, f"a={a}: 2^(a+1) divides the certified period L")
    print(f"      a={a}: f_2 first 40 = {''.join(map(str, f[2][:40]))}, ones density {sum(f[2][:L]) / L:.4f}; t={time.time() - t0:.1f}s")
    # Endpoint cross-check on the actual words 1^m A[a]
    t1 = time.time()
    if a <= ENDPOINT_A:
        ms = list(range(0, L + AA))
    else:
        ms = sorted(set([0, 1, 2, 3, L - 1, L, L + 1] + [random.randint(0, 3000) for _ in range(24)]))
        ms = [m for m in ms if m < MM and m <= ENDPOINT_MCAP]
    e = Endpoint()
    built = 0
    bad = None
    ncheck = 0
    for m in ms:
        while built < m:
            e.append(1)
            built += 1
        ee = e.clone()
        for s in v:
            ee.append(s)
        for c in (2, 3):
            ncheck += 1
            if in_L1(ee, v[-1], c) != f[c][m]:
                bad = (m, c, in_L1(ee, v[-1], c), f[c][m])
                break
        if bad:
            break
    rep(bad is None, f"a={a}: Endpoint on 1^m A[a] agrees with triangle f_c on {ncheck} (m, c), m in {'all of [0, L + 2^a)' if a <= ENDPOINT_A else 'sample ' + str(ms)}; first failure {bad}; t={time.time() - t1:.1f}s")

print(f"check_certificates: {fails} failures")
sys.exit(1 if fails else 0)
