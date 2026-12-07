"""Spatial factor complexity of the driven half-line, by column band.

The anchored near-boundary language is tiny, so the natural question is whether
that is a boundary effect or a property of the row.  This counts the distinct
width-k factors occurring in a band of columns, over every seed of width at most W
and every late time, and reports the count against the 2^k ceiling.  A band whose
count saturates is a band where the row carries full complexity and no finite-state
argument anchored there can help; a band with slow growth is a structural handle.
"""
from __future__ import annotations
import argparse, json, time
from halfline import step


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--word", default="0111")
    ap.add_argument("--rule", type=int, default=30)
    ap.add_argument("-W", type=int, default=12)
    ap.add_argument("-T", type=int, default=800)
    ap.add_argument("--warmup", type=int, default=400)
    ap.add_argument("--ks", default="4,6,8,10,12")
    ap.add_argument("--bands", default="1,9,33,129")
    ap.add_argument("--bandwidth", type=int, default=8)
    ap.add_argument("--json", default="factor-complexity.json")
    a = ap.parse_args()
    ww = tuple(int(c) for c in a.word)
    p = len(ww)
    ks = [int(x) for x in a.ks.split(",")]
    bands = [int(x) for x in a.bands.split(",")]
    mask = (1 << (a.T + a.W + 2)) - 1
    seen = {(b, k): set() for b in bands for k in ks}
    states = list(range(1 << a.W))
    t0 = time.time()
    for t in range(a.T):
        if t >= a.warmup and t % p == 0:
            for s in states:
                for b in bands:
                    for k in ks:
                        km = (1 << k) - 1
                        for off in range(a.bandwidth):
                            seen[(b, k)].add((s >> (b - 1 + off)) & km)
        states = [step(s, ww[t % p], a.rule, mask) for s in states]
    rows = []
    for b in bands:
        line = []
        for k in ks:
            n = len(seen[(b, k)])
            line.append((k, n, 1 << k))
            rows.append({"band_start": b, "bandwidth": a.bandwidth, "k": k,
                         "factors": n, "ceiling": 1 << k,
                         "saturated": n == (1 << k)})
        print(f"columns {b}..{b + a.bandwidth - 1}: "
              + "  ".join(f"k={k}: {n}/{c}" for k, n, c in line)
              + f"   [{time.time()-t0:.0f}s]", flush=True)
    json.dump({"word": a.word, "rule": a.rule, "W": a.W, "T": a.T,
               "warmup": a.warmup, "rows": rows}, open(a.json, "w"), indent=1)
    print("wrote", a.json)


if __name__ == "__main__":
    main()
