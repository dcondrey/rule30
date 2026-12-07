"""C3 (density of ones in the driven half-line) and C4 (the latch, exhaustively).

C4 as an exhaustive local fact: a difference at site i+1 cannot propagate to
site i in one step when both trajectories have x_i = 1.  Checked over all
(x_{i-1}, x_i, x_{i+1}) pairs for every rule in the family, which is where the
mechanism hypothesis for (S2) meets the admissibility test.
"""
from __future__ import annotations
import argparse, json, time
from halfline import run_halfline, necklaces, phases, RULES

TABLE = {30: lambda p, q, r: p ^ (q | r),
         90: lambda p, q, r: p ^ r,
         210: lambda p, q, r: p ^ ((1 - q) & r)}


def latch_check():
    """For each rule: over all (p, q, r) and (p', q', r') with q = q' = 1,
    does r != r' ever change the output?  And with q = q' = 0?"""
    out = {}
    for rule, f in TABLE.items():
        blocked_q1 = blocked_q0 = True
        for p in (0, 1):
            for q in (0, 1):
                a, b = f(p, q, 0), f(p, q, 1)
                if a != b:
                    if q:
                        blocked_q1 = False
                    else:
                        blocked_q0 = False
        out[rule] = {"right_input_ignored_when_q_is_1": blocked_q1,
                     "right_input_ignored_when_q_is_0": blocked_q0}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pmin", type=int, default=2)
    ap.add_argument("--pmax", type=int, default=8)
    ap.add_argument("-T", type=int, default=1 << 14)
    ap.add_argument("--ncols", type=int, default=8)
    ap.add_argument("--rules", default="30,210,90")
    ap.add_argument("--json", default="density-latch.json")
    a = ap.parse_args()
    latch = latch_check()
    for rule, v in latch.items():
        print(f"latch rule {rule:3d}: right input ignored when q=1 -> "
              f"{v['right_input_ignored_when_q_is_1']}, when q=0 -> "
              f"{v['right_input_ignored_when_q_is_0']}")
    rows = []
    t0 = time.time()
    for rule in [int(x) for x in a.rules.split(",")]:
        for p in range(a.pmin, a.pmax + 1):
            for w in necklaces(p):
                for ww in phases(w):
                    cols = run_halfline(lambda t, ww=ww, p=p: ww[t % p],
                                        a.T, rule, a.ncols)
                    half = a.T // 2
                    rows.append({
                        "rule": rule, "p": p, "w": "".join(map(str, ww)),
                        "dens": [round(sum(c) / a.T, 4) for c in cols],
                        "dens_second_half": [round(sum(c[half:]) / (a.T - half), 4)
                                             for c in cols],
                    })
        cur = [r for r in rows if r["rule"] == rule]
        d1 = [r["dens_second_half"][0] for r in cur]
        print(f"rule {rule:3d}: column-1 second-half density over "
              f"{len(cur)} (word,phase): min {min(d1)} max {max(d1)}  "
              f"[{time.time()-t0:.0f}s]", flush=True)
    json.dump({"T": a.T, "ncols": a.ncols, "latch": latch, "rows": rows},
              open(a.json, "w"), indent=1)
    print("wrote", a.json)


if __name__ == "__main__":
    main()
