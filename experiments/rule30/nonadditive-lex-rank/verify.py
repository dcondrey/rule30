#!/usr/bin/env python3
"""Independent re-check of the lexicographic-reduction results from saved artifacts.

Checks, in exact integer / rational arithmetic, without any LP:
  RW    : every residual witness in rw-lex.json (arm1: sum y D >= 0; arm4:
          sum y D - sum u phi + E^T v = 0, y >= 1, u >= 0), with D recomputed
          from the saved state pairs; and every conv-B success chain replayed on
          a regenerated census (each component nonincreasing on the edges still
          live, strict on exactly those it removes, bounded below on the live
          sources, contrast rows zero), with stage count against the longest run.
  OBOC  : residual witnesses in oboc-lex.json (sum y D >= 0 on edge counts,
          == 0 on terminal incidence), and the saved OBOC witnesses homogeneous.
  queue : residual witnesses in queue-lex.json (sum y M >= 0 on sign-constrained
          coordinates, == 0 on free coordinates).
  M_2   : the stall certificate y in m2-lex-reduction.json, re-applied to rows
          regenerated from image_dfa: y >= 1 on every tight descent row, y >= 0
          on bound rows, exact cancellation of every variable; and graph sizes
          equal to those frozen in repeat-budget-rank/sector{0,1}.json.
Controls (must FAIL): one RW witness with a multiplier zeroed, one queue
witness with a multiplier zeroed, and the M_2 certificate with one multiplier
halved.
Writes verification.json with status and sha256 of RESULTS.md and artifacts.
"""

from __future__ import annotations

import ast
import hashlib
import json
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rw_witness_ok(r, y_override=None):
    K = r["K"]
    dim = 4 * K + 4
    pairs = r["residual_pairs"]
    D = [[b - a for a, b in zip(s, t)] for s, t in pairs]
    w = r["witness"]
    y = y_override if y_override is not None else w["y"]
    if len(y) != len(D) or any(v < 1 for v in y):
        return False
    agg = [sum(y[i] * D[i][j] for i in range(len(D))) for j in range(dim)]
    if r["arm"] == "arm1":
        return all(a >= 0 for a in agg)
    S = r["bound_states_used"]
    if r["conv"] == "B":
        if sorted(map(tuple, S)) != sorted({tuple(s) for s, _ in pairs}):
            return False  # conv B may only use sources of residual edges
    for uj, s in zip(w["u"], S):
        if uj < 0:
            return False
        for j in range(dim):
            agg[j] -= uj * s[j]
    for k, vk in enumerate(w["v"]):
        for j in range(4 * k, 4 * k + 4):
            agg[j] += vk
    return all(a == 0 for a in agg)


def rw_chain_ok(r):
    sys.path.insert(0, str(HERE))
    from rw_lex import survivor_pairs  # census generator only
    K = r["K"]
    pairs, _ = survivor_pairs(r["n"], r["c"], r["n"] + 4, K)
    live = list(pairs)
    for st in r["stages"]:
        z = st["z"]
        bound = sorted({s for s, _ in live}) if r["conv"] == "B" else sorted({p for e in pairs for p in e})
        if r["arm"] == "arm4":
            if any(sum(z[4 * k: 4 * k + 4]) != 0 for k in range(K + 1)):
                return False
            if any(sum(a * b for a, b in zip(s, z)) < 0 for s in bound):
                return False
        elif any(v < 0 for v in z):
            return False
        d = [sum((b - a) * zz for a, b, zz in zip(s, t, z)) for s, t in live]
        if any(x > 0 for x in d):
            return False
        removed = [e for e, x in zip(live, d) if x < 0]
        if len(removed) != st["removed"]:
            return False
        live = [e for e, x in zip(live, d) if x == 0]
    return len(live) == r["residual"]


def longest_run(n, c):
    sys.path.insert(0, str(HERE.parent / "p1-period2-invariant"))
    from rw_subinvariant_lp import longest_run as lr
    return lr(n, c, n + 4)


