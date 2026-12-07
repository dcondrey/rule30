"""Does the forgetting onset stay bounded as the seed gets wider?

For each width W, the quantity measured is the last time in Z(c) at which column 1
of RHP(R, c) differs from column 1 of RHP(empty, c), maximised over every seed of
width at most W.  A bounded-onset capture proof can exist only if that maximum
stops growing; a maximum growing with W rules the whole family of bounded
certificates out and says what the growth rate is instead.
"""
from __future__ import annotations
import argparse, json, random, time
from halfline import step


def last_dis_Z(ww, rule, R, W, T):
    p = len(ww)
    mask = (1 << (T + W + 2)) - 1
    A, B = R, 0
    last = None
    for t in range(T):
        c = ww[t % p]
        d = A ^ B
        if c == 0 and (d & 1):
            last = t
        if d == 0:
            break
        if (d & -d).bit_length() > (T - t) + 1:
            break
        A = step(A, c, rule, mask)
        B = step(B, c, rule, mask)
    return last


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--words", default="0111,0011,0001")
    ap.add_argument("--widths", default="4,6,8,10,12,14,16,18,20")
    ap.add_argument("--rule", type=int, default=30)
    ap.add_argument("-T", type=int, default=4096)
    ap.add_argument("--sample", type=int, default=4096,
                    help="exhaustive when 2^W <= sample, else this many random seeds")
    ap.add_argument("--json", default="capture-onset.json")
    a = ap.parse_args()
    rows = []
    t0 = time.time()
    for w in a.words.split(","):
        ww = tuple(int(c) for c in w)
        for W in [int(x) for x in a.widths.split(",")]:
            N = 1 << W
            if N <= a.sample:
                pool, kind = range(N), "exhaustive"
            else:
                pool = random.Random(20260930).sample(range(N), a.sample)
                kind = f"{a.sample} sampled"
            vals = [last_dis_Z(ww, a.rule, R, W, a.T) for R in pool]
            seen = [v for v in vals if v is not None]
            mx = max(seen) if seen else None
            atT = sum(1 for v in seen if v >= a.T - 4 * len(ww))
            rows.append({"w": w, "W": W, "seeds": len(vals), "kind": kind,
                         "max_last_dis_Z": mx,
                         "mean_last_dis_Z": round(sum(seen) / len(seen), 1) if seen else None,
                         "seeds_still_disagreeing_near_T": atT})
            print(f"w={w} W={W:2d} ({kind:>14s}): max last disagreement on Z "
                  f"{mx}  mean {rows[-1]['mean_last_dis_Z']}  near T {atT}"
                  f"  [{time.time()-t0:.0f}s]", flush=True)
    json.dump({"T": a.T, "rule": a.rule, "rows": rows}, open(a.json, "w"), indent=1)
    print("wrote", a.json)


if __name__ == "__main__":
    main()
