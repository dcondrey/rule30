"""C2: does the column-1 trace of RHP(R, c) forget R on Z(c)?

The full half-line states never coincide: the right front of a difference moves
right at speed one for all time (the unconditional front lemma).  Forgetting is
therefore a statement about column 1 only, and the quantity measured is the last
time in Z(c) at which column 1 of RHP(R, c) and RHP(empty, c) differ, together
with the drift of the leftmost differing column.

Radius one bounds the leftward speed of a difference by one cell per step, so
once the leftmost differing column exceeds the remaining time no further
column-1 disagreement is possible and the run stops early.  A pair still
disagreeing near T is reported as "disagreeing at T", never as "never forgets".
"""
from __future__ import annotations
import argparse, json, time
from halfline import step, necklaces, phases


def probe(ww, T: int, rule: int, init: int, wbits: int):
    p = len(ww)
    mask = (1 << (T + wbits + 2)) - 1
    A, B = init, 0
    last_dis = last_dis_Z = None
    n_Z = dis_Z = 0
    late_from = (3 * T) // 4
    late_n = late_dis = 0
    lead_last = None
    cut_t = None
    for t in range(T):
        c = ww[t % p]
        d = A ^ B
        if d & 1:
            last_dis = t
        if c == 0:
            n_Z += 1
            if d & 1:
                dis_Z += 1
                last_dis_Z = t
            if t >= late_from:
                late_n += 1
                if d & 1:
                    late_dis += 1
        if d == 0:
            cut_t = t
            break
        lead_last = (d & -d).bit_length()        # 1-based column, lowest bit
        if lead_last > (T - t) + 1:              # cannot reach column 1 by T
            cut_t = t
            break
        A = step(A, c, rule, mask)
        B = step(B, c, rule, mask)
    return {"init": init, "last_dis": last_dis, "last_dis_Z": last_dis_Z,
            "n_Z": n_Z, "dis_Z": dis_Z, "late_n": late_n, "late_dis": late_dis,
            "lead_last": lead_last, "cut_t": cut_t}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pmin", type=int, default=2)
    ap.add_argument("--pmax", type=int, default=8)
    ap.add_argument("-T", type=int, default=2048)
    ap.add_argument("--wbits", type=int, default=12)
    ap.add_argument("--nsample", type=int, default=0,
                    help="0 = exhaustive over all R of width <= wbits; otherwise this many R drawn uniformly without replacement, seed 20260930")
    ap.add_argument("--rules", default="30,210")
    ap.add_argument("--json", default="census-forgetting.json")
    a = ap.parse_args()
    rules = [int(x) for x in a.rules.split(",")]
    N = 1 << a.wbits
    if a.nsample:
        import random
        pool = random.Random(20260930).sample(range(N), a.nsample)
    else:
        pool = range(N)
    late_from = (3 * a.T) // 4
    rows = []
    t0 = time.time()
    for rule in rules:
        for p in range(a.pmin, a.pmax + 1):
            for w in necklaces(p):
                for ww in phases(w):
                    res = [probe(ww, a.T, rule, R, a.wbits) for R in pool]
                    late = [r for r in res
                            if r["last_dis_Z"] is not None
                            and r["last_dis_Z"] >= late_from]
                    lz = [r["last_dis_Z"] for r in res
                          if r["last_dis_Z"] is not None]
                    rows.append({
                        "rule": rule, "p": p, "w": "".join(map(str, ww)),
                        "n_R": len(res), "wbits": a.wbits, "late_from": late_from,
                        "n_late_disagree": len(late),
                        "max_last_dis_Z": max(lz) if lz else None,
                        "mean_last_dis_Z": round(sum(lz) / len(lz), 2) if lz else None,
                        "late_freq_Z": sorted({round(r["late_dis"] / r["late_n"], 4)
                                               for r in late if r["late_n"]}),
                        "late_lead_last": sorted({r["lead_last"] for r in late
                                                  if r["lead_last"] is not None})[:8],
                        "late_examples": [r["init"] for r in late[:5]],
                    })
            cur = [r for r in rows if r["rule"] == rule and r["p"] == p]
            bad = [r for r in cur if r["n_late_disagree"]]
            print(f"rule {rule:3d} p={p}: {len(cur):4d} (word,phase)  "
                  f"all-forget-before-{late_from} {len(cur)-len(bad):4d}  "
                  f"late-disagree {len(bad):4d}  [{time.time()-t0:.0f}s]",
                  flush=True)
    json.dump({"T": a.T, "wbits": a.wbits, "nsample": a.nsample,
           "rules": rules, "rows": rows},
              open(a.json, "w"), indent=1)
    print("wrote", a.json)


if __name__ == "__main__":
    main()
