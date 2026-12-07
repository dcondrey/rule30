"""Per-block absorption hazard of family entry over all seeds of width w at 0001, and the extreme-value prediction.

For every seed of width w (x_w = 1), the entry block into D^m Z or 0 D^m Z (realised-row form). S_w(n) = number of
seeds with entry block > n. If entry were memoryless with hazard h beyond a transient, log S_w(n) would be linear with
slope -h, and the latest entry over 2^(w-1) seeds would grow by about ln 2 / h blocks per unit of width.
Usage: uv run --no-project python hazard.py WLO WHI [workers]   -> prints per-width lines, writes hazard.json
"""
import json, math, os, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from exact_fw import member, step, drive


def run(args):
    lo, hi, T = args
    ent = []
    for s in range(lo, hi):
        row = s; e = -1
        for t in range(0, T + 1):
            if t % 4 == 0 and member(row) is not None:
                e = t // 4; break
            row = step(row, drive[t % 4])
        ent.append(e)
    return ent


def main():
    wlo, whi = int(sys.argv[1]), int(sys.argv[2]); workers = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    out = {}
    with Pool(workers) as pool:
        for w in range(wlo, whi + 1):
            lo, hi = 1 << (w - 1), 1 << w; n = hi - lo; chunk = max(1, n // (workers * 8))
            ent = [e for part in pool.map(run, [(a, min(a + chunk, hi), 8000) for a in range(lo, hi, chunk)], chunksize=1) for e in part]
            assert min(ent) >= 0
            mx = max(ent); S = [0] * (mx + 2)
            for e in ent: S[e] += 1
            for k in range(mx, -1, -1): S[k] += S[k + 1]          # S[k] = #entry >= k ; survivors beyond n = S[n+1]
            surv = lambda k: S[k + 1]
            q = lambda p: next(k for k in range(mx + 1) if surv(k) <= (1 - p) * n)
            n50, n90, n99 = q(.5), q(.9), q(.99)
            # tail hazard: least-squares slope of log S over n90..mx-5 (where S >= 5)
            xs = [k for k in range(n90, mx + 1) if surv(k) >= 5]; ys = [math.log(surv(k)) for k in xs]
            mb = sum(xs) / len(xs); my = sum(ys) / len(ys)
            h = -sum((x - mb) * (y - my) for x, y in zip(xs, ys)) / sum((x - mb) ** 2 for x in xs)
            # hazard directly: mean over the tail of (S(n)-S(n+1))/S(n)
            hz = [ (surv(k) - surv(k + 1)) / surv(k) for k in range(n90, mx) if surv(k) >= 20]
            hd = sum(hz) / len(hz) if hz else float("nan")
            out[w] = dict(seeds=n, n50=n50, n90=n90, n99=n99, max=mx, h_fit=h, h_direct=hd, blocks_per_bit=math.log(2) / h,
                          S=[surv(k) for k in range(0, mx + 1, 5)])
            print(f"w={w:2d}: entry quantiles .5/.9/.99 = {n50}/{n90}/{n99}, max {mx}; tail hazard fit {h:.4f} (direct {hd:.4f}) per block "
                  f"-> ln2/h = {math.log(2)/h:5.1f} blocks per bit; predicted max growth from w-1 bits: {(w-1)*math.log(2)/h:6.1f}", flush=True)
    json.dump(out, open(f"{HERE}/hazard.json", "w"), indent=1)


if __name__ == "__main__":
    main()
