"""Exact f(w) for small widths: every seed of width w (x_w = 1), last event block and family-entry block, by the
realised-row form of Lemma E (the seed's own cells beyond the strip exist, so no window condition is needed).
Usage: uv run --no-project python exact_fw.py WMAX [workers]   -> prints one line per width, writes exact_fw.json beside it
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
from multiprocessing import Pool
ROOT = "experiments/rule30"
drive = (0, 0, 0, 1)
CAPS = {c["name"]: c for c in json.load(open(f"{ROOT}/safe-invariant-multi/caps.json"))}
Zs = frozenset(2 * u for u in CAPS["X"]["states"]); LZ = 15; D = 0b0000100

def step(row, c):
    return ((row << 1) | c) ^ (row | (row >> 1))

def member(row):
    for pre0 in (0, 1):
        r = row
        if pre0:
            if r & 1: continue
            r >>= 1
        m = 0
        while True:
            if (r & ((1 << LZ) - 1)) in Zs: return m
            if (r & 127) != D: break
            r >>= 7; m += 1
    return None

def run(args):
    lo, hi, T = args
    best_last, arg_last, best_entry, arg_entry, never = -1, -1, -1, -1, 0
    for s in range(lo, hi):
        row = s; last = -1; entry = -1
        for t in range(0, T + 1):
            if t % 4 == 0:
                if (row & 15) == 0b1110: last = t // 4
                if member(row) is not None: entry = t // 4; break
            row = step(row, drive[t % 4])
        if entry < 0: never += 1
        if last > best_last: best_last, arg_last = last, s
        if entry > best_entry: best_entry, arg_entry = entry, s
    return best_last, arg_last, best_entry, arg_entry, never

def census_exact(Wmax, workers=8, T=8000):
    out = {}
    with Pool(workers) as pool:
        for w in range(1, Wmax + 1):
            lo, hi = 1 << (w - 1), 1 << w
            n = hi - lo; chunk = max(1, n // (workers * 8))
            parts = pool.map(run, [(a, min(a + chunk, hi), T) for a in range(lo, hi, chunk)], chunksize=1)
            bl = max(parts, key=lambda p: p[0]); be = max(parts, key=lambda p: p[2])
            out[w] = dict(f=bl[0], arg_f=bl[1], entry_max=be[2], arg_entry=be[3], never=sum(p[4] for p in parts))
            print(f"  width {w:2d}: {n:7d} seeds, never entered {out[w]['never']}, f({w}) = {bl[0]:3d} (seed {bl[1]}), max entry block {be[2]:3d} (seed {be[3]}), 16w = {16 * w}, f <= 16w: {bl[0] <= 16 * w}", flush=True)
    return out

if __name__ == "__main__":
    W = int(sys.argv[1]) if len(sys.argv) > 1 else 18
    wk = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    res = census_exact(W, wk)
    json.dump(res, open(f"{HERE}/exact_fw.json", "w"), indent=1)
