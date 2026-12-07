"""C1: does rho_empty(c) restricted to Z(c) settle?  All words, all phases."""
from __future__ import annotations
import argparse, json, time
from halfline import run_halfline, min_eventual_period, necklaces, phases, RULES


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pmin", type=int, default=2)
    ap.add_argument("--pmax", type=int, default=8)
    ap.add_argument("-T", type=int, default=1 << 16)
    ap.add_argument("--rules", default="30,210,90")
    ap.add_argument("--json", default="census-settling.json")
    a = ap.parse_args()
    rules = [int(x) for x in a.rules.split(",")]
    rows = []
    t0 = time.time()
    for rule in rules:
        for p in range(a.pmin, a.pmax + 1):
            for w in necklaces(p):
                for ww in phases(w):
                    qmax = max(512 * p, 4096)
                    col1 = run_halfline(lambda t, ww=ww, p=p: ww[t % p],
                                        a.T, rule, 1)[0]
                    z = [col1[t] for t in range(a.T) if ww[t % p] == 0]
                    rows.append({
                        "rule": rule, "p": p, "w": "".join(map(str, ww)),
                        "n_Z": len(z), "ones_Z": sum(z),
                        "period_Z": min_eventual_period(z, qmax),
                        "period_all": min_eventual_period(col1, qmax),
                        "qmax": qmax,
                        "last_one_Z": max((i for i, b in enumerate(z) if b),
                                          default=None),
                    })
            cur = [r for r in rows if r["rule"] == rule and r["p"] == p]
            ns = [r for r in cur if r["period_Z"] is None]
            print(f"rule {rule:3d} p={p}: {len(cur):4d} (word,phase)  "
                  f"settle_Z {len(cur)-len(ns):4d}  none<=qmax {len(ns):4d}  "
                  f"[{time.time()-t0:.0f}s]", flush=True)
    json.dump({"T": a.T, "rules": rules, "rows": rows},
              open(a.json, "w"), indent=1)
    print("wrote", a.json)


if __name__ == "__main__":
    main()
