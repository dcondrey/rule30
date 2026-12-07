"""Is the period-7 response regime a periodic boundary layer?  Depth of periodicity near the wall.

For long epochs (>= MINLEN zero times) of the period-7 regime under 01, group
the in-regime zero times by response phase and count, for each width w, the
number of distinct w-cell windows (cells 1..w) seen per phase.  One window per
phase at width w means cells 1..w are periodic (period 14 in time) throughout
the regime.  Also lists the exit transitions (window before, window at exit).

Run:  uv run --no-project python boundary_layer.py [N] [KMAX] [MINLEN]
"""
import sys
from collections import Counter, defaultdict
import numpy as np

N = int(sys.argv[1]) if len(sys.argv) > 1 else 1 << 15
KMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 300
MINLEN = int(sys.argv[3]) if len(sys.argv) > 3 else 20
WMAX = 20
drive = [0, 1]
rng = np.random.default_rng(13)
T = 2 * KMAX
rows = rng.integers(0, 2, size=(N, T + 3), dtype=np.uint8)
resp = np.zeros((N, KMAX), dtype=np.uint8)
win = np.zeros((N, KMAX, WMAX), dtype=np.uint8)
k = 0
for t in range(T):
    b = drive[t % 2]
    if b == 0:
        resp[:, k] = rows[:, 0]
        win[:, k, :] = rows[:, :WMAX]
        k += 1
    left = np.concatenate([np.full((N, 1), b, dtype=np.uint8), rows[:, :-1]], axis=1)
    right = np.concatenate([rows[:, 1:], np.zeros((N, 1), dtype=np.uint8)], axis=1)
    rows = left ^ (rows | right)

pat = np.array([0, 1, 0, 0, 0, 0, 1], dtype=np.uint8)
rots = np.stack([np.roll(pat, r) for r in range(7)])
inreg = np.zeros((N, KMAX), dtype=bool)
phase = np.full((N, KMAX), -1, dtype=np.int8)
for k in range(6, KMAX):
    seg = resp[:, k - 6:k + 1]
    m = (seg[:, None, :] == rots[None, :, :]).all(axis=2)
    inreg[:, k] = m.any(axis=1)
    phase[:, k] = np.where(inreg[:, k], m.argmax(axis=1), -1)

per_phase = {w: defaultdict(set) for w in range(2, WMAX + 1)}
exits = Counter()
entries = Counter()
n_long = 0
for i in range(N):
    r = inreg[i]
    k = 6
    while k < KMAX:
        if r[k]:
            start = k
            while k < KMAX and r[k]:
                k += 1
            if k - start >= MINLEN:
                n_long += 1
                for kk in range(start + 7, k):         # skip the first 7 (window is still forming)
                    for w in range(2, WMAX + 1):
                        per_phase[w][int(phase[i, kk])].add(win[i, kk, :w].tobytes())
                entries[win[i, start, :10].tobytes()] += 1
                if k < KMAX:
                    exits[(win[i, k - 1, :12].tobytes(), win[i, k, :12].tobytes())] += 1
        else:
            k += 1
print(f"long epochs {n_long}")
print("width w: max over phases of distinct windows (1 means cells 1..w periodic in the regime)")
for w in range(2, WMAX + 1):
    mx = max(len(s) for s in per_phase[w].values())
    print(f"  w={w:2d}: {mx}", end=";")
print()
tot = sum(exits.values())
print(f"exit transitions (cells 1..12 before -> at exit), {len(exits)} distinct:")
for (a, b), c in exits.most_common(10):
    print(f"   {''.join(map(str, np.frombuffer(a, dtype=np.uint8)))} -> {''.join(map(str, np.frombuffer(b, dtype=np.uint8)))}  {c/tot:.3f}")
print(f"entry windows (cells 1..10 at the first in-regime zero time), {len(entries)} distinct; top:")
for a, c in entries.most_common(5):
    print(f"   {''.join(map(str, np.frombuffer(a, dtype=np.uint8)))}  {c/n_long:.3f}")
