"""Referee check of sections 2.2 and 2.3: the m-independent triangle U and the
affine-membership formulas, against psi_kernel.Endpoint directly.

The triangle here is a plain dict built from the three displayed recurrences of
the document (not the offset arrays of ones_separation.py).  Checks:

  R1  T[m+j][d] == U(j, d+m) cell by cell for every column of the Endpoint after
      1^m v_1..v_{j+1}, all v with |v| <= VMAX, m = 0..MMAX (document: m = 1..24,
      triangle-vs-oracle memberships only, never the cells).
  R2  cut(1^m v s) == U(q, 2m+q) for all four s.
  R3  affine model: CONE[x][y] == letter(x).(y).
  R4  f_c(m) == [F(Pi_m^{-1}(c)) = 0] (v ending 2) and == [Pi_m(1) = c] (v ending
      1), with Pi_m composed as a 4-cell permutation from CONE rows over the
      window [-q, 2m+q) of column q-1, against oracle membership.
  R5  f_3 == 1 - f_2 for v ending in 2.
  R6  criterion: f(m') != f(m) iff F' + beta(Pi_m)(h'+1) = 1, (h',F') = D^{-1}(2),
      on random (m, m', v), oracle on both sides.
Exit 0 iff every check passes.
"""
from __future__ import annotations

import random
import sys
from itertools import product

P1 = "experiments/rule30/p1-period2-invariant"
sys.path.insert(0, P1)
from psi_kernel import CONE, Endpoint  # noqa: E402

MMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 8
VMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 5
random.seed(20260916)
fails = 0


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


def U_triangle(v, emax):
    """dict U[(j, e)] from the document's three recurrences, j = -1..q-1, e <= emax."""
    U = {}
    for e in range(0, emax + 1):
        U[(-1, e)] = 1 + (e % 2)
    for j, sym in enumerate(v):
        U[(j, -j - 1)] = sym
        U[(j, -j)] = sym ^ 3
        for e in range(-j, emax):
            U[(j, e + 1)] = CONE[U[(j - 1, e)]][U[(j, e)]]
    return U


def column_q(U, q, s, emax):
    """Column q of U built from s, as a dict e -> cell."""
    col = {-q - 1: s, -q: s ^ 3}
    for e in range(-q, emax):
        col[e + 1] = CONE[U[(q - 1, e)]][col[e]]
    return col


# R1, R2
bad = None
cells = 0
cuts = 0
for m in range(0, MMAX + 1):
    for L in range(1, VMAX + 1):
        for v in product((1, 2), repeat=L):
            q = L
            emax = 2 * m + q + 1
            U = U_triangle(v, emax)
            e = Endpoint()
            for _ in range(m):
                e.append(1)
            for j in range(q):
                e.append(v[j])
                u = m + j
                # Endpoint after e_0..e_u holds T[u][d], -u-1 <= d <= u
                for d in range(-u - 1, u + 1):
                    t = e.column[-d] if d <= 0 else e.diagonal[d]
                    if t != U[(j, d + m)]:
                        bad = ("R1", m, v, j, d, t, U[(j, d + m)])
                        break
                    cells += 1
                if bad:
                    break
            if bad:
                break
            for s in range(4):
                col = column_q(U, q, s, 2 * m + q)
                cut = e.peek(s)[1][m + q]
                cuts += 1
                if cut != col[2 * m + q]:
                    bad = ("R2", m, v, s, cut, col[2 * m + q])
                    break
            if bad:
                break
        if bad:
            break
    if bad:
        break
rep(bad is None, f"R1/R2: T[m+j][d] == U(j, d+m) on {cells} cells and cut(1^m v s) == U(q, 2m+q) on {cuts} (m, v, s), m = 0..{MMAX}, |v| <= {VMAX}; first failure {bad}")


# R3 affine model, coordinates and letters as the document defines them
def hF(x):
    H, Lo = x >> 1, x & 1
    return H, (1 + H + Lo) % 2


def cell(h, F):
    return 2 * h + (1 + h + F) % 2


def letter(x):
    h, F = hF(x)
    return ((1 + (1 + h) * F) % 2, (h + F) % 2, 0)


def act(g, x):
    a, b, c = g
    h, F = hF(x)
    return cell((h + a) % 2, (F + b * h + c) % 2)


def comp(g1, g2):  # g1 then g2
    a1, b1, c1 = g1
    a2, b2, c2 = g2
    return ((a1 + a2) % 2, (b1 + b2) % 2, (c1 + c2 + a1 * b2) % 2)


rep(all(CONE[x][y] == act(letter(x), y) for x in range(4) for y in range(4)),
    f"R3: CONE[x][y] == letter(x).y for all 16; letters {[letter(x) for x in range(4)]}")
