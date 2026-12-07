"""Independent check of the 001 phase-zero theorem with the eight-entry Rule 30 table on per-cell Boolean arrays.

Usage: uv run --offline --no-project --with numpy python verify_001.py
No integer shift encoding is used. Cell j (1-based) of a row is a Boolean array over all 2^25 assignments of
cells 1..25; the boundary cell 0 is the drive 001 (x_0(t) = 1 iff t mod 3 == 2). Checks:
 (1) x_1(24) = 0 for every assignment, and x_1(21) takes both values (so 24 is the least multiple of 3 that works);
 (2) the set A = {x_1 = 0, (x_2, x_3, x_4) != 000} is mapped into itself by three updates for all 7 cells;
 (3) on A, x_1(1) = x_2(0) and x_1(3) = 0;
 (4) the law of the free bit on A: x_2(3) = [x_3 = 0] or [x_2 = 1 and x_4 = x_5 = 0].
Writes verify_001.json.
"""
import json
import numpy as np

TABLE = {(a, b, c): (30 >> (4 * a + 2 * b + c)) & 1 for a in (0, 1) for b in (0, 1) for c in (0, 1)}


def rule(l, c, r):
    out = np.zeros_like(c)
    for (a, b, d), v in TABLE.items():
        if v:
            out |= (l == a) & (c == b) & (r == d)
    return out


def drive(t):
    return [0, 0, 1][t % 3]


def evolve(cells, T):
    """cells: list of Boolean arrays for cells 1..n. Returns x_1 at each time 0..T (cells beyond n are unknown,
    so only cells 1..n-t are exact at time t)."""
    x1 = [cells[0].copy()]
    cur = cells
    for t in range(T):
        n = len(cur)
        left = [np.full_like(cur[0], bool(drive(t)))] + cur[:-1]
        new = [rule(left[j], cur[j], cur[j + 1]) for j in range(n - 1)]
        cur = new
        x1.append(cur[0].copy())
    return x1, cur


N = 25
idx = np.arange(1 << N, dtype=np.uint32)
cells = [((idx >> j) & 1).astype(bool) for j in range(N)]
x1, _ = evolve(cells, 24)
res = {}
res["x1_24_values"] = sorted(set(np.unique(x1[24]).tolist()))
res["x1_21_values"] = sorted(set(np.unique(x1[21]).tolist()))
assert res["x1_24_values"] == [False] and res["x1_21_values"] == [False, True]
del x1, cells
# (2)-(4) on 7 cells (4 prefix + 3 exterior), exact for cells 1..4 after 3 updates
M = 7
idx = np.arange(1 << M, dtype=np.uint32)
cells = [((idx >> j) & 1).astype(bool) for j in range(M)]
inA = (~cells[0]) & (cells[1] | cells[2] | cells[3])
cur = cells; hist = [cur]
for t in range(3):
    left = [np.full_like(cur[0], bool(drive(t)))] + cur[:-1]
    cur = [rule(left[j], cur[j], cur[j + 1]) for j in range(len(cur) - 1)]
    hist.append(cur)
after = hist[3]
inA_after = (~after[0]) & (after[1] | after[2] | after[3])
res["A_closed"] = bool(np.all(inA_after[inA]))
res["phase1_sample_equals_x2"] = bool(np.all(hist[1][0][inA] == cells[1][inA]))
res["phase0_sample_zero_after_block"] = bool(np.all(~after[0][inA]))
law = (~cells[2]) | (cells[1] & ~cells[3] & ~cells[4])
res["free_bit_law"] = bool(np.all(after[1][inA] == law[inA]))
assert all(res[k] for k in ("A_closed", "phase1_sample_equals_x2", "phase0_sample_zero_after_block", "free_bit_law"))
res["x1_24_values"] = [int(v) for v in res["x1_24_values"]]
res["x1_21_values"] = [int(v) for v in res["x1_21_values"]]
print(json.dumps(res))
json.dump(res, open("verify_001.json", "w"), indent=1)
