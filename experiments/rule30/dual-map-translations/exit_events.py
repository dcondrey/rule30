"""Exit events of the period-7 response regime under drive 01.

A tail is "in regime" at zero-time index k if its last seven zero-time
responses are a rotation of 0100001.  An epoch is a maximal run of in-regime
indices; its exit is the first index after it.  For each exit, record the
first W cells of the row at that zero time and at the zero time before it,
the epoch length, and summarise: epoch-length distribution, number of
distinct exit windows, and the most common ones.

Run:  uv run --no-project python exit_events.py [N] [KMAX] [W]
"""
import sys
from collections import Counter
import numpy as np

N = int(sys.argv[1]) if len(sys.argv) > 1 else 1 << 16
KMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 300
W = int(sys.argv[3]) if len(sys.argv) > 3 else 12
MINLEN = int(sys.argv[4]) if len(sys.argv) > 4 else 1
drive = [0, 1]
rng = np.random.default_rng(11)
T = 2 * KMAX
rows = rng.integers(0, 2, size=(N, T + 3), dtype=np.uint8)
resp = np.zeros((N, KMAX), dtype=np.uint8)
win_now = np.zeros((N, KMAX, W), dtype=np.uint8)
k = 0
for t in range(T):
    b = drive[t % 2]
    if b == 0:
        resp[:, k] = rows[:, 0]
        win_now[:, k, :] = rows[:, :W]
        k += 1
    left = np.concatenate([np.full((N, 1), b, dtype=np.uint8), rows[:, :-1]], axis=1)
    right = np.concatenate([rows[:, 1:], np.zeros((N, 1), dtype=np.uint8)], axis=1)
    rows = left ^ (rows | right)

pat = np.array([0, 1, 0, 0, 0, 0, 1], dtype=np.uint8)
rots = np.stack([np.roll(pat, r) for r in range(7)])
inreg = np.zeros((N, KMAX), dtype=bool)
for k in range(6, KMAX):
    seg = resp[:, k - 6:k + 1]
    inreg[:, k] = (seg[:, None, :] == rots[None, :, :]).all(axis=2).any(axis=1)

lengths, exits_now, exits_prev, exits_resp = Counter(), Counter(), Counter(), Counter()
n_epochs = 0
for i in range(N):
    r = inreg[i]
    k = 6
    while k < KMAX:
        if r[k]:
            start = k
            while k < KMAX and r[k]:
                k += 1
            if k < KMAX and k - start >= MINLEN:  # a real exit inside the horizon, long enough epoch
                n_epochs += 1
                lengths[k - start] += 1
                exits_now["".join(map(str, win_now[i, k]))] += 1
                exits_prev["".join(map(str, win_now[i, k - 1]))] += 1
                exits_resp["".join(map(str, resp[i, k - 7:k + 1]))] += 1
        else:
            k += 1
print(f"N={N}, KMAX={KMAX}: epochs with an exit {n_epochs}; tails ever in regime {int(inreg.any(axis=1).sum())}")
tot = sum(lengths.values())
print("epoch length (in zero times) quantiles:", {q: int(np.quantile(np.repeat(list(lengths.keys()), list(lengths.values())), q)) for q in (0.5, 0.9, 0.99)},
      " mean", round(sum(l * c for l, c in lengths.items()) / tot, 1))
print(f"distinct {W}-cell windows at the exit zero time: {len(exits_now)}; at the previous zero time: {len(exits_prev)}")
print("top exit windows (cells 1..W at the exit zero time):")
for w_, c in exits_now.most_common(8):
    print(f"   {w_}  {c/tot:.3f}")
print("top windows one zero time before exit:")
for w_, c in exits_prev.most_common(8):
    print(f"   {w_}  {c/tot:.3f}")
print("top response words over the last 7 in-regime zero times plus the exit:")
for w_, c in exits_resp.most_common(6):
    print(f"   {w_}  {c/tot:.3f}")
