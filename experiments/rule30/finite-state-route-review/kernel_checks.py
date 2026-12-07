"""Finite-state route checks (2026-12-05).

1. The sixth report's 2-kernel table: N_k = number of distinct residuals c(2^k m + r), m = 32..63, over 65536
   generations, against Bernoulli(1/2) sequences of the same length.
2. Decimation lemma for the right-edge array a(j, t) = B_t(j): the row-0 section t' -> a(r, 2^k t' + s) of a 2D
   kernel element has period dividing 2^max(e_r - k, 0), with equality for some s, where Q_r = 2^e_r.
   Checked exactly for k <= 5 on rows r < 32; level-k lower bounds on distinct 2D kernel elements from e_j.
Usage: uv run python -I kernel_checks.py
"""
import numpy as np

T = 65536
n = 2 * T + 1
mask = (1 << n) - 1
row = 1 << T
center = np.zeros(T, dtype=np.uint8)
for t in range(T):
    center[t] = (row >> T) & 1
    row = ((row << 1) ^ (row | (row >> 1))) & mask


def n_k(seq, k, lo=32, hi=64):
    sigs = {tuple(seq[(m << k) + r] for m in range(lo, hi)) for r in range(1 << k)}
    return len(sigs)


DEPTHS = (2, 4, 6, 8, 9, 10)
print("k | N_k singleton | N_k Bernoulli seeds 0..7")
rng = np.random.default_rng(20261205)
nulls = [rng.integers(0, 2, T, dtype=np.uint8) for _ in range(8)]
for k in DEPTHS:
    print(k, n_k(center, k), [n_k(b, k) for b in nulls])

# Right-edge diagonals to depth 40 from the triangular prefix system.
W, steps = 41, 1 << 18
cols = np.zeros((W, steps), dtype=np.uint8)
b = 1
for t in range(steps):
    for j in range(W):
        cols[j, t] = (b >> j) & 1
    b = (b ^ ((b << 1) | (b << 2))) & ((1 << W) - 1)


def period(seq):
    p = 1
    while p <= len(seq) // 2:
        if np.array_equal(seq[p:], seq[:-p]):
            return p
        p *= 2
    raise AssertionError("period does not fit")


e = [period(cols[j]).bit_length() - 1 for j in range(W)]
bad = 0
for k in range(1, 6):
    for r in range(1 << k):
        per = [period(cols[r, s::1 << k]) for s in range(1 << k)]
        want = 1 << max(e[r] - k, 0)
        bad += max(per) != want or any(want % p for p in per)
print("decimation lemma, k = 1..5, rows r < 2^k, failures:", bad)

# Published exact log2 Q_j for j = 0..64 (RESULTS-diagonal-periodicity.md); checked against e[0..40] here.
PUB = [int(x) for x in """0 1 1 2 3 3 4 5 5 6 6 6 6 6 6 7 8 8 8 8 8 8 8 8 9 10 10 11 11 12 12 12
12 12 13 13 14 15 15 16 16 17 17 18 18 18 18 18 19 20 20 21 21 21 22 23 23 23 24 24 25 25 25 26 27""".split()]
assert PUB[:W] == e, "published periods disagree with the recomputation"
print("level k | distinct row-0 periods among 2D kernel elements (lower bound on distinct elements)")
for k in range(1, 7):
    print(k, len({max(PUB[r] - k, 0) for r in range(1 << k)}))
print("Q_j / j at j = 16, 32, 64:", [(j, 2 ** PUB[j] / j) for j in (16, 32, 64)])
