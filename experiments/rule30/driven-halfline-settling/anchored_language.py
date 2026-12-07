"""The anchored near-boundary language, and whether it depends on the seed width.

The window anchored at column 1 is the only constrained object: factor complexity
saturates from column 9 outward.  This records, per drive phase and per width k,
the set of anchored windows occurring at late times over every seed of width at
most W, for two values of W, so that width-independence is visible rather than
assumed.  For the drive 0111 the two agree at every k run, and every window at
the zero-drive phase has x_1 = 0, which is exactly the settling claim.
"""
from __future__ import annotations
import argparse, json, time
from boundary_language import true_language


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--words", default="0111,0011,0001")
    ap.add_argument("--rule", type=int, default=30)
    ap.add_argument("--widths", default="12,14")
    ap.add_argument("--ks", default="2,3,4,5,6,7,8,10,12,14,16")
    ap.add_argument("-T", type=int, default=1000)
    ap.add_argument("--warmup", type=int, default=500)
    ap.add_argument("--json", default="anchored-language.json")
    a = ap.parse_args()
    rows = []
    t0 = time.time()
    for w in a.words.split(","):
        ww = tuple(int(c) for c in w)
        p = len(ww)
        per_W = {}
        for W in [int(x) for x in a.widths.split(",")]:
            sizes, x1zero, explicit = {}, {}, {}
            for k in [int(x) for x in a.ks.split(",")]:
                S = true_language(ww, a.rule, W, a.T, k, a.warmup)
                sizes[str(k)] = [len(s) for s in S]
                x1zero[str(k)] = [all((v & 1) == 0 for v in s) for s in S]
                if k == 4:
                    explicit[str(k)] = [sorted(format(v, "04b")[::-1] for v in s)
                                        for s in S]
            per_W[str(W)] = {"sizes": sizes, "x1_zero_by_phase": x1zero,
                             "explicit_k4": explicit}
        Ws = sorted(per_W)
        stable = all(per_W[Ws[0]]["sizes"] == per_W[W]["sizes"] for W in Ws)
        zero_phases = [i for i, c in enumerate(ww) if c == 0]
        zero_ok = all(per_W[W]["x1_zero_by_phase"][k][ph]
                      for W in Ws for k in per_W[W]["x1_zero_by_phase"]
                      for ph in zero_phases)
        rows.append({"w": w, "rule": a.rule, "T": a.T, "warmup": a.warmup,
                     "per_width": per_W, "width_independent": stable,
                     "x1_zero_at_every_zero_phase": zero_ok,
                     "zero_phases": zero_phases})
        print(f"w={w}: width-independent {stable};  x_1 = 0 at every zero phase "
              f"and every k: {zero_ok};  sizes at W={Ws[-1]} "
              f"{[per_W[Ws[-1]]['sizes'][k][0] for k in per_W[Ws[-1]]['sizes']]}"
              f"  [{time.time()-t0:.0f}s]", flush=True)
    json.dump({"rows": rows}, open(a.json, "w"), indent=1)
    print("wrote", a.json)


if __name__ == "__main__":
    main()
