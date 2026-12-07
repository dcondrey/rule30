"""Bit-sliced wedge count M(t): the weight of the centre cell s(t,0) over the 2^t wedge solutions.

M(t) = #{ assignments of cells -t+1..t : s(t,0) = 1 and s(u,t-u) = 0 for u = 0..t-1 }, all other cells 0.
Left-permutivity makes the t conditions s(u,t-u) = 0 a triangular system: condition u fixes the cell
y_{t-2u} as a function of the cells to its right, so the solutions are parametrised by the t free cells
y_{t-1}, y_{t-3}, ..., y_{-t+1} (wedge_reduction.py, reduction R5). Here all 2^t parametrisations are
processed at once, 64 per uint64 word, so one Rule 30 step on one cell is one vectorised expression.

usage: wedge_bitsliced.py T_MAX [T_MIN]        prints t, M(t), parity, seconds; appends to wedge-bitsliced.json
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "wedge-bitsliced.json"
PAT = [0xAAAAAAAAAAAAAAAA, 0xCCCCCCCCCCCCCCCC, 0xF0F0F0F0F0F0F0F0,
       0xFF00FF00FF00FF00, 0xFFFF0000FFFF0000, 0xFFFFFFFF00000000]


def free_cell(k, nwords, j0=0):
    """Bit k of the assignment index, packed 64 per word, for words j0 .. j0+nwords-1."""
    if k < 6:
        return np.full(nwords, PAT[k], dtype=np.uint64)
    j = np.arange(j0, j0 + nwords, dtype=np.uint64)
    return np.where((j >> np.uint64(k - 6)) & np.uint64(1) == 1, np.uint64(0xFFFFFFFFFFFFFFFF), np.uint64(0)).astype(np.uint64)


def step(row, lo, hi):
    """Rule 30 on cells lo..hi (dict position -> packed array), cells outside treated as 0."""
    z = None
    out = {}
    for p in range(lo, hi + 1):
        left = row.get(p - 1)
        mid = row.get(p)
        right = row.get(p + 1)
        if z is None:
            z = np.zeros_like(next(iter(row.values())))
        left = z if left is None else left
        mid = z if mid is None else mid
        right = z if right is None else right
        out[p] = left ^ (mid | right)
    return out


CHUNK_WORDS = 1 << 22                                                        # 2^28 assignments per chunk


def wedge_count(t):
    n = 1 << t
    total_words = max(1, n // 64)
    return sum(wedge_chunk(t, j0, min(CHUNK_WORDS, total_words - j0)) for j0 in range(0, total_words, CHUNK_WORDS))


def wedge_chunk(t, j0, nwords):
    n = 1 << t
    row = {p: np.zeros(nwords, dtype=np.uint64) for p in range(-t, t + 1)}   # cells -t..t at time 0
    for k in range(1, t + 1):                                                 # v_k = y_{t+1-2k}, k = 1..t
        fc = free_cell(k - 1, nwords, j0)
        if t < 6:                                                              # fewer than 64 assignments: mask the top
            fc = fc & np.uint64((1 << n) - 1)
        row[t + 1 - 2 * k] = fc
    # Condition u fixes y_{t-2u}: s(u,t-u) with y_{t-2u} = 0 equals the value y_{t-2u} must take.
    for u in range(t):
        p = t - 2 * u
        row[p] = np.zeros(nwords, dtype=np.uint64)
        cur = {q: row[q] for q in range(p, t + 1)}                            # cone of (u, t-u) at time 0
        for v in range(1, u + 1):
            cur = step(cur, p + v, t - v)
        row[p] = cur[t - u] if u > 0 else row[t]                               # u = 0: s(0,t) = y_t itself
        if u == 0:
            row[t] = np.zeros(nwords, dtype=np.uint64)
    cur = dict(row)
    for v in range(1, t + 1):
        cur = step(cur, -(t - v), t - v)
    bits = cur[0]
    if t < 6:
        bits = bits & np.uint64((1 << n) - 1)
    return int(sum(int(x).bit_count() for x in bits.tolist()))


if __name__ == "__main__":
    tmax = int(sys.argv[1])
    tmin = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    results = json.loads(OUT.read_text()) if OUT.exists() else []
    done = {r["t"] for r in results}
    for t in range(tmin, tmax + 1):
        if t in done:
            continue
        t0 = time.time()
        m = wedge_count(t)
        dt = time.time() - t0
        results.append({"t": t, "M": m, "odd": m % 2 == 1, "seconds": round(dt, 2)})
        OUT.write_text(json.dumps(sorted(results, key=lambda r: r["t"]), indent=1) + "\n")
        print(f"t={t:2d} M(t)={m} odd={m % 2 == 1} ({dt:.1f}s)", flush=True)
