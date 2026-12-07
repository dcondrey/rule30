#!/usr/bin/env python3
"""Are the recorded deepest-run sources realizable as actual right traces?

For every deepest word recorded in demand_transient.json (wide, n = 10..22) and
seam_history_narrow_sub5.json (narrow, n = 7..38): convert to rho bits (symbol 1 -> 1,
2 -> 0), decide exact membership in the actual-right language R by the complete
right light cone (constant_tail_right_filter.right_trace_realizable, one CaDiCaL
query), and name the first recorded minimal forbidden factor inside W
(uc/r1-hardcore/r_exact_language.json, 237 factors through length 30).

  cd experiments/rule30/p1-period2-invariant && \
  uv run --offline --project ../../sygus-p3 python extremal_realizability.py [OUT.json]
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from constant_tail_actual_frontier import endpoint_bits  # noqa: E402
from constant_tail_right_filter import right_trace_realizable  # noqa: E402


def first_forbidden(bits, forbidden):
    best = None
    for f in forbidden:
        i = bits.find(f)
        if i >= 0 and (best is None or i < best[0] or (i == best[0] and len(f) < len(best[1]))):
            best = (i, f)
    return best


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else None
    forbidden = json.load(open(os.path.join(HERE, "uc", "r1-hardcore", "r_exact_language.json")))["forbidden"]
    words = []
    for r in json.load(open(os.path.join(HERE, "demand_transient.json")))["records"]:
        for d in r["deep"]:
            words.append(("wide", r["n"], r["c"], d["W"], d["rho"]))
    for r in json.load(open(os.path.join(HERE, "seam_history_narrow_sub5.json")))["records"]:
        if r["n"] >= 10:
            for W in r["top"]:
                words.append(("narrow", r["n"], r["c"], W, r["D"]))
    rows = []
    summary = {}
    for grammar, n, c, W, rho in words:
        bits = endpoint_bits(tuple(int(x) for x in W))
        real = right_trace_realizable(bits)
        ff = first_forbidden(bits, forbidden)
        rows.append({"grammar": grammar, "n": n, "c": c, "W": W, "rho": rho, "bits": bits,
                     "realizable": real, "first_forbidden": ff and {"index": ff[0], "factor": ff[1]}})
        key = (grammar, n, c)
        s = summary.setdefault(key, {"words": 0, "realizable": 0, "no_recorded_factor": 0})
        s["words"] += 1
        s["realizable"] += real
        s["no_recorded_factor"] += (ff is None and not real)
    print("grammar  n c  deepest words  realizable  unrealizable-without-recorded-factor")
    for (g, n, c), s in sorted(summary.items()):
        print(f"{g:7s} {n:2d} {c}  {s['words']:5d}          {s['realizable']:3d}          {s['no_recorded_factor']:3d}")
    tot = sum(s["words"] for s in summary.values())
    rz = sum(s["realizable"] for s in summary.values())
    print(f"total {tot} deepest words, {rz} realizable")
    factors = {}
    for r in rows:
        if r["first_forbidden"]:
            factors[r["first_forbidden"]["factor"]] = factors.get(r["first_forbidden"]["factor"], 0) + 1
    print("first forbidden factor histogram:", dict(sorted(factors.items(), key=lambda kv: -kv[1])))
    if out:
        with open(out, "w") as fh:
            json.dump({"script": os.path.basename(__file__), "rows": rows}, fh, indent=1)


if __name__ == "__main__":
    main()
