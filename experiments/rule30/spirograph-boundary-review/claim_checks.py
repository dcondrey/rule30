"""Reproduce the falsifiable claims of the 2026-12-05 Spirograph/boundary-phase session.

B_t(j) = X_t(t-j) reads the singleton row from its right edge, A_t(j) = X_t(j-t) from its left edge.
Usage: uv run python -I claim_checks.py [T]   (default T = 32768 generations, the session's horizon)
"""
import random
import sys

import numpy as np

T = int(sys.argv[1]) if len(sys.argv) > 1 else 32768


def right_step(b, w):
    return (b ^ ((b << 1) | (b << 2))) & ((1 << w) - 1)


def right_unstep(b1, w):
    b = 0
    for j in range(w):
        prev = ((b >> (j - 1)) & 1 if j >= 1 else 0) | ((b >> (j - 2)) & 1 if j >= 2 else 0)
        b |= (((b1 >> j) & 1) ^ prev) << j
    return b


def left_step(a, w):
    return ((a << 2) ^ ((a << 1) | a)) & ((1 << w) - 1)


def prefix_period_right(L):
    start = b = 1
    for t in range(1, 1 << (L + 1)):
        b = right_step(b, L)
        if b == start:
            return t
    raise AssertionError(L)


def prefix_eventual_period_left(L, horizon=1 << 16):
    seen, a = {}, 1
    for t in range(horizon):
        if a in seen:
            return t - seen[a], seen[a]
        seen[a] = t
        a = left_step(a, L)
    raise AssertionError(L)


print("prefix L | right period (pure) | left eventual period, preperiod")
for L in (1, 4, 8, 16, 24, 32):
    print(L, prefix_period_right(L), *prefix_eventual_period_left(L))

# Exact inverse of the right-edge prefix map: 1024 transitions of a 64-cell prefix.
rng = random.Random(20261205)
b, bad = rng.getrandbits(64), 0
for _ in range(1024):
    b1 = right_step(b, 64)
    bad += right_unstep(b1, 64) != b
    b = b1
print("inverse of 64-cell prefix map, 1024 transitions, failures:", bad)

# Diagonal periods Q_j and prefix periods P_j to j = 40 from the triangular system; center fold count.
W = 41
steps = 1 << 18
cols = np.zeros((steps, W), dtype=np.uint8)
b = 1
for t in range(steps):
    cols[t] = [(b >> j) & 1 for j in range(W)]
    b = right_step(b, W)


def period(seq):
    p = 1
    while p <= len(seq) // 2:
        if np.array_equal(seq[p:], seq[:-p]):
            return p
        p *= 2
    return None


Q = [period(cols[:, j]) for j in range(W)]
assert all(q is not None for q in Q)
P = [max(Q[: j + 1]) for j in range(W)]
print("log2 Q_j, j=0..40:", " ".join(str(q.bit_length() - 1) for q in Q))
print("prefix period doubles or stays (P_j in {P_j-1, 2 P_j-1}):", all(P[j] in (P[j - 1], 2 * P[j - 1]) for j in range(1, W)))
print("center reads with t >= Q_t, t=0..40:", [t for t in range(W) if t >= Q[t]])
print("Nersissian bound Q_j >= floor((j+1)/2)+1 on j=0..40:", all(Q[j] >= (j + 1) // 2 + 1 for j in range(W)))

# Singleton to generation T-1: center density, centered white runs, spectral null.
n = 2 * T + 1
mask = (1 << n) - 1
row = 1 << T
center = np.zeros(T, dtype=np.uint8)
height = np.zeros(T, dtype=np.int32)
wins = []
for t in range(T):
    win = (row >> (T - 64)) & ((1 << 129) - 1)  # cells x = -64..64, bit 64 is x = 0
    wins.append(win)
    h = 0
    while h < 64 and ((win >> (64 - h)) & 1) == 0 and ((win >> (64 + h)) & 1) == 0:
        h += 1
    assert h < 64
    height[t] = h
    center[t] = (row >> T) & 1
    row = ((row << 1) ^ (row | (row >> 1))) & mask
black = int(center.sum())
print(f"center black {black}/{T} = {100 * black / T:.4f}%")
print("H | t with X_t(x)=0 for |x|<=H-1 | iid expectation T/2^(2H-1)")
for H in range(1, 9):
    print(H, int((height >= H).sum()), T / 2 ** (2 * H - 1))
rec, best = [], 0
for t in range(T):
    if height[t] > best:
        best = int(height[t])
        rec.append((t, best, 2 * best - 1))
print("records (generation, height, base width):", rec)
runs, cur = [], 0
for c in center:
    cur = cur + 1 if c == 0 else 0
    runs.append(cur)
print("longest temporal white run of the center below T:", max(runs))


def cell(win, x):
    return (win >> (64 + x)) & 1


def first_mismatch(win, d):
    """First k >= 1 with X(-k) != a_k, a_k = 0 (k < d), 1 (k = d), k mod 2 (k > d)."""
    for k in range(1, 65):
        a = 0 if k < d else 1 if k == d else k % 2
        if cell(win, -k) != a:
            return k
    raise AssertionError


# Remaining white time R(t) of the center from each white generation, versus the duration law.
rem = np.zeros(T, dtype=np.int32)
for t in range(T - 1, -1, -1):
    rem[t] = 0 if center[t] else 1 + (rem[t + 1] if t + 1 < T else 0)
checked = bad = 0
A_best = (0, None)
for t in range(T):
    if center[t] or t + rem[t] >= T:
        continue  # black center, or the run is cut by the horizon
    w = wins[t]
    d = next(x for x in range(1, 65) if cell(w, x))
    m = first_mismatch(w, d)
    checked += 1
    bad += int(m != rem[t])
    if d == 2 and m - 1 > A_best[0]:
        A_best = (m - 1, t)
print("duration law R(t) = first reference mismatch, white generations:", (checked, bad))
print("max A(t) over d = 2 generations (A = R - 1), generation:", A_best)
trec, best = [], 0
for t in range(T):
    if not center[t] and (t == 0 or center[t - 1]) and t + rem[t] < T and rem[t] > best:
        best = int(rem[t])
        trec.append((t, best, next(x for x in range(1, 65) if cell(wins[t], x))))
print("temporal white-run records (start, length, first right black d):", trec)


def peak(bits):
    s = np.abs(np.fft.rfft(2.0 * bits - 1.0))[1:] ** 2
    return float(s.max())


cp = peak(center.astype(float))
g = np.random.default_rng(20261205)
ctrl = [peak(g.integers(0, 2, T).astype(float)) for _ in range(1000)]
print(f"spectral peak / T = {cp / T:.3f}; iid controls with a stronger peak: {sum(c > cp for c in ctrl)}/1000")
