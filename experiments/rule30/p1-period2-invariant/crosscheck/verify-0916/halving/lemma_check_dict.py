"""Independent check of Lemma 1 (light cone) and Lemma 2 (coefficient 1 in x_(m+t)) of
RESULTS-FORWARD-HALVING-LEMMA.md, per (t, m), with a per-cell dict simulation (no numpy).

Seed x_1..x_N as all 2^N words, cells beyond -N are 0.  For every seed, every j in 1..N and every
(t, m) with 1 <= m, 0 <= t, m + t <= N:
    m + t <  j  ->  s(t,-m) unchanged when x_j is flipped      (Lemma 1)
    m + t == j  ->  s(t,-m) flipped when x_j is flipped         (Lemma 2, coefficient 1)
Because the seed length N exceeds every m + t tested by up to N - 1, the pairs with m + t <= N - P
are tested against all 2^P assignments of the P bits beyond, which is the padding form of Lemma 1
exhaustively rather than by sampling.  Exit 0 iff no violation."""
import sys

N = int(sys.argv[1]) if len(sys.argv) > 1 else 12


def step(cells, t):
    """cells: dict position -> bit for positions <= -1; boundary s(t,0) = t mod 2.  Returns row t+1."""
    lo = min(cells)
    nxt = {}
    for i in range(lo - 1, 0):
        left = cells.get(i - 1, 0)
        mid = cells.get(i, 0)
        right = (t % 2) if i + 1 == 0 else cells.get(i + 1, 0)
        nxt[i] = left ^ (mid | right)
    return nxt


def grid(x):
    """x[m-1] = x_m.  Returns dict (t, m) -> s(t,-m) for m + t <= N."""
    cells = {-(m + 1): x[m] for m in range(N)}
    g = {}
    for t in range(N):
        for m in range(1, N - t + 1):
            g[(t, m)] = cells.get(-m, 0)
        cells = step(cells, t)
    return g


grids = {}
for code in range(1 << N):
    x = tuple((code >> b) & 1 for b in range(N))
    grids[code] = grid(x)

viol_lc = 0
viol_coef = 0
tested_lc = 0
tested_coef = 0
for code in range(1 << N):
    g = grids[code]
    for j in range(1, N + 1):
        h = grids[code ^ (1 << (j - 1))]
        for (t, m), v in g.items():
            s = m + t
            if s < j:
                tested_lc += 1
                if h[(t, m)] != v:
                    viol_lc += 1
            elif s == j:
                tested_coef += 1
                if h[(t, m)] == v:
                    viol_coef += 1
print(f"N={N}: seeds={1 << N}, light-cone comparisons={tested_lc} violations={viol_lc}, "
      f"coefficient-1 comparisons={tested_coef} violations={viol_coef}")
ok = viol_lc == 0 and viol_coef == 0
print("ALL PASS" if ok else "FAILURE")
sys.exit(0 if ok else 1)
