"""The period-28 return motif: gaps (3,10,2,10,3) cyclically, 5 H visits per 28 blocks. For every
seed of width <= W: the longest run of consecutive gaps that follows the cyclic word, per width,
and how many H visits lie outside such runs. Writes adv_motif_W<W>.json. Usage: adv_motif.py W"""
import json
import sys
import time
from collections import Counter
from multiprocessing import Pool
from adv_returns import chain

CYC = (3, 10, 2, 10, 3)


def longest_cyclic(gaps):
    best = 0
    for i in range(len(gaps)):
        for off in range(5):
            n = 0
            while i + n < len(gaps) and gaps[i + n] == CYC[(off + n) % 5]:
                n += 1
            best = max(best, n)
    return best


def work(rng):
    best, hist = {}, Counter()
    for s in range(*rng):
        vis, _ = chain(s)
        ks = [k for k, _ in vis]
        g = [b - a for a, b in zip(ks, ks[1:])]
        L = longest_cyclic(g)
        w = s.bit_length()
        hist[L] += 1
        if L > best.get(w, (-1,))[0]:
            best[w] = (L, s, len(vis))
    return best, hist


if __name__ == "__main__":
    W = int(sys.argv[1])
    t0 = time.time()
    N, step = 1 << W, 1 << 14
    best, hist = {}, Counter()
    with Pool(3) as p:
        for b, h in p.imap_unordered(work, [(a, min(a + step, N)) for a in range(0, N, step)]):
            hist.update(h)
            for w, v in b.items():
                if v[0] > best.get(w, (-1,))[0]:
                    best[w] = v
    out = dict(W=W, cyclic_word=CYC, longest_motif_run_by_width={w: best[w] for w in sorted(best)},
               hist_longest_run=dict(sorted(hist.items())), seconds=round(time.time() - t0, 1))
    print(json.dumps(out))
    open("adv_motif_W%d.json" % W, "w").write(json.dumps(out, indent=1) + "\n")
