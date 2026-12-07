"""Free-exterior window automaton: a sound deep test for zero-set shielding.

State: the first W cells of the right half-line, as a W-bit integer (bit i-1 is
cell i).  One step under drive bit b computes cells 1..W-1 exactly and cell W
from the unknown cell W+1 by branching on both values.  The set of states so
reached at time t contains every window realised by some infinite tail (over-
approximation), so if x_1 is single-valued over the set at a zero time t, it
is truly tail-independent there; if both values occur the test is
inconclusive.  Starting set: all windows extending the prefix u.

Prints, per (drive, u, W), the list of "possibly undetermined" zero times up
to DEPTH, truncated, and whether the list stopped growing.

Run:  uv run --no-project python window_automaton.py [W] [DEPTH]
"""
import sys
import numpy as np

W = int(sys.argv[1]) if len(sys.argv) > 1 else 16
DEPTH = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
CASES = [("01", "0101010"), ("001", "10101"), ("011", "10101"), ("0111", "10101"), ("01", ""), ("0111", "")]


def tables(W):
    s = np.arange(1 << W, dtype=np.int64)
    out = {}
    for b in (0, 1):
        for e in (0, 1):
            left = (s << 1) | b                         # cell i-1 for i = 1..W (cell 0 = drive)
            right = (s >> 1) | (e << (W - 1))           # cell i+1 for i = 1..W (cell W+1 = e)
            nxt = (left ^ (s | right)) & ((1 << W) - 1)
            out[(b, e)] = nxt
    return out


def run(drive, u, W, depth, tab):
    n = len(u)
    s = np.arange(1 << W, dtype=np.int64)
    reach = np.ones(1 << W, dtype=bool)
    for i, ch in enumerate(u):
        reach &= (((s >> i) & 1) == int(ch))
    undetermined = []
    for t in range(depth):
        b = drive[t % len(drive)]
        if b == 0:
            idx = np.flatnonzero(reach)
            vals = idx & 1
            if vals.min() != vals.max():
                undetermined.append(t)
        new = np.zeros_like(reach)
        idx = np.flatnonzero(reach)
        new[tab[(b, 0)][idx]] = True
        new[tab[(b, 1)][idx]] = True
        reach = new
    return undetermined, int(reach.sum())


if __name__ == "__main__":
    tab = tables(W)
    for d, u in CASES:
        drive = [int(ch) for ch in d]
        und, size = run(drive, u, W, DEPTH, tab)
        last = und[-1] if und else None
        print(f"drive {d:5s} u={u or '(empty)':8s} W={W} depth={DEPTH}: possibly-undetermined zero times = {len(und)}; "
              f"first {und[:12]}; last {last}; reachable set size at end {size}", flush=True)
