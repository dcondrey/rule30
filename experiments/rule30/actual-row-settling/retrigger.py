"""Can a far one in the tail re-trigger the free bit after a finite seed has settled?

Drive 0001 (events: the row begins 0111 at a block time, i.e. e_k = 1) and
0111 (events: x_1(4k) = 1).  For random seeds of width W with zero tail, find
the last event block k0.  Then place a single one at cell m (m > W) and rerun:
a re-trigger is an event at a block > k0 + 2.  Reports the fraction of
(seed, m) pairs that re-trigger, the fraction of seeds re-triggered by at
least one m, and the latest re-trigger block relative to m.

Run:  uv run --no-project python retrigger.py WORD [N] [W] [MMAX] [BLOCKS]
"""
import sys
import numpy as np

word = [int(ch) for ch in sys.argv[1]]
N = int(sys.argv[2]) if len(sys.argv) > 2 else 200
W = int(sys.argv[3]) if len(sys.argv) > 3 else 24
MMAX = int(sys.argv[4]) if len(sys.argv) > 4 else 60
BLOCKS = int(sys.argv[5]) if len(sys.argv) > 5 else 400
rng = np.random.default_rng(37)
p = len(word)


def events(row):
    """Block times (k) at which the event occurs, running BLOCKS blocks from phase 0."""
    row = np.concatenate([row, np.zeros(p * BLOCKS + 8, dtype=np.uint8)])
    ev = []
    for t in range(p * BLOCKS):
        if t % p == 0:
            if word == [0, 0, 0, 1]:
                if row[0] == 0 and row[1] == 1 and row[2] == 1 and row[3] == 1:
                    ev.append(t // p)
            else:
                if row[0] == 1:
                    ev.append(t // p)
        b = word[t % p]
        left = np.concatenate([[b], row[:-1]])
        right = np.concatenate([row[1:], [0]])
        row = left ^ (row | right)
    return ev


pairs = retrig = 0
seeds_hit = 0
latest_rel = -10**9
unsettled = 0
for _ in range(N):
    seed = rng.integers(0, 2, size=W, dtype=np.uint8)
    ev0 = events(seed)
    if ev0 and ev0[-1] > BLOCKS - 40:
        unsettled += 1
        continue
    k0 = ev0[-1] if ev0 else -1
    hit = False
    for m in range(W + 1, W + MMAX + 1):
        row = np.concatenate([seed, np.zeros(m - W - 1, dtype=np.uint8), np.array([1], dtype=np.uint8)])
        ev = [k for k in events(row) if k > k0 + 2]
        pairs += 1
        if ev:
            retrig += 1
            hit = True
            latest_rel = max(latest_rel, p * ev[-1] - m)
    seeds_hit += hit
print(f"drive {sys.argv[1]}: W={W}, N={N} seeds ({unsettled} skipped as unsettled by block {BLOCKS-40}), m in {W+1}..{W+MMAX}")
print(f"  (seed, m) pairs re-triggering: {retrig}/{pairs} = {retrig/pairs:.3f}; seeds re-triggered by some m: {seeds_hit}/{N-unsettled}; latest re-trigger time minus m: {latest_rel}")
