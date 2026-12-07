"""Tabulate runs/*.jsonl into summary.json: maxR per (seq, N, k) and the c-versus-Bernoulli
comparison of maxR and of the adjacent-pair histogram tail (pairs with common radius >= R).
Run from 13-rule30: uv run python experiments/rule30/p3-power-node/summarize.py
"""
from __future__ import annotations

import glob
import json
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load():
    summ, hist = {}, {}
    for path in glob.glob(str(HERE / "runs/*.jsonl")):
        for line in open(path):
            r = json.loads(line)
            if r.get("summary"):
                summ[(r["seq"], r["N"], r["k"])] = r
            elif r.get("hist"):
                hist[(r["seq"], r["N"], r["k"], r["branch"])] = r["adjacent_pairs_by_R_from_minus1"]
    return summ, hist


def tail(h, R):
    return sum(h[R + 1:])


def main():
    summ, hist = load()
    table = [{"seq": s, "N": N, "k": k, "maxR": r["maxR"], "ell": r["ell"],
              "witness0": r["witness0"], "witness1": r["witness1"]}
             for (s, N, k), r in sorted(summ.items())]
    comp = []
    for (s, N, k) in sorted(summ):
        if s != "c":
            continue
        berns = [summ[(f"bern:{i}", N, k)] for i in range(1, 21) if (f"bern:{i}", N, k) in summ]
        row = {"N": N, "k": k, "c_maxR": summ[(s, N, k)]["maxR"],
               "bern_maxR": [b["maxR"] for b in berns]}
        row["bern_seeds"] = len(berns)
        row["bern_seeds_with_maxR_at_least_c"] = [
            sum(1 for b in berns if b["maxR"][br] >= row["c_maxR"][br]) for br in (0, 1)]
        if ("champ", N, k) in summ:
            row["champ_maxR"] = summ[("champ", N, k)]["maxR"]
        for br in (0, 1):
            ch = hist.get(("c", N, k, br))
            bh = [hist.get((f"bern:{i}", N, k, br)) for i in range(1, 21)]
            bh = [h for h in bh if h]
            if not ch or not bh:
                continue
            rows = []
            for R in range(0, 32, 2):
                bt = [tail(h, R) for h in bh]
                mu = statistics.mean(bt)
                sd = statistics.stdev(bt) if len(bt) > 1 else 0.0
                rows.append({"R_at_least": R, "c": tail(ch, R), "bern_mean": round(mu, 1),
                             "bern_sd": round(sd, 1), "bern": bt})
            row[f"tail_branch{br}"] = rows
        comp.append(row)
    out = {"maxR_table": table, "c_vs_bernoulli": comp}
    (HERE / "summary.json").write_text(json.dumps(out, indent=1))
    for r in comp:
        print(r["N"], r["k"], "c", r["c_maxR"], "seeds", r["bern_seeds"], ">=c", r["bern_seeds_with_maxR_at_least_c"], "bern", r["bern_maxR"], "champ", r.get("champ_maxR"))
        for t in r.get("tail_branch0", []) + r.get("tail_branch1", []):
            print("   R>=%2d c=%10d bern=%12.1f +- %8.1f" % (t["R_at_least"], t["c"], t["bern_mean"], t["bern_sd"]))


if __name__ == "__main__":
    main()
