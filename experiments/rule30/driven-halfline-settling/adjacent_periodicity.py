"""Are columns 1..k of the driven half-line eventually periodic, for every finite seed?

If columns 1 and 2 of RHP(R, c) are eventually periodic for every finite R, then a
nonzero finite row with c as its eventual centre column would have two adjacent
eventually periodic columns, which Jen 1990 / Kopra 2023 Thm 3.5 forbids.  That is a
shorter route to the per-word exclusion than the zero-set one and does not use the
pin at all.  This measures the minimal eventual period of the column-1..k window
sequence, over seeds of several widths, exhaustively where affordable and sampled
beyond.
"""
from __future__ import annotations
import argparse, collections, json, random, time
from halfline import step


def window_period(ww, rule, R, W, T, k, warmup, qmax):
    p = len(ww)
    mask = (1 << (T + W + 2)) - 1
    km = (1 << k) - 1
    S = R
    seq = []
    for t in range(T):
        if t >= warmup:
            seq.append(S & km)
        S = step(S, ww[t % p], rule, mask)
    tail = seq[len(seq) // 2:]
    for q in range(1, qmax + 1):
        if len(tail) < 10 * q:
            return None
        if all(tail[i] == tail[i + q] for i in range(len(tail) - q)):
            return q
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--words", default="0111,0011,0001")
    ap.add_argument("--rule", type=int, default=30)
    ap.add_argument("--widths", default="10,12,14,16,20,24,32")
    ap.add_argument("--ks", default="1,2,4,6")
    ap.add_argument("-T", type=int, default=1600)
    ap.add_argument("--warmup", type=int, default=800)
    ap.add_argument("--qmax", type=int, default=64)
    ap.add_argument("--sample", type=int, default=2048)
    ap.add_argument("--json", default="adjacent-periodicity.json")
    a = ap.parse_args()
    rows = []
    t0 = time.time()
    for w in a.words.split(","):
        ww = tuple(int(c) for c in w)
        for W in [int(x) for x in a.widths.split(",")]:
            N = 1 << W
            pool = (range(N) if N <= a.sample
                    else random.Random(20260930).sample(range(N), a.sample))
            pool = list(pool)
            for k in [int(x) for x in a.ks.split(",")]:
                got = {R: window_period(ww, a.rule, R, W, a.T, k, a.warmup, a.qmax)
                       for R in pool}
                # a seed with no period at this horizon is re-run at four times it
                # before being reported, so that a slow settler is not mistaken for
                # an aperiodic witness
                resolved, unresolved = {}, 0
                for R, q in list(got.items()):
                    if q is None:
                        q2 = window_period(ww, a.rule, R, W, 4 * a.T, k,
                                           2 * a.warmup, 16 * a.qmax)
                        got[R] = q2
                        if q2 is None:
                            unresolved += 1
                        if len(resolved) < 8:
                            resolved[str(R)] = q2
                per = collections.Counter(got.values())
                none = per.pop(None, 0)
                rows.append({"w": w, "W": W, "k": k, "seeds": len(pool),
                             "slow_settlers_resolved": resolved,
                             "slow_settlers_unresolved": unresolved,
                             "exhaustive": N <= a.sample,
                             "periods": {str(q): n for q, n in sorted(per.items())},
                             "no_period_le_qmax": none, "qmax": a.qmax})
                print(f"w={w} W={W:2d} k={k}: periods "
                      f"{dict(sorted(per.items()))}  none<=qmax {none}"
                      f"  rechecked {len(resolved)} shown, unresolved {unresolved}"
                      f"  [{time.time()-t0:.0f}s]", flush=True)
    json.dump({"T": a.T, "warmup": a.warmup, "rows": rows},
              open(a.json, "w"), indent=1)
    print("wrote", a.json)


if __name__ == "__main__":
    main()
