"""Is the left half-plane (centre pinned to 0101...) affine over F2 in the even-time column-1 word rho, on the hard-core domain?

Left half-plane from rho: s(t,0) = t mod 2; s(t,-1) = 1 (t odd), 1 - rho[t//2] (t even);
s(t,-j-1) = s(t+1,-j) XOR (s(t,-j) OR s(t,-j+1)).  Cell (t,-j) needs rho up to index (t+j)//2 + 1.
For each cell we fit an affine form over all hard-core rho of length M, then degree 2 with non-adjacent products, then degree 3.
"""
import sys, itertools
M = int(sys.argv[1]) if len(sys.argv) > 1 else 22
T_MAX = int(sys.argv[2]) if len(sys.argv) > 2 else 3
J_MAX = 2 * M - 6 - T_MAX

def hardcore_words(m):
    out = []
    def rec(w):
        if len(w) == m:
            out.append(tuple(w)); return
        if not w or w[-1] == 0:
            rec(w + [1])
        rec(w + [0])
    rec([])
    return out

words = hardcore_words(M)
print(f"M={M}: {len(words)} hard-core words; cells t<={T_MAX}, j<={J_MAX}")

def left_plane(rho, tmax, jmax):
    # need times up to tmax + jmax
    T = tmax + jmax + 2
    c = [t % 2 for t in range(T + 2)]
    col = {0: c}
    l = [1 if t % 2 else 1 - rho[t // 2] for t in range(T + 1)]
    col[-1] = l
    for j in range(1, jmax + 1):
        prev, prev2 = col[-j], col[-j + 1]
        new = [prev[t + 1] ^ (prev[t] | prev2[t]) for t in range(T - j)]
        col[-j - 1] = new
    return col

# targets: cell (t, -j) for each word
import numpy as np
cells = [(t, j) for t in range(0, T_MAX + 1) for j in range(1, J_MAX + 1)]
vals = {cell: np.zeros(len(words), dtype=np.uint8) for cell in cells}
for w_i, rho in enumerate(words):
    col = left_plane(rho, T_MAX, J_MAX)
    for (t, j) in cells:
        vals[(t, j)][w_i] = col[-j][t]

def rank_consistent(cols, target):
    """Gaussian elimination over F2 on columns given as uint8 arrays; return True if target is in the span."""
    # pack rows: each row is a python int over the column set + target bit
    n = len(cols)
    basis = {}  # pivot -> row int (columns bits 0..n-1, target at bit n)
    A = np.stack(cols + [target], axis=1)  # rows x (n+1)
    # dedupe rows
    A = np.unique(A, axis=0)
    for row in A:
        r = 0
        for k, bit in enumerate(row):
            if bit: r |= 1 << k
        # reduce by basis on the coefficient bits only
        while True:
            low = r & ((1 << n) - 1)
            if low == 0:
                break
            p = low.bit_length() - 1
            if p in basis:
                r ^= basis[p]
            else:
                basis[p] = r
                break
        if (r & ((1 << n) - 1)) == 0 and (r >> n) & 1:
            return False   # 0 = 1: inconsistent
    return True

X = np.array(words, dtype=np.uint8)  # rows x M
ones = np.ones(len(words), dtype=np.uint8)
lin_cols = [ones] + [X[:, i] for i in range(M)]
quad_cols = lin_cols + [X[:, i] & X[:, j] for i in range(M) for j in range(i + 2, M)]
print("cell (t,-j): degree needed on the hard-core domain (1 = affine, 2 = needs non-adjacent products, 3+ = more)")
first_fail = {}
for t in range(0, T_MAX + 1):
    row = []
    for j in range(1, J_MAX + 1):
        tgt = vals[(t, j)]
        if rank_consistent(lin_cols, tgt):
            d = 1
        elif rank_consistent(quad_cols, tgt):
            d = 2
        else:
            d = 3
        row.append(d)
        if d > 1 and t not in first_fail:
            first_fail[t] = j
    print(f"t={t}: " + "".join(str(d) for d in row))
print("first non-affine depth per t:", first_fail)
