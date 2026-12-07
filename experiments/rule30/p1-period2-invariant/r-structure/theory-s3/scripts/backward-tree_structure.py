"""Backward-tree structure of the zero-wall half-line (Angle B of attempt-backward-tree.md).

Rows are ints, bit m-1 = x_m = s(t,-m).  Forward map F(X) = (X>>1) ^ (X | (X<<1)) (wall = 0).
(L1) at even step k: C(F^(2k)(X)) = 1 with C(X) = x_1 XOR x_2.

Sections
  A  in-degree of F on finite rows Fin_(L-1) -> Fin_L, the finite-preimage criterion
     (x_(L-1), x_L) = (1,0) for the alpha-preimage of a width-L row, and the E1 dichotomy
     (the other preimage is eventually all ones).
  B  survivor census with distinct-orbit counts D_w(k) = |F^(2k)(survivors of k+1 conditions)|
     against N_w(k): are the free-phase plateaus merge classes?
  C  wall-window irrelevance: max survival S_q(w) over width-w rows with wall window q of
     length m, against the halving floor floor((w-1)/2).
Usage: uv run --no-project --with numpy python backward-tree_structure.py [L_MAX=18] [W_MAX=24]
"""
import sys
from collections import Counter, defaultdict

L_MAX = int(sys.argv[1]) if len(sys.argv) > 1 else 18
W_MAX = int(sys.argv[2]) if len(sys.argv) > 2 else 24
CAP = 200


def F(X):
    return (X >> 1) ^ (X | (X << 1))


def C(X):
    return (X & 1) ^ ((X >> 1) & 1)


def width(X):
    return X.bit_length()


def preimage_bits(Y, alpha, n):
    """x_1..x_n of the alpha-preimage of Y (left-permutivity solved leftward)."""
    x = [alpha, ((Y & 1) ^ alpha)]
    for m in range(2, n):
        y_m = (Y >> (m - 1)) & 1
        x.append(y_m ^ (x[m - 1] | x[m - 2]))
    return x[:n]


def survival(X):
    """Number of even steps k >= 0 with C(F^(2k)(X)) = 1 before the first failure (capped)."""
    k = 0
    while k < CAP and C(X) == 1:
        X = F(F(X))
        k += 1
    return k


# ---------------------------------------------------------------- A: in-degree and preimage criterion
print("=== A. F on finite rows: in-degree of Fin_(L-1) -> Fin_L, preimage criterion, E1 dichotomy")
print("L | rows of width L | in-degree 0 / 1 / 2 | criterion PASS | E1 PASS")
crit_fail = 0
e1_fail = 0
for L in range(2, L_MAX + 1):
    indeg = Counter()
    images = Counter(F(X) for X in range(1 << (L - 2), 1 << (L - 1)))  # width L-1 rows
    for Y in range(1 << (L - 1), 1 << L):  # width L rows
        indeg[images.get(Y, 0)] += 1
        n_fin = 0
        for alpha in (0, 1):
            x = preimage_bits(Y, alpha, L + 6)
            fin = (x[L - 2], x[L - 1]) == (1, 0)  # x_(L-1) = 1, x_L = 0
            if fin:
                n_fin += 1
                X = sum(b << i for i, b in enumerate(x[:L - 1]))
                if F(X) != Y or width(X) != L - 1:
                    crit_fail += 1
            else:
                # the other preimage must be eventually all ones: x_m = 1 for m >= L+2
                if not all(x[m] == 1 for m in range(L + 1, L + 6)):
                    e1_fail += 1
        if n_fin != images.get(Y, 0):
            crit_fail += 1
    print(f"{L:2d} | {1 << (L - 1):7d} | {indeg[0]:7d} / {indeg[1]:7d} / {indeg[2]:7d} | "
          f"{'PASS' if crit_fail == 0 else 'FAIL'} | {'PASS' if e1_fail == 0 else 'FAIL'}")
print(f"criterion failures {crit_fail}, E1 failures {e1_fail}")

