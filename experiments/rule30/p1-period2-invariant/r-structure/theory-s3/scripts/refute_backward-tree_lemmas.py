"""Independent check of the [U] lemmas of attempt-backward-tree.md (refuter pass).

Explicit list-based half-line, no bit tricks: row[i] = s(t, -(i+1)); the wall s(t,0) is 0 (zero-wall
system) or t mod 2 (pinned system).  Preimages are computed by the leftward recursion written out.

A  Lemma 1: finite-preimage criterion (x_(L-1), x_L) = (1,0), width L-1, E1 dichotomy, y_(L-1) = 1
   necessary, F(E1) subset Fin, preimages of E1 rows have tails (001)^omega.  All y, L <= 14.
B  Lemma 2: joint preimage automaton rebuilt from scratch; reachable unmerged states, characteristic
   polynomial against x^6 (x-1)(x^3-x^2-2), radius; unmerged-word counts U_b(n) against the recurrence
   a_n = a_(n-1) + 2 a_(n-3); brute-force in-degree-1 count against U_1(L-2), split by y_1.
C  Lemma 3: for every window q of length m <= 6 satisfying its own conditions and every w in m+2..22,
   the proof's construction (odd bits free, even bits forced, x_w = 1) is executed with several
   odd-bit choices; each row is simulated and must survive >= floor((w-1)/2) conditions.  The forced
   bit is found by trying both values, which re-checks the halving lemma's coefficient-1 claim.
D  Zero-wall and pinned systems agree on the survival count of every seed of width <= 14.
Usage: uv run --no-project --with numpy python refute_backward-tree_lemmas.py
"""
import random
import sys
from collections import Counter

import numpy as np

random.seed(30)
FAIL = 0


def check(cond, msg):
    global FAIL
    if not cond:
        FAIL += 1
        print("FAIL:", msg)


def step(row, wall):
    n = len(row)
    new = [0] * n
    for i in range(n):
        left = row[i + 1] if i + 1 < n else 0
        right = row[i - 1] if i >= 1 else wall
        new[i] = left ^ (row[i] | right)
    return new


def survival(seed, pinned, cap=80):
    """Number of consecutive k >= 0 with s(2k+1,-1) = 1, i.e. C_k = s(2k,-2) XOR s(2k,-1) = 1."""
    row = list(seed) + [0] * (2 * cap + 4)
    k = 0
    t = 0
    while k < cap:
        if (row[0] ^ row[1]) != 1:
            return k
        k += 1
        for _ in range(2):
            row = step(row, (t % 2) if pinned else 0)
            t += 1
    return k


def preimage(y, alpha, n):
    x = [alpha, y[0] ^ alpha]
    for m in range(2, n):
        x.append(y[m - 1] ^ (x[m - 1] | x[m - 2]))
    return x


def width(x):
    w = 0
    for i, b in enumerate(x):
        if b:
            w = i + 1
    return w


# ---------------------------------------------------------------- A
print("=== A. Lemma 1 on all rows of width L <= 14")
PAD = 8
for L in range(2, 15):
    indeg = Counter()
    for code in range(1 << (L - 1), 1 << L):
        y = [(code >> i) & 1 for i in range(L)] + [0] * PAD
        n_fin = 0
        for alpha in (0, 1):
            x = preimage(y, alpha, L + PAD)
            fx = step(x, 0)
            check(fx[:L + PAD - 1] == y[:L + PAD - 1], f"preimage check L={L} code={code} alpha={alpha}")
            crit = (x[L - 2], x[L - 1]) == (1, 0)
            fin = all(b == 0 for b in x[L:])  # x_m = 0 for m >= L+1
            check(crit == fin, f"criterion L={L} code={code} alpha={alpha}")
            if fin:
                n_fin += 1
                check(width(x) == L - 1, f"width L={L} code={code}")
                check(y[L - 2] == 1, f"y_(L-1)=1 necessary L={L} code={code}")
            else:
                check(all(b == 1 for b in x[L + 1:]), f"E1 L={L} code={code} alpha={alpha}")
        indeg[n_fin] += 1
    print(f"L={L:2d} in-degree 0/1/2 = {indeg[0]}/{indeg[1]}/{indeg[2]}")

# F(E1) subset Fin, and preimages of E1 rows have tails (001)^omega
for trial in range(2000):
    P = random.randint(1, 20)
    y = [random.randint(0, 1) for _ in range(P)] + [1] * 40
    fy = step(y, 0)
    check(all(b == 0 for b in fy[P + 1:len(y) - 1]), "F(E1) subset Fin")
    for alpha in (0, 1):
        x = preimage(y, alpha, len(y))
        tail = x[P + 3:]
        check(all(tail[i] == tail[i - 3] for i in range(3, len(tail))), "E1 preimage tail period 3")
        check(sorted(tail[:3]) == [0, 0, 1], "E1 preimage tail is a rotation of 001")
print("F(E1) subset Fin and (001)^omega tails: checked on 2000 random E1 rows")

# ---------------------------------------------------------------- B
print()
print("=== B. Lemma 2: joint automaton rebuilt")


def adv(pair, a):
    p, q = pair
    return (q, a ^ (p | q))


starts = {b: ((0, b), (1, 1 - b)) for b in (0, 1)}
reach = set()
stack = list(starts.values())
while stack:
    s = stack.pop()
    if s in reach or s[0] == s[1]:
        continue
    reach.add(s)
    for a in (0, 1):
        stack.append((adv(s[0], a), adv(s[1], a)))
