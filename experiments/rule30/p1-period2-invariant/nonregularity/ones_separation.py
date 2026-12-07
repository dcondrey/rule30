"""Explicit separating suffixes for the prefixes 1^m of L_1(c), c in {2, 3}.

L_1(c) = {W in {1,2}^* : the symbol s with cut_0(W s) = c is binary and
admissible after W} (crosscheck/source-residuals/oracle_1m.py, in_L1).

Reduction.  After 1^m the state is T[m-1][d] = 1 + ((m + d) mod 2)
(ones_closed_form.py).  Put e = d + m.  The cells T[m+j][d] of every later
column then satisfy a recurrence whose data is independent of m:

    U(-1, e) = 1 + (e mod 2)                          e >= 0 (the prefix)
    U(j, -j-1) = v_{j+1},  U(j, -j) = v_{j+1} XOR 3    (the suffix symbols)
    U(j, e+1) = CONE[U(j-1, e)][U(j, e)]              e >= -j

and T[m+j][d] = U(j, d+m).  The cut of 1^m v s (|v| = q) is the cell
U(q, 2m+q) of this m-independent triangle: the suffix reads column q at
position 2m+q, so the length m is read as a position in a periodic column.
The membership of 1^m v in L_1(c) is a function f_v(m) of that position.

Certificates.  The tower (U(0,e), ..., U(q-1,e)) is a permutation
automaton driven by the period-2 input, so once tower(P) == tower(0) for
an even P the columns are periodic from e = 0 with period P.  Writing
each cell's action on the next column as an affine map (alpha, beta,
gamma) of F_2^2 (h, F) = (H, 1+H+Lo) -- verified against CONE below --
the product Pi_m of column q-1's letters over [-q, 2m+q) has period
L = (P/2) * ord(Phi) in m, Phi = product over one period, and
f_v(m) = [F(Pi_m^{-1}(1,0)) = 0] for v ending in 2, so f_v has period L.
Anti-periodicity f_v(m + 2^a) != f_v(m) checked for m < L is therefore
a proof for all m >= 0.  For v ending in 2, f_3 = 1 - f_2 exactly.

Rule v(m, m', c), a = 2-adic valuation of m' - m:
    a <= 3: table over residues mod 16, from a covering set of suffixes
            of length <= 3 whose membership periods divide 16;
    a >= 4: the certified anti-periodic suffix A[a] (anti-period 2^a).

The script certifies every suffix it uses, then verifies the rule on all
pairs m < m' <= MMAX for both c with psi_kernel.Endpoint alone (the oracle
of oracle_1m.py), never with the triangle.  Exit 0 iff everything holds.

usage: ones_separation.py [MMAX=64] [AMAX=13]
"""
from __future__ import annotations

import itertools
import sys
import time
from itertools import product

sys.path.insert(0, "experiments/rule30/p1-period2-invariant")
from psi_kernel import CONE, Endpoint  # noqa: E402

MMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 64
AMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 13
failures = 0
T0 = time.time()


def report(ok: bool, text: str) -> None:
    global failures
    print(("PASS " if ok else "FAIL ") + text, flush=True)
    if not ok:
        failures += 1


def word(v) -> str:
    return "".join(map(str, v))


# ---------------------------------------------------------------- oracle
def in_L1(e: Endpoint, last: int, c: int) -> int:
    n = e.length
    for s in (1, 2):
        _, nd = e.peek(s)
        if nd[n] == c:
            return 0 if (s == 1 and last == 1) else 1
    return 0


def oracle_member(m: int, v, c: int) -> int:
    e = Endpoint()
    for _ in range(m):
        e.append(1)
    for s in v:
        e.append(s)
    return in_L1(e, v[-1], c)


# ------------------------------------------------- m-independent triangle
def tower_columns(v, E):
    """Columns 0..q-1 of U as lists col with col[e + o] = U(j, e), o = j + 1, e in [-j-1, E)."""
    prev = [1 + (e % 2) for e in range(E)]
    poff = 0
    out = []
    for j, sym in enumerate(v):
        o = j + 1
        col = [0] * (E + o)
        col[0] = sym
        col[1] = sym ^ 3
        for e in range(-j, E - 1):
            col[e + 1 + o] = CONE[prev[e + poff]][col[e + o]]
        out.append((col, o))
        prev, poff = col, o
    return out


def member_fn(v, MM):
    """f_c(m) for m in [0, MM) from the triangle: cut of 1^m v s is U(q, 2m+q)."""
    q = len(v)
    E = 2 * MM + q + 2
    cols = tower_columns(v, E)
    prev, poff = cols[-1]
    last = v[-1]
    res = {2: [0] * MM, 3: [0] * MM}
    for s in (1, 2):
        o = q + 1
        col = [0] * (E + o)
        col[0] = s
        col[1] = s ^ 3
        for e in range(-q, E - 1):
            col[e + 1 + o] = CONE[prev[e + poff]][col[e + o]]
        for m in range(MM):
            cut = col[2 * m + q + o]
            if cut in (2, 3):
                res[cut][m] = 0 if (s == 1 and last == 1) else 1
    return res


