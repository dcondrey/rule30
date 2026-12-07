"""Bad-event census: N(y) = #{k : bit0 G^k(y) = 1} before certified entry, last bad time, per width."""
import json, sys
from multiprocessing import Pool
from dev_lib import orbit


def work(rng):
    lo, hi = rng
    out = {}
    for y in range(lo, hi):
        rows, k, c = orbit(y)
        bad = [i for i, r in enumerate(rows) if r & 1]
        out[y] = (len(bad), bad[-1] if bad else -1, k)
    return out


if __name__ == "__main__":
    W = int(sys.argv[1])
    chunks = [(a, min(a + 4096, 1 << W)) for a in range(0, 1 << W, 4096)]
    res = {}
    with Pool(3) as p:
        for d in p.imap_unordered(work, chunks):
            res.update(d)
    summ = {}
    for w in range(1, W + 1):
        ys = range(1 << (w - 1), 1 << w)
        mx = max(res[y][0] for y in ys)
        lb = max(res[y][1] for y in ys)
        hist = {}
        for y in ys:
            hist[res[y][0]] = hist.get(res[y][0], 0) + 1
        summ[w] = dict(maxN=mx, argmax=[y for y in ys if res[y][0] == mx][:5], last_bad=lb,
                       arg_last=[y for y in ys if res[y][1] == lb][:3], hist=dict(sorted(hist.items())))
    print(json.dumps(summ, indent=1))
    with open(f"dev_census_W{W}.json", "w") as f:
        json.dump(dict(summary=summ, N={y: v[0] for y, v in res.items() if v[0] >= 8}), f)
