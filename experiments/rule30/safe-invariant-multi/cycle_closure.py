"""Forward closure of a seed's late window states under every 4-cell exterior, per target pattern.

For seed R (observed eventual pattern v) and window L: starts = L-prefixes at block times in
[T-1000, T). Close under block(., z) for all 16 z. Every reached state must carry pattern v (x_1 at
the zero phases inside the block, computed for each z). Variant 'pure' explores everything;
variant 'pruned' does not expand a state whose 24-prefix lies in S_v^24 (S_v^24 is closed and its
next 24-prefix depends only on cells 1..28, inside window + exterior for L >= 24), so the explored
set union lift(S_v^24) is closed. Outcome SAFE (closed, all pattern v), UNSAFE (a state with
another pattern), or TOO_BIG (cap). Writes closure_<word>_W<W>.json.
"""
import sys, json, time
import numpy as np
from multiprocessing import Pool
from common import WORDS, ZERO, step, block, pattern_of

word, W = sys.argv[1], int(sys.argv[2])
WINDOWS = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else [28, 30, 32, 34, 36]
T, CAP = 4000, 3_000_000
drive, zero = WORDS[word], ZERO[word]
LAB24 = np.load(f"labels_{word}_L24.npy")
M24 = (1 << 24) - 1

def late_rows(R):
    row = R; out = []
    for t in range(T):
        if t % 4 == 0 and t >= T - 1000: out.append(row)
        row = step(row, drive[t % 4], R.bit_length() + t + 3)
    return out

def closure(starts, L, v, pruned):
    seen = set(starts); stack = list(starts)
    while stack:
        u = stack.pop()
        if pruned and LAB24[u & M24] == v: continue
        for z in range(16):
            w, x1 = block(u, z, L, drive)
            if pattern_of(x1, zero) != v: return "UNSAFE", len(seen), seen
            if w not in seen:
                seen.add(w); stack.append(w)
                if len(seen) > CAP: return "TOO_BIG", len(seen), None
    return "SAFE", len(seen), seen

def one(args):
    R, v = args
    rows = late_rows(R); res = {}
    for variant in ("pure", "pruned"):
        res[variant] = []
        for L in WINDOWS:
            st = {r & ((1 << L) - 1) for r in rows}
            status, n, _ = closure(st, L, v, variant == "pruned")
            res[variant].append(dict(L=L, cycle_states=len(st), status=status, size=n))
            if status == "SAFE": break
    return R, v, res

if __name__ == "__main__":
    t0 = time.time()
    misses = json.load(open(f"entry_{word}_W{W}.json"))["L24"]["misses"]
    with Pool(4) as p: rows = p.map(one, [tuple(m) for m in misses], chunksize=1)
    out = dict(word=word, W=W, windows=WINDOWS, cap=CAP, n=len(rows), seeds=[])
    for variant in ("pure", "pruned"):
        first = {}
        for R, v, res in rows:
            ok = [r["L"] for r in res[variant] if r["status"] == "SAFE"]
            first[R] = ok[0] if ok else None
        out[f"{variant}_smallest_window_counts"] = {str(k): sum(1 for x in first.values() if x == k) for k in WINDOWS + [None]}
        out[f"{variant}_uncertified"] = [R for R, x in first.items() if x is None]
    out["seeds"] = [dict(R=R, v=v, **res) for R, v, res in rows]
    out["seconds"] = round(time.time() - t0, 1)
    json.dump(out, open(f"closure_{word}_W{W}.json", "w"), indent=1)
    print(json.dumps({k: x for k, x in out.items() if k != "seeds"}), flush=True)