reach = sorted(reach)
print(f"reachable unmerged states: {len(reach)}")
both_merge = [s for s in reach if all(adv(s[0], a) == adv(s[1], a) for a in (0, 1))]
print(f"states merging on either input: {len(both_merge)}: {both_merge}")
idx = {s: i for i, s in enumerate(reach)}
M = np.zeros((len(reach), len(reach)))
for s in reach:
    for a in (0, 1):
        t = (adv(s[0], a), adv(s[1], a))
        if t in idx:
            M[idx[s], idx[t]] += 1
cp = np.poly(M)
target = np.polymul(np.polymul([1, 0, 0, 0, 0, 0, 0], [1, -1]), [1, -1, 0, -2])  # x^6 (x-1)(x^3-x^2-2)
print(f"char poly {np.round(cp, 6).tolist()}")
check(np.allclose(cp, target), "characteristic polynomial x^6 (x-1)(x^3-x^2-2)")
radius = max(abs(np.linalg.eigvals(M)))
real_root = max(r.real for r in np.roots([1, -1, 0, -2]) if abs(r.imag) < 1e-9)
print(f"radius {radius:.6f}, real root of x^3-x^2-2: {real_root:.6f}")
check(abs(radius - 1.695621) < 1e-6, "spectral radius 1.695621")
U = {}
for b in (0, 1):
    v = np.zeros(len(reach))
    v[idx[starts[b]]] = 1
    cnt = []
    for n in range(1, 31):
        v = v @ M
        cnt.append(int(round(v.sum())))
    U[b] = cnt
    rec = all(cnt[n] == cnt[n - 1] + 2 * cnt[n - 3] for n in range(3, 30))
    print(f"U_{b}(n), n=1..20: {cnt[:20]}  recurrence a_n=a_(n-1)+2a_(n-3): {rec}")
    check(rec, f"recurrence U_{b}")

print("in-degree-1 count by brute force vs U_1(L-2), split by y_1")
for L in range(3, 17):
    images = Counter()
    for code in range(1 << (L - 2), 1 << (L - 1)):
        x = [(code >> i) & 1 for i in range(L - 1)] + [0, 0]
        fx = tuple(step(x, 0)[:L])
        images[fx] += 1
    ones = [y for y, c in images.items() if c == 1]
    by_y1 = Counter(y[0] for y in ones)
    check(len(ones) == U[1][L - 3], f"in-degree-1 count = U_1(L-2) at L={L}")
    print(f"L={L:2d}: in-degree-1 rows {len(ones):5d} = U_1({L - 2}) = {U[1][L - 3]:5d}; "
          f"with y_1=1: {by_y1[1]}, with y_1=0: {by_y1[0]}")

# ---------------------------------------------------------------- C
print()
print("=== C. Lemma 3 constructed rows, m = 1..6, w = m+2..22")


def cond(seed_prefix, k):
    """C_k of a partial seed (zeros beyond), zero-wall system."""
    row = list(seed_prefix) + [0] * (2 * k + 6)
    for _ in range(2 * k):
        row = step(row, 0)
    return row[0] ^ row[1]


n_rows = 0
worst = None
for m in range(1, 7):
    for qc in range(1 << m):
        q = [(qc >> i) & 1 for i in range(m)]
        if not all(cond(q, k) == 1 for k in range(m) if 2 * k + 2 <= m):
            continue
        for w in range(m + 2, 23):
            for trial in range(6):
                x = list(q) + [0] * (w - m)
                for pos in range(m + 1, w + 1):  # 1-indexed
                    if pos == w:
                        x[pos - 1] = 1
                    elif pos % 2 == 1:
                        x[pos - 1] = [0, 1, random.randint(0, 1), random.randint(0, 1), 1, 0][trial]
                    else:
                        k = (pos - 2) // 2
                        vals = []
                        for v in (0, 1):
                            x[pos - 1] = v
                            vals.append(cond(x[:pos], k))
                        check(vals[0] != vals[1], f"halving: exactly one value of x_{pos} gives C_{k}=1 (m={m} q={q} w={w})")
                        x[pos - 1] = vals.index(1)
                s = survival(x, pinned=False)
                n_rows += 1
                need = (w - 1) // 2
                check(width(x) == w and x[:m] == q, "constructed row has width w and window q")
                check(s >= need, f"Lemma 3 survival {s} < {need} at m={m} q={q} w={w}")
                if worst is None or s - need < worst[0]:
                    worst = (s - need, m, qc, w, s)
print(f"rows constructed: {n_rows}; minimal slack survival - floor((w-1)/2) = {worst[0]} (m={worst[1]}, w={worst[3]}, survival {worst[4]})")

# ---------------------------------------------------------------- D
print()
print("=== D. zero-wall vs pinned survival on all seeds of width <= 14")
mism = 0
n = 0
for w in range(1, 15):
    for code in range(1 << (w - 1), 1 << w):
        x = [(code >> i) & 1 for i in range(w)]
        n += 1
        if survival(x, False) != survival(x, True):
            mism += 1
print(f"seeds {n}, mismatches {mism}")
check(mism == 0, "zero-wall and pinned survival agree")

print()
print("ALL_OK" if FAIL == 0 else f"FAILURES: {FAIL}")
sys.exit(0 if FAIL == 0 else 1)