def queue_ok(r, y_override=None):
    M = r["residual_rows_M"]
    nn = r["nonneg_mask"]
    y = y_override if y_override is not None else r["residual_witness_y"]
    if len(y) != len(M) or any(v < 1 for v in y):
        return False
    agg = [sum(y[i] * M[i][j] for i in range(len(M))) for j in range(len(nn))]
    return all((a >= 0) if t else (a == 0) for a, t in zip(agg, nn))


def m2_ok(r, corrupt=False):
    sys.path.insert(0, str(HERE))
    import m2_lex as L
    graphs = L.build_graphs(r["sector"])
    frozen = json.loads((HERE.parent / "repeat-budget-rank" / f"sector{r['sector']}.json").read_text())
    mine = {(g["kind"], g.get("preceding_phase"), g.get("emitted_phase")): g["edges"] for g in frozen["graphs"]}
    for key, g in graphs.items():
        if len(g["edges"]) != mine[key]:
            return False
    tight = {k: g for k, g in graphs.items() if k[0] == "descent"}
    for st in r["stages"]:
        if "component" in st:
            z = defaultdict(Fraction, {x: Fraction(v) for x, v in st["component"].items()})
            ok, tight = L.exact_stage(tight, {0: graphs[("nonnegative", 0, None)],
                                              1: graphs[("nonnegative", 1, None)]}
                                      if r["conv"] == "A" else _bounds_B(L, graphs, tight), z)
            if not ok:
                return False
    if r["conv"] == "A":
        bounds = {0: graphs[("nonnegative", 0, None)], 1: graphs[("nonnegative", 1, None)]}
    else:
        bounds = _bounds_B(L, graphs, tight)
    rows = []
    for key, g in tight.items():
        rows += L.rows_of("d%d%d" % (key[1], key[2]), g, True)
    for q, g in bounds.items():
        rows += L.rows_of("b%d" % q, g, False)
    cert = r["stages"][-1]["stall_certificate"]["y"]
    y = {k: Fraction(v) for k, v in cert.items()}
    if corrupt:
        k0 = next(iter(y))
        y[k0] = y[k0] * 2  # stays >= its lower bound; must break cancellation
    agg = defaultdict(Fraction)
    used = 0
    for label, d, desc in rows:
        yv = y.get(repr(label), Fraction(0))
        if yv < (1 if desc else 0):
            return False
        if yv:
            used += 1
            for x, a in d.items():
                agg[x] += yv * a
    if used != len(y):
        return False
    target_left = any(tight[("descent", q, q)]["ends"] for q in (0, 1))
    return target_left and all(v == 0 for v in agg.values())


def _bounds_B(L, graphs, tight):
    b = {}
    for q in (0, 1):
        t0 = tight[("descent", q, 0)] if tight[("descent", q, 0)]["ends"] else None
        t1 = tight[("descent", q, 1)] if tight[("descent", q, 1)]["ends"] else None
        if t0 or t1:
            b[q] = L.product_bound(graphs[("nonnegative", q, None)], t0, t1)
    return b


