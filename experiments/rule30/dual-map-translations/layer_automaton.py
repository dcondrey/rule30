"""Exact transition structure of the period-two boundary layer.

Layer states: the 8-cell windows (cells 1..8) seen at in-regime zero times
of long epochs (sampled, then closed under the exact dynamics).  From a
state s and incoming cells (x_9, x_10), two steps under the drive 0 then 1
determine cells 1..8 at the next zero time exactly (cell 8 reads cells up
to 10).  The table lists, for each state and each of the four inputs, the
successor window and whether it is a layer state; the regime continues
exactly while the successor stays in the layer.

Run:  uv run --no-project python layer_automaton.py
"""
import itertools
import numpy as np
from collections import Counter

drive = [0, 1]


def two_steps(cells):
    row = list(cells)
    for b in drive:
        row = [(b if i == 0 else row[i - 1]) ^ (row[i] | row[i + 1]) for i in range(len(row) - 1)]
    return row


# seed the layer from random tails: windows at zero times whose last 14 responses are the period-7 regime
rng = np.random.default_rng(17)
N, KMAX = 1 << 14, 200
T = 2 * KMAX
rows = rng.integers(0, 2, size=(N, T + 3), dtype=np.uint8)
resp = np.zeros((N, KMAX), dtype=np.uint8)
win = np.zeros((N, KMAX, 8), dtype=np.uint8)
k = 0
for t in range(T):
    b = drive[t % 2]
    if b == 0:
        resp[:, k] = rows[:, 0]
        win[:, k] = rows[:, :8]
        k += 1
    left = np.concatenate([np.full((N, 1), b, dtype=np.uint8), rows[:, :-1]], axis=1)
    right = np.concatenate([rows[:, 1:], np.zeros((N, 1), dtype=np.uint8)], axis=1)
    rows = left ^ (rows | right)
pat = np.array([0, 1, 0, 0, 0, 0, 1], dtype=np.uint8)
rots = np.stack([np.roll(pat, r) for r in range(7)])
layer = Counter()
for k in range(20, KMAX):
    seg = resp[:, k - 20:k + 1]
    ok = np.zeros(N, dtype=bool)
    for r in range(7):
        patt = np.tile(rots[r], 4)[:21]
        ok |= (seg == patt[None, :]).all(axis=1)
    for i in np.flatnonzero(ok):
        layer[tuple(int(v) for v in win[i, k])] += 1
states = sorted(layer, key=lambda s: -layer[s])
print(f"sampled layer states (8-cell windows at zero times after 21 regime responses): {len(states)}")
S = set(states)
print("state       count  | input x9x10 -> successor (in layer?)")
exits = Counter()
for s in states:
    line = []
    for x9, x10 in itertools.product((0, 1), repeat=2):
        succ = []
        for x11, x12 in itertools.product((0, 1), repeat=2):   # cells 11, 12 do not affect cells 1..8 in two steps; check that
            succ.append(tuple(two_steps(list(s) + [x9, x10, x11, x12])[:8]))
        assert len(set(succ)) == 1
        nxt = succ[0]
        inl = nxt in S
        if not inl:
            exits[(s, (x9, x10), nxt)] += 1
        line.append(f"{x9}{x10}->{''.join(map(str, nxt))}{'*' if inl else ' '}")
    print(f"{''.join(map(str, s))}  {layer[s]:6d} | " + "  ".join(line))
print(f"\nexit transitions (state, input) with successor outside the layer: {len(exits)}")