# ------------------------------------------------------- affine letters
def hF(cell):
    H = cell >> 1
    return H, (1 + H + (cell & 1)) % 2


def cell_of(h, F):
    return 2 * h + (1 + h + F) % 2


def letter(cell):
    h, F = hF(cell)
    return ((1 + (1 + h) * F) % 2, (h + F) % 2, 0)


def compose(g1, g2):
    a1, b1, c1 = g1
    a2, b2, c2 = g2
    return ((a1 + a2) % 2, (b1 + b2) % 2, (c1 + c2 + b2 * a1) % 2)


def apply(g, cell):
    a, b, c = g
    h, F = hF(cell)
    return cell_of((h + a) % 2, (F + b * h + c) % 2)


def order(g):
    x, n = g, 1
    while x != (0, 0, 0):
        x, n = compose(x, g), n + 1
    return n


def product_over(cells):
    g = (0, 0, 0)
    for c in cells:
        g = compose(g, letter(c))
    return g


def tower_period(v, E):
    """Least even P > 0 with tower(P) == tower(0) over columns 0..q-1, and the columns."""
    cols = tower_columns(v, E)
    for P in range(2, E, 2):
        if all(col[P + o] == col[o] for col, o in cols):
            return P, cols
    return None, cols


def certify(v, a):
    """(P, Phi, L, ok): ok iff f_c(m + 2^a) != f_c(m) for all m < L, both c, given period L."""
    q = len(v)
    A = 2 ** a
    P, cols = tower_period(v, 2 ** (a + 3) + 4 * q + 8)
    if P is None:
        return None
    col, o = cols[-1]
    phi = product_over([col[e + o] for e in range(P)])
    L = (P // 2) * order(phi)
    f = member_fn(v, L + A)
    ok = all(f[c][m] != f[c][m + A] for c in (2, 3) for m in range(L))
    return P, phi, L, ok


def v2(n):
    a = 0
    while n % 2 == 0:
        n //= 2
        a += 1
    return a


# ---------------------------------------------------------------- checks
print(f"ones_separation: MMAX={MMAX} AMAX={AMAX}")

# 0. affine model of the transducer
report(
    all(CONE[x][y] == apply(letter(x), y) for x in range(4) for y in range(4)),
    "affine model: CONE[x][y] == letter(x) applied to y for all 16 (x, y); letters "
    + ", ".join(f"{x}->{letter(x)}" for x in range(4)),
)

# 1. reduction: triangle membership == oracle membership
bad = None
count = 0
for m in range(1, 25):
    for l in range(1, 7):
        for v in product((1, 2), repeat=l):
            f = member_fn(list(v), m + 1)
            for c in (2, 3):
                count += 1
                if f[c][m] != oracle_member(m, v, c):
                    bad = (m, word(v), c)
                    break
            if bad:
                break
        if bad:
            break
    if bad:
        break
report(bad is None, f"reduction: triangle == oracle on {count} (m, v, c) with m <= 24, |v| <= 6; first failure {bad}")

# 2. f_3 == 1 - f_2 for suffixes ending in 2
bad = None
for l in range(1, 8):
    for v in product((1, 2), repeat=l):
        if v[-1] != 2:
            continue
        f = member_fn(list(v), 128)
        if any(f[2][m] == f[3][m] for m in range(128)):
            bad = word(v)
            break
    if bad:
        break
report(bad is None, f"complement: f_3(m) == 1 - f_2(m) for m < 128 and every suffix ending in 2 of length <= 7; first failure {bad}")

# 3. residues mod 16: certificates and covering table for the suffixes of length <= 3
short = [v for l in range(1, 4) for v in product((1, 2), repeat=l)]
fs = {}
for v in short:
    P, cols = tower_period(list(v), 256)
    col, o = cols[-1]
    phi = product_over([col[e + o] for e in range(P)])
    L = (P // 2) * order(phi)
    report(16 % L == 0, f"period: suffix {word(v)} column period P={P} Phi={phi} membership period L={L} divides 16")
    fs[v] = member_fn(list(v), 32)
    report(
        all(fs[v][c][m] == fs[v][c][m + 16] for c in (2, 3) for m in range(16)),
        f"period: suffix {word(v)} f_2 = {word(fs[v][2][:16])} f_3 = {word(fs[v][3][:16])} repeat with period 16",
    )

table = {}
cover = {}
for c in (2, 3):
    cands = [v for v in short if any(fs[v][c][r] != fs[v][c][0] for r in range(16))]
    found = None
    for k in range(1, len(cands) + 1):
        for sub in itertools.combinations(cands, k):
            if all(any(fs[v][c][r] != fs[v][c][r2] for v in sub) for r in range(16) for r2 in range(r + 1, 16)):
                found = sub
                break
        if found:
            break
    report(found is not None, f"table c={c}: covering set {[word(v) for v in found] if found else None} separates all 16 residues mod 16")
    if not found:
        continue
    cover[c] = found
    for r in range(16):
        print(f"      c={c} r={r:2d} signature {''.join(str(fs[v][c][r]) for v in found)}")
    for r in range(16):
        for r2 in range(16):
            if r != r2:
                table[(c, r, r2)] = next(v for v in found if fs[v][c][r] != fs[v][c][r2])

# 4. levels a >= 4: certified anti-periodic suffixes
A = {}
for a in range(4, AMAX + 1):
    t = time.time()
    n = a - 2
    cands = [[2] + [1] * n + [2]]
    for i in range(n):
        cands.append([2] + [1] * i + [2] + [1] * (n - 1 - i) + [2])
    for i in range(n - 1):
        cands.append([2] + [1] * i + [2, 2] + [1] * (n - 2 - i) + [2])
    naive = None
    chosen = None
    ncert = 0
    widened = False
    while True:
        for v in cands:
            r = certify(v, a)
            if r is None:
                continue
            P, phi, L, ok = r
            if v == cands[0]:
                naive = (P, phi, L, ok)
            if ok:
                ncert += 1
                if chosen is None:
                    chosen = (v, P, phi, L)
        if chosen or widened or n < 3:
            break
        widened = True
        cands = [[2] + [1] * i + [2] + [1] * j + [2] + [1] * (n - 2 - i - j) + [2] for i in range(n - 1) for j in range(n - 1 - i)]
    report(chosen is not None, f"level a={a}: certified {ncert}/{len(cands)} candidates{' (widened to three inner 2s)' if widened else ''}; 2 1^{n} 2 gives (P, Phi, L, anti)={naive}; t={time.time() - t:.1f}s")
    if chosen:
        v, P, phi, L = chosen
        A[a] = tuple(v)
        print(f"      A[{a}] = {word(v)} (|v|={len(v)}): column period P={P}, Phi={phi}, ord={order(phi)}, L={L}; f_c(m+{2 ** a}) != f_c(m) for all m (checked m < {L}, both c)")

# 5. the rule and its oracle verification on all pairs m < m' <= MMAX
def rule(m, m2, c):
    a = v2(m2 - m)
    if a <= 3:
        return table[(c, m % 16, m2 % 16)]
    return A[a]


pairs = 0
seps = 0
bad = None
maxlen = 0
used = {}
for m in range(1, MMAX + 1):
    for m2 in range(m + 1, MMAX + 1):
        for c in (2, 3):
            v = rule(m, m2, c)
            pairs += 1
            maxlen = max(maxlen, len(v))
            used[v] = used.get(v, 0) + 1
            x, y = oracle_member(m, v, c), oracle_member(m2, v, c)
            if x != y:
                seps += 1
            elif bad is None:
                bad = (m, m2, c, word(v), x, y)
report(bad is None and seps == pairs, f"separation: {seps}/{pairs} (m, m', c) with 1 <= m < m' <= {MMAX} separated by v(m, m', c) under the Endpoint oracle; max |v| = {maxlen}; first failure {bad}")
print("      suffix usage: " + ", ".join(f"{word(v)}:{n}" for v, n in sorted(used.items(), key=lambda kv: (len(kv[0]), kv[0]))))

# 6. obstruction witness: the tower along 2 1^k has no uniform one-period map, and no column is ground
KMAX = 10
cols = tower_columns([2] + [1] * KMAX, 2 ** (KMAX + 3) + 64)
phis = []
ground_ok = True
for j, (col, o) in enumerate(cols):
    P = next(P for P in range(2, len(col) - o, 2) if all(cols[i][0][P + cols[i][1]] == cols[i][0][cols[i][1]] for i in range(j + 1)))
    phi = product_over([col[e + o] for e in range(P)])
    phis.append((j, P, phi, order(phi)))
    # ground column j: U(j, e) = 1 if (e + j + 1) even else 2; light cone says ground on e <= j - 2
    ground = lambda e: 1 if (e + j + 1) % 2 == 0 else 2  # noqa: E731
    on_cone = all(col[e + o] == ground(e) for e in range(-j - 1, j - 1))
    first_defect = next((e for e in range(0, P) if col[e + o] != ground(e)), None)
    ground_ok &= on_cone and first_defect is not None
    print(f"      2 1^{j}: column {j} period P={P} Phi={phi} ord={order(phi)}; ground on [-{j + 1}, {j - 2}]: {on_cone}; first non-ground cell at e={first_defect}, #0-cells per period={sum(1 for e in range(P) if col[e + o] == 0)}")
report(ground_ok, f"witness: along 2 1^k, k <= {KMAX}, every column is ground exactly on the light cone e <= k-2 and non-ground beyond it; one-period maps Phi_k = {[p[2] for p in phis]} (orders {[p[3] for p in phis]}), column periods {[p[1] for p in phis]}")
print(f"ones_separation: {failures} failures, elapsed {time.time() - T0:.1f}s")
sys.exit(1 if failures else 0)
