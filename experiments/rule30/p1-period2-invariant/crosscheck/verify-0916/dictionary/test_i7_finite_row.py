"""I7 both directions and the t = -1 claims.

Forward (cut_j = c for j >= 1 => finite rows): exhaustive on binary endpoints of length
10 and 11 (document: <= 9), every (n, c) with cut_j = c for all j in 1..L-1-n; rows
0..L-2-n must be finite of the stated shape inside the cone. Row -1: cut_0 = 2 (c = 2)
iff leftmost 1 at -(2n+2); cut_0 = 3 (c = 3) iff leading 11 at -(2n+3),-(2n+2);
cut_0 = 1 (c = 3) iff leading 10; other cut_0 => row -1 all 1 left of -(2n+5).

Converse (finite row of the shape => cut_j = c for j >= 1): random rows, n up to 12,
in the forward form (pure Rule 30) and in the endpoint form while pins are intact.
Also: for c = 3 a leading-10 row of width 2n+4 has cut_1 = 1, not 3 (the 11 is needed)."""
import itertools
import random
import sys

from mine import (MY_CONE, backward_row, cell, chart, col_from_endpoint, endpoint_word, evolve,
                  halfplane, pair, triangle)

fails = 0
print("CONE[2][2], CONE[3][3], CONE[0][0], CONE[1][1] =", MY_CONE[2][2], MY_CONE[3][3], MY_CONE[0][0], MY_CONE[1][1])
print("CONE[.][2] =", tuple(MY_CONE[L][2] for L in range(4)), " CONE[.][3] =", tuple(MY_CONE[L][3] for L in range(4)),
      " CONE[.][0] =", tuple(MY_CONE[L][0] for L in range(4)))


def width_of(n, c):
    return 2 * n + 3 if c == 2 else 2 * n + 4


# ---- forward direction, exhaustive L = 10, 11
inst = inst0 = 0
bad = None
cut0_hist = {}
for L in (10, 11):
    for e in itertools.product((1, 2), repeat=L):
        T = triangle(e)
        X = halfplane(col_from_endpoint(e))
        for n in range(0, L - 1):
            for c in (2, 3):
                if not all(T[(n + j, n)] == c for j in range(1, L - n)):
                    continue
                inst += 1
                w = width_of(n, c)
                # rows t = 0..L-2-n: leftmost 1 at -(w+t), leading 11 if c = 3, zeros to the left in the cone
                for t in range(0, L - 1 - n):
                    edge = -(w + t)
                    ok = X[(t, edge)] == 1 and (c == 2 or X[(t, edge + 1)] == 1)
                    i = edge - 1
                    while ok and t - i <= 2 * L:
                        ok = X[(t, i)] == 0
                        i -= 1
                    if not ok:
                        bad = bad or ("row", e, n, c, t)
                # row -1 dichotomy
                cut0 = T[(n, n)]
                cut0_hist[(c, cut0)] = cut0_hist.get((c, cut0), 0) + 1
                rm1 = {i: X[(-1, i)] for i in range(0, -(2 * L + 1) - 1, -1) if (-1, i) in X}
                left = [rm1[i] for i in sorted(rm1) if i <= -(2 * n + 4)]  # cells at -(2n+4) and left
                if cut0 == c:
                    inst0 += 1
                if c == 2:
                    finite_shape = rm1[-(2 * n + 2)] == 1 and rm1[-(2 * n + 3)] == 0 and not any(left)
                    if (cut0 == 2) != finite_shape:
                        bad = bad or ("row-1 c=2", e, n, cut0, finite_shape)
                else:
                    shape11 = rm1[-(2 * n + 2)] == 1 and rm1[-(2 * n + 3)] == 1 and not any(left)
                    shape10 = rm1[-(2 * n + 2)] == 0 and rm1[-(2 * n + 3)] == 1 and not any(left)
                    if (cut0 == 3) != shape11 or (cut0 == 1) != shape10:
                        bad = bad or ("row-1 c=3", e, n, cut0, shape11, shape10)
                if not (c == 2 and cut0 == 2) and not (c == 3 and cut0 in (1, 3)):
                    far = [rm1[i] for i in sorted(rm1) if i <= -(2 * n + 6)]
                    if not all(far):
                        bad = bad or ("row-1 not eventually 1", e, n, c, cut0)
print(f"forward direction, binary endpoints L = 10, 11: {inst} (e, n, c) instances, {inst0} with cut_0 = c")
print("cut_0 histogram by (c, cut_0):", dict(sorted(cut0_hist.items())))
print("PASS" if bad is None else f"FAIL {bad}", "I7 forward: finite rows of the stated shape, and the row -1 dichotomy")
fails += bad is not None

# ---- converse, random rows of the stated shape, larger n
rng = random.Random(7)
bad = None
n_rows = 0
n_cells_fwd = n_cells_end = 0
for _ in range(400):
    n = rng.randint(1, 12)
    c = rng.choice((2, 3))
    inner = [rng.randint(0, 1) for _ in range(2 * n + 2)]
    row0 = ([1] if c == 2 else [1, 1]) + inner
    J = 30
    rows, col = evolve(row0, 2 * (n + J) + 2)
    e = endpoint_word(col)
    n_rows += 1
    for j in range(1, J + 1):
        t, i = chart(n + j, n)
        got = 2 * cell(rows, t, i) + cell(rows, t, i - 1)
        n_cells_fwd += 1
        if got != c:
            bad = bad or ("forward cut", row0, n, c, j, got)
            break
    # endpoint form: T[n+j][n] = c while e_k in {1,2} for k < n+j (all pins in the window)
    m = 0
    while m < len(e) and e[m] in (1, 2):
        m += 1
    for j in range(1, max(0, m - n) + 1):
        T = triangle(tuple(e[:n + j + 1]))
        n_cells_end += 1
        if T[(n + j, n)] != c:
            bad = bad or ("endpoint cut", row0, n, c, j)
            break
print(f"converse: {n_rows} random rows, n in 1..12; {n_cells_fwd} forward cut cells, {n_cells_end} endpoint cut cells")
print("PASS" if bad is None else f"FAIL {bad}", "I7 converse: finite row of the shape => cut_j = c for j >= 1")
fails += bad is not None

# ---- c = 3 needs the leading 11: a leading-10 row of width 2n+4 gives cut_1 = 1
bad = None
for _ in range(100):
    n = rng.randint(1, 10)
    row0 = [1, 0] + [rng.randint(0, 1) for _ in range(2 * n + 2)]
    rows, col = evolve(row0, 4)
    got = 2 * cell(rows, 0, -(2 * n + 3)) + cell(rows, 0, -(2 * n + 4))
    if got != 1:
        bad = bad or (row0, got)
print("PASS" if bad is None else f"FAIL {bad}", "leading-10 width-(2n+4) row has cut_1 = 1 (leading 11 is necessary for c = 3)")
fails += bad is not None

print("I7 RESULT:", "ALL PASS" if fails == 0 else f"{fails} FAILURES")
sys.exit(1 if fails else 0)