rep(all(cell(*hF(x)) == x for x in range(4)) and [hF(x) for x in range(4)] == [(0, 1), (0, 0), (1, 0), (1, 1)],
    "R3: coordinates 0->(0,1) 1->(0,0) 2->(1,0) 3->(1,1)")
# composition law against the actual permutations
ok = True
for x in range(4):
    for y in range(4):
        gx, gy = letter(x), letter(y)
        for z in range(4):
            ok &= act(comp(gx, gy), z) == act(gy, act(gx, z))
rep(ok, "R3: composition law (g1 then g2) matches permutation composition on all letter pairs")


# R4/R5/R6: Pi_m as a permutation from CONE rows, membership formulas, criterion
def perm_compose(p, q):  # p then q
    return tuple(q[p[x]] for x in range(4))


def perm_inv(p):
    r = [0] * 4
    for x in range(4):
        r[p[x]] = x
    return tuple(r)


def pi_perm(U, q, lo, hi):
    """Permutation of cells: product of CONE rows of column q-1 over [lo, hi)."""
    p = (0, 1, 2, 3)
    for e in range(lo, hi):
        p = perm_compose(p, CONE[U[(q - 1, e)]])
    return p


def pi_affine(U, q, lo, hi):
    g = (0, 0, 0)
    for e in range(lo, hi):
        g = comp(g, letter(U[(q - 1, e)]))
    return g


def oracle(m, v, c):
    e = Endpoint()
    for _ in range(m):
        e.append(1)
    for s in v:
        e.append(s)
    return in_L1(e, v[-1], c)


bad = None
n4 = n5 = 0
for trial in range(600):
    q = random.randint(1, 8)
    v = tuple(random.choice((1, 2)) for _ in range(q))
    m = random.randint(0, 60)
    U = U_triangle(v, 2 * m + q + 2)
    P = pi_perm(U, q, -q, 2 * m + q)
    g = pi_affine(U, q, -q, 2 * m + q)
    if any(act(g, x) != P[x] for x in range(4)):
        bad = ("affine != perm", m, v)
        break
    Pinv = perm_inv(P)
    for c in (2, 3):
        if v[-1] == 2:
            f_formula = 1 if hF(Pinv[c])[1] == 0 else 0
        else:
            f_formula = 1 if P[1] == c else 0
        f_or = oracle(m, v, c)
        n4 += 1
        if f_formula != f_or:
            bad = ("R4", m, v, c, f_formula, f_or)
            break
    if bad:
        break
    if v[-1] == 2:
        n5 += 1
        if oracle(m, v, 2) == oracle(m, v, 3):
            bad = ("R5", m, v)
            break
rep(bad is None, f"R4: membership formulas (perm and affine Pi_m) == oracle on {n4} random (m<=60, |v|<=8, c); R5: f_3 = 1 - f_2 on {n5} v ending in 2; first failure {bad}")

bad = None
n6 = 0
tally = {"D(3)=2": [0, 0], "D(2)=2": [0, 0], "D(1)=2": [0, 0], "D(0)=2": [0, 0]}
for trial in range(600):
    q = random.randint(1, 7)
    v = tuple(random.choice((1, 2)) for _ in range(q - 1)) + (2,)
    m = random.randint(0, 40)
    m2 = m + random.randint(1, 40)
    U = U_triangle(v, 2 * m2 + q + 2)
    g = pi_affine(U, q, -q, 2 * m + q)
    D = pi_affine(U, q, 2 * m + q, 2 * m2 + q)
    Dp = pi_perm(U, q, 2 * m + q, 2 * m2 + q)
    h2, F2 = hF(perm_inv(Dp)[2])
    beta = g[1]
    predicted = (F2 + beta * (h2 + 1)) % 2 == 1
    actual = oracle(m, v, 2) != oracle(m2, v, 2)
    key = f"D({perm_inv(Dp)[2]})=2"
    tally[key][0] += 1
    tally[key][1] += int(actual)
    n6 += 1
    if predicted != actual:
        bad = ("R6", m, m2, v, predicted, actual)
        break
rep(bad is None, f"R6: criterion F' + beta(h'+1) = 1 iff f(m') != f(m) on {n6} random (m < m' <= 80, |v| <= 7 ending 2), oracle both sides; first failure {bad}")
print(f"      R6 tally (cases, separated): {tally}  (expect D(3)=2 always, D(2)=2 never)")
rep(tally["D(3)=2"][0] == tally["D(3)=2"][1] and tally["D(2)=2"][1] == 0, "R6: D(3)=2 always separates, D(2)=2 never")

print(f"check_reduction: {fails} failures")
sys.exit(1 if fails else 0)
