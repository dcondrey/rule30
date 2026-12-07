# Independent check of census.c for N <= 14: forward evolution as Python ints, monitor as the regex pair 00 / 11111
# on the e-word, and the sideways completion of the computed e reproducing L (left-finiteness consistency).
import sys
from checks import columns
import numpy as np
def run(L, N, cap=400):
    row = {-j: (L >> (j - 1)) & 1 for j in range(1, N + 1)}
    e = ''
    for t in range(cap):
        v = row.get(-1, 0)
        if t % 2 and not v: return t, e
        if t % 2 == 0:
            e += str(v)
            if e.endswith('00') or e.endswith('11111'): return t, e
        lo = min(row); new = {}
        for i in range(lo - 1, 0):
            new[i] = row.get(i - 1, 0) ^ (row.get(i, 0) | (t % 2 if i + 1 == 0 else row.get(i + 1, 0)))
        row = new
    return cap, e
Nmax = int(sys.argv[1]); bad = 0
for N in range(1, Nmax + 1):
    best = 0
    for L in range(1 << (N - 1), 1 << N):
        d, e = run(L, N); best = max(best, d)
        if N <= 10 and len(e) >= (N + 1) // 2 + 1:
            k = (N + 1) // 2 + 1
            E = np.array([[int(c) for c in e[:k]]], dtype=np.uint8)
            cols = columns(E, 2 * k - 1)
            y = [int(cols[m][0, 0]) for m in range(1, min(N, 2 * k - 1) + 1)]
            if y != [(L >> (m - 1)) & 1 for m in range(1, len(y) + 1)]: bad += 1
    print(f"N={N} best pin+A4 death {best}")
print("sideways mismatches", bad)
