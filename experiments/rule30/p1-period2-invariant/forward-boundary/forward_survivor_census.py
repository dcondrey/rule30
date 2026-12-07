"""Forward boundary census by survivor-only branching.
Level L (even): all partial seeds on positions -L..-1 that satisfy (L1) at even steps k = 0 .. L/2 - 1
(the condition at step k depends only on positions -(2k+2)..-1).  Extending by two bits keeps exactly
half (one bit forced by left-permutivity), so level L has 2^(L/2 + 1) seeds.  For width w the words with
leftmost 1 at -w are read off level L = w rounded up to even, then run forward as finite seeds through
the free-running phase.  Reports M(w) = max even steps survived, the free-phase profile and the argmax."""
import sys
import numpy as np

def simulate(rows, t_from, t_to):
    """rows: (N, L) cells at positions -L..-1 at time t_from, zeros beyond; advance to t_to."""
    row = rows
    for t in range(t_from, t_to):
        N, L = row.shape
        ext = np.zeros((N, L + 2), dtype=np.uint8)
        ext[:, 1:L + 1] = row
        ext[:, L + 1] = t % 2
        prev_left = np.zeros((N, L + 1), dtype=np.uint8); prev_left[:, 1:] = ext[:, 0:L]
        row = prev_left ^ (ext[:, 0:L + 1] | ext[:, 1:L + 2])
    return row

def condition(row):
    return row[:, -2] != row[:, -1]

W_MAX = int(sys.argv[1]) if len(sys.argv) > 1 else 28
EXTRA_CAP = 80
level = np.array([[0, 1], [1, 0]], dtype=np.uint8)   # L = 2 survivors of step k = 0
print("w | width-w words surviving the controllable phase | M(w) | free-phase survivor profile | argmax")
L = 2
while L <= W_MAX + 1:
    k = L // 2 - 1                      # conditions checked: steps 0..k, i.e. seeds are at time 2k
    if L >= 4:
        # extend previous level by two bits on the left and filter by the condition at step k
        prev = level
        ext = np.concatenate([np.repeat(np.array([[a, b] for a in (0, 1) for b in (0, 1)], dtype=np.uint8), len(prev), axis=0),
                              np.tile(prev, (4, 1))], axis=1)
        rows = simulate(ext, 0, 2 * k)
        keep = condition(rows)
        level = ext[keep]
        assert len(level) == 2 * len(prev), (L, len(level), len(prev))
    for w in (L - 1, L):
        if w < 2 or w > W_MAX: continue
        first_one = np.argmax(level == 1, axis=1)          # index of leftmost 1
        sel = level[first_one == (L - w)]
        if len(sel) == 0: continue
        rows = simulate(sel, 0, 2 * k)                        # state at time 2k (condition at k already holds)
        alive = np.ones(len(sel), dtype=bool)
        extra = np.zeros(len(sel), dtype=np.int32)
        profile = [len(sel)]
        t = 2 * k
        for j in range(1, EXTRA_CAP + 1):
            rows = simulate(rows, t, t + 2); t += 2
            ok = condition(rows) & alive
            extra[ok] += 1
            alive = ok
            profile.append(int(alive.sum()))
            if not alive.any(): break
        M = k + int(extra.max())
        arg = sel[np.argmax(extra)]
        word = "".join(str(int(x)) for x in arg[L - w:])
        capped = alive.any()
        print(f"w={w:2d} | {len(sel):8d} | M(w)={M:3d}{' (cap)' if capped else ''} | {profile} | {word}", flush=True)
    L += 2