# check that the alpha-preimage of a width-L row is finite only if y_(L-1) = 1
viol = 0
for L in range(3, L_MAX + 1):
    for Y in range(1 << (L - 1), 1 << L):
        if ((Y >> (L - 2)) & 1) == 0:
            for alpha in (0, 1):
                x = preimage_bits(Y, alpha, L + 2)
                if (x[L - 2], x[L - 1]) == (1, 0):
                    viol += 1
print(f"finite preimage with y_(L-1) = 0: {viol} cases (expect 0)")

# ---------------------------------------------------------------- B: survivors, distinct orbits, plateaus
print()
print("=== B. Survivor census by halving-branching; N_w(k) seeds vs D_w(k) distinct rows F^(2k)(W)")
# level L (even): partial seeds on positions 1..L with C_0..C_(L/2-1) = 1
level = [X for X in range(4) if C(X) == 1]  # L = 2
levels = {2: level}
L = 2
while L < W_MAX + 2:
    k = L // 2  # new condition index after extension to L+2
    new = []
    for X in level:
        for hi in range(4):
            Z = X | (hi << L)
            Y = Z
            for _ in range(k):
                Y = F(F(Y))
            if C(Y) == 1:
                new.append(Z)
    assert len(new) == 2 * len(level), (L, len(new), len(level))
    L += 2
    level = new
    levels[L] = level

print("w | N_w(k) profile from the first free step | D_w(k) profile | plateau merge classes (size:count)")
merge_report = {}
for w in range(4, W_MAX + 1):
    Lw = w if w % 2 == 0 else w + 1
    lv = levels[Lw]
    if w % 2 == 0:
        seeds = [X for X in lv if width(X) == w]
    else:
        seeds = [X for X in lv if width(X) == w]  # bit w set and bit w+1 clear
    k0 = Lw // 2  # conditions 0..k0-1 hold; seeds at time 0
    rows = {X: X for X in seeds}
    # advance to time 2*k0 (all conditions so far hold)
    cur = {}
    for X in seeds:
        Y = X
        for _ in range(k0):
            Y = F(F(Y))
        cur[X] = Y
    alive = dict(cur)
    Nprof, Dprof, classes = [], [], []
    k = k0
    while alive:
        alive = {X: Y for X, Y in alive.items() if C(Y) == 1}
        if not alive:
            break
        Nprof.append(len(alive))
        Dprof.append(len(set(alive.values())))
        cnt = Counter(alive.values())
        classes.append(Counter(cnt.values()))
        alive = {X: F(F(Y)) for X, Y in alive.items()}
        k += 1
    last = classes[-1] if classes else Counter()
    merge_report[w] = (Nprof, Dprof)
    print(f"{w:2d} | {' '.join(map(str, Nprof))} | {' '.join(map(str, Dprof))} | "
          f"{' '.join(f'{s}:{c}' for s, c in sorted(last.items()))}")

# ---------------------------------------------------------------- C: wall-window irrelevance
print()
print("=== C. max survival S_q(w) over width-w rows with wall window q (x_1..x_m), against floor((w-1)/2)")
for m in (4, 6):
    print(f"--- m = {m}: windows that satisfy their own conditions C_k, 2k+2 <= m")
    windows = []
    for q in range(1 << m):
        ok = True
        Y = q
        for k in range(m // 2):
            if C(Y) != 1:
                ok = False
                break
            Y = F(F(Y))
        if ok:
            windows.append(q)
    print(f"survivor windows: {len(windows)} of {1 << m} (expect 2^(m/2) = {1 << (m // 2)})")
    header = "q        | " + " ".join(f"w={w:2d}" for w in range(m + 2, W_MAX + 1))
    print(header)
    for q in windows:
        S = []
        for w in range(m + 2, W_MAX + 1):
            Lw = w if w % 2 == 0 else w + 1
            best = -1
            for X in levels[Lw]:
                if width(X) == w and (X & ((1 << m) - 1)) == q:
                    s = survival(X)
                    if s > best:
                        best = s
            S.append(best)
        qs = "".join(str((q >> i) & 1) for i in range(m))
        print(f"{qs} | " + " ".join(f"{s:4d}" for s in S))
    print("floor((w-1)/2): " + " ".join(f"{(w - 1) // 2:4d}" for w in range(m + 2, W_MAX + 1)))
