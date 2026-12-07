"""Summarise grid.jsonl: N/cone, N/n^2, local log-log slopes of N and W,
and check the proved fixed-order lower bounds on every sourced row."""
import json
import math
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent

def lb_left(n):
    return sum(n - 3 * k for k in range(0, (n - 1) // 3 + 1)) if n >= 1 else 0

def lb_right(n):
    return sum((n - 5 * j + 1) // 2 for j in range(0, (n - 1) // 5 + 1)) if n >= 1 else 0

rows = [json.loads(l) for l in (HERE / "grid.jsonl").open()]
print("rows", len(rows), "not ok", sum(not r["ok"] for r in rows),
      "mism", sum(r["mism"] for r in rows), "viol", sum(r["viol"] for r in rows))
bound_fail = []
for r in rows:
    if r["src"] == "none":
        continue
    if r["order"] == "L" and r["N"] < lb_left(r["n"]):
        bound_fail.append(r)
    if r["order"] == "R" and r["N"] < lb_right(r["n"]):
        bound_fail.append(r)
print("fixed-order lower-bound violations:", len(bound_fail))
groups = defaultdict(list)
for r in rows:
    groups[(r["rule"], r["policy"], r["order"])].append(r)
for key in sorted(groups):
    g = sorted(groups[key], key=lambda r: r["n"])
    dy = [r for r in g if r["n"] & (r["n"] - 1) == 0]
    print("\n%s policy=%s order=%s" % key)
    print("   n        N    N/cone   N/n^2        W      W/n^2   slopeN(dyadic) slopeW")
    prev = None
    for r in g:
        n = r["n"]
        sN = sW = ""
        if prev is not None and n & (n - 1) == 0:
            f = math.log(n / prev["n"])
            if r["N"] > 0 and prev["N"] > 0:
                sN = "%.3f" % (math.log(r["N"] / prev["N"]) / f)
            sW = "%.3f" % (math.log(r["W"] / prev["W"]) / f)
        print("%6d %10d  %.4f  %.4f %14d %9.2f   %s %s" % (
            n, r["N"], r["N"] / r["cone"], r["N"] / n / n, r["W"], r["W"] / n / n, sN, sW))
        if n & (n - 1) == 0:
            prev = r
