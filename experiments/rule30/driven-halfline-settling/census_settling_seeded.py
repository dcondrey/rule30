"""C2b: does rho_R(c) restricted to Z(c) settle for every finite R, not only
for R = empty?  This is (S) itself, restricted to widths <= WBITS.

Forgetting is only one route to it: a seed whose trace never rejoins the
empty-seed trace may still have a settling trace of its own.
"""
from __future__ import annotations
import argparse, json, time
from halfline import step, min_eventual_period, necklaces, phases


def trace_Z(ww, T: int, rule: int, init: int, wbits: int):
    p = len(ww)
    mask = (1 << (T + wbits + 2)) - 1
    R = init
    z = []
    for t in range(T):
        c = ww[t % p]
        if c == 0:
            z.append(R & 1)
        R = step(R, c, rule, mask)
    return z


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pmin", type=int, default=2)
    ap.add_argument("--pmax", type=int, default=4)
    ap.add_argument("-T", type=int, default=8192)
    ap.add_argument("--wbits", type=int, default=12)
    ap.add_argument("--words", default="",
                    help="comma-separated drive words; overrides --pmin/--pmax")
    ap.add_argument("--max-examples", dest="max_examples", type=int,
                    default=5, help="how many non-settling seeds to record")
    ap.add_argument("--rules", default="30,210")
    ap.add_argument("--json", default="census-settling-seeded.json")
    a = ap.parse_args()
    rules = [int(x) for x in a.rules.split(",")]
    N = 1 << a.wbits
    rows = []
    t0 = time.time()
    if a.words:
        groups = [(len(x), [tuple(int(ch) for ch in x)])
                  for x in a.words.split(",")]
    else:
        groups = [(p, [pw for w in necklaces(p) for pw in phases(w)])
                  for p in range(a.pmin, a.pmax + 1)]
    for rule in rules:
        for p, words in groups:
            qmax = max(512 * p, 4096)
            if True:
                for ww in words:
                    per, none_R = {}, []
                    for R in range(N):
                        q = min_eventual_period(trace_Z(ww, a.T, rule, R, a.wbits),
                                                qmax)
                        per[q] = per.get(q, 0) + 1
                        if q is None and len(none_R) < a.max_examples:
                            none_R.append(R)
                    rows.append({
                        "rule": rule, "p": p, "w": "".join(map(str, ww)),
                        "n_R": N, "qmax": qmax,
                        "n_none": per.get(None, 0),
                        "periods": sorted(k for k in per if k is not None),
                        "period_counts": {str(k): v for k, v in sorted(
                            per.items(), key=lambda kv: (kv[0] is None, kv[0]))},
                        "none_examples": none_R,
                    })
                    r = rows[-1]
                    print(f"rule {rule:3d} p={p} w={r['w']}: none<=qmax "
                          f"{r['n_none']:5d}/{N}  periods {r['periods'][:8]}"
                          f"  [{time.time()-t0:.0f}s]", flush=True)
    json.dump({"T": a.T, "wbits": a.wbits, "rules": rules, "rows": rows},
              open(a.json, "w"), indent=1)
    print("wrote", a.json)


if __name__ == "__main__":
    main()
