"""The kill test: does col_1 lock for every periodic drive?"""
from __future__ import annotations
import argparse, json, time
from driven import run_halfline, min_eventual_period, necklaces


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rule", type=int, default=30)
    ap.add_argument("--pmin", type=int, default=2)
    ap.add_argument("--pmax", type=int, default=8)
    ap.add_argument("-T", type=int, default=50000)
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    rows, nolock = [], []
    t0 = time.time()
    for p in range(a.pmin, a.pmax + 1):
        for w in necklaces(p):
            qmax = max(2 * p * 256, 4096)
            seq = run_halfline(lambda t, w=w, p=p: w[t % p], a.T, a.rule,
                               ncols=1)[0]
            q = min_eventual_period(seq, qmax)
            rec = {"p": p, "w": "".join(map(str, w)), "period": q,
                   "qmax": qmax}
            rows.append(rec)
            if q is None:
                nolock.append(rec)
        done = [r for r in rows if r["p"] == p]
        locked = [r for r in done if r["period"] is not None]
        pers = sorted({r["period"] for r in locked})
        print(f"rule {a.rule} p={p:2d}: {len(done):3d} words, locked "
              f"{len(locked):3d}, NO LOCK {len(done)-len(locked):3d}   "
              f"periods {pers[:12]}{'...' if len(pers)>12 else ''}"
              f"   [{time.time()-t0:.0f}s]", flush=True)
    print(f"\nTOTAL no-lock words: {len(nolock)}")
    for r in nolock[:10]:
        print("   ", r)
    if a.json:
        with open(a.json, "w") as f:
            json.dump({"rule": a.rule, "T": a.T, "rows": rows}, f, indent=1)


if __name__ == "__main__":
    main()