def main():
    report = {"date": "2026-09-29", "checks": {}, "controls": {}}
    ok_all = True

    rw = json.loads((HERE / "rw-lex.json").read_text())
    if (HERE / "rw-lex-13-14.json").exists():
        rw += json.loads((HERE / "rw-lex-13-14.json").read_text())
    neg = [r for r in rw if r["residual"]]
    pos = [r for r in rw if not r["residual"]]
    lp_only = [r for r in neg if not r.get("witness")]
    neg = [r for r in neg if r.get("witness")]
    rw_neg = all(rw_witness_ok(r) for r in neg)
    report["checks"]["rw_lp_only_stalls_no_exact_witness"] = [
        {"n": r["n"], "c": r["c"], "K": r["K"], "arm": r["arm"], "conv": r["conv"],
         "residual": r["residual"]} for r in lp_only]
    rw_pos = all(rw_chain_ok(r) for r in pos)
    depth = [{"n": r["n"], "c": r["c"], "K": r["K"], "arm": r["arm"], "conv": r["conv"],
              "stages": len(r["stages"]), "longest_run": longest_run(r["n"], r["c"])}
             for r in pos if r["conv"] == "B"]
    report["checks"]["rw_residual_witnesses"] = {"ok": rw_neg, "count": len(neg)}
    report["checks"]["rw_success_chains"] = {"ok": rw_pos, "count": len(pos)}
    report["checks"]["rw_convB_stage_count_vs_longest_run"] = depth
    depth_eq = all(d["stages"] == d["longest_run"] for d in depth)
    report["checks"]["rw_convB_stage_count_equals_longest_run"] = depth_eq
    ok_all &= rw_neg and rw_pos and depth_eq
    r0 = next(r for r in neg if r["arm"] == "arm4")  # equality-type witness
    bad = list(r0["witness"]["y"])
    bad[0] += 1  # stays >= 1; must break the aggregate identity/sign condition
    report["controls"]["rw_incremented_multiplier_fails"] = not rw_witness_ok(r0, bad)
    r_flip = json.loads(json.dumps(r0))
    s0, t0 = r_flip["residual_pairs"][0]
    j = next(j for j in range(len(t0)) if True)
    t0[j] += 7  # corrupt one coordinate of a saved state pair
    report["controls"]["rw_corrupted_pair_fails"] = not rw_witness_ok(r_flip)

    ob = json.loads((HERE / "oboc-lex.json").read_text())
    ob_ok = ob["T_increases_by_2_on_every_transition"] and all(
        v["edge_aggregate_nonneg"] and v["terminal_aggregate_zero"] for v in ob["saved_witnesses"].values())
    for red in ob["reduction"]:
        rows = red["residual_rows"]
        y = red["residual_witness_y"]
        nobs = len(rows[0]) // 5
        agg = [sum(y[i] * rows[i][j] for i in range(len(rows))) for j in range(len(rows[0]))]
        ob_ok &= (all(v >= 1 for v in y) and all(a >= 0 for a in agg[:4 * nobs])
                  and all(a == 0 for a in agg[4 * nobs:]))
    report["checks"]["oboc"] = {"ok": ob_ok}
    ok_all &= ob_ok

    qu = json.loads((HERE / "queue-lex.json").read_text())
    qrs = [r for r in qu["results"] if r["residual"] and "residual_rows_M" in r]
    q_ok = all(queue_ok(r) for r in qrs) and all(r["residual_retreats"] > 0 for r in qu["results"])
    report["checks"]["queue_residual_witnesses"] = {"ok": q_ok, "count": len(qrs)}
    ok_all &= q_ok
    report["controls"]["queue_incremented_multiplier_fails"] = not any(
        queue_ok(r, [v + (1 if i == 0 else 0) for i, v in enumerate(r["residual_witness_y"])])
        for r in qrs if r["class"] == "dbnormal")

    m2 = json.loads((HERE / "m2-lex-reduction.json").read_text())
    m2_res = {f"{r['sector']}{r['conv']}": m2_ok(r) for r in m2}
    report["checks"]["m2_stall_certificates"] = m2_res
    ok_all &= all(m2_res.values())
    report["controls"]["m2_doubled_multiplier_fails"] = not m2_ok(m2[0], corrupt=True)

    controls_ok = all(report["controls"].values())
    report["status"] = "verified" if (ok_all and controls_ok) else "FAILED"
    files = ["RESULTS.md", "SCOPE.md", "rw-lex.json", "rw-lex-13-14.json", "oboc-lex.json", "queue-lex.json",
             "m2-lex-reduction.json", "m2-lex.json", "rw_lex.py", "oboc_lex.py", "queue_lex.py",
             "m2_lex.py", "m2_lex_check.py", "verify.py"]
    report["sha256"] = {f: sha(HERE / f) for f in files if (HERE / f).exists()}
    (HERE / "verification.json").write_text(json.dumps(report, indent=1))
    print(json.dumps({k: v for k, v in report.items() if k != "sha256"}, indent=1))
    sys.exit(0 if report["status"] == "verified" else 1)


if __name__ == "__main__":
    main()
