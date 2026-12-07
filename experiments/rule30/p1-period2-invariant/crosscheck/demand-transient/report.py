#!/usr/bin/env python
"""Compare the checker census with demand_transient.json and the document's stated numbers."""
import json
import os

import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
P1 = "experiments/rule30/p1-period2-invariant"

rec = {(r["n"], r["c"]): r for r in json.load(open(os.path.join(P1, "demand_transient.json")))["records"]}
mine = {}
for f in ("census_10_18.json", "census_19_22.json", "census_21_22.json"):
    p = os.path.join(OUT, f)
    if os.path.exists(p):
        for r in json.load(open(p))["records"]:
            mine[(r["n"], r["c"])] = r
print("checker records:", sorted(mine))

# document table, section 2: n -> (D2, tau2, tmn2, xs2, gt2, D3, tau3, tmn3, xs3, gt3, pi)
DOC = {
    10: (5, 20, 10, 1, 4, 7, 19, 9, 0, 0, "4"),
    11: (6, 21, 10, 0, 0, 7, 20, 9, 0, 0, "4"),
    12: (9, 22, 10, 1, 4, 8, 22, 10, 2, 2, "4"),
    13: (7, 23, 10, 0, 0, 9, 23, 10, 0, 0, "4"),
    14: (10, 24, 10, 2, 13, 8, 23, 9, 1, 10, "4, 8"),
    15: (9, 25, 10, 1, 4, 8, 25, 10, 0, 0, "8"),
    16: (10, 27, 11, 3, 58, 10, 26, 10, 3, 6, "8"),
    17: (11, 30, 13, 4, 65, 10, 29, 12, 4, 35, "8"),
    18: (12, 35, 17, 6, 123, 11, 34, 16, 3, 34, "8"),
    19: (11, 36, 17, 5, 104, 13, 37, 18, 2, 74, "8"),
    20: (11, 42, 22, 4, 92, 14, 41, 21, 5, 8, "8"),
    21: (13, 43, 22, 3, 114, 16, 42, 21, 4, 28, "8"),
    22: (12, 46, 24, 3, 80, 14, 45, 23, 2, 36, "8"),
}
RECORDED_WIDE_D = {7: (4, 4), 8: (3, 6), 9: (4, 8), 10: (5, 7), 11: (6, 7), 12: (9, 8), 13: (7, 9), 14: (10, 8),
                   15: (9, 8), 16: (10, 10), 17: (11, 10), 18: (12, 11), 19: (11, 13), 20: (11, 14)}

issues = []
rows = []
for n in range(10, 23):
    for c in (2, 3):
        m = mine.get((n, c))
        if m is None:
            continue
        r = rec[(n, c)]
        d = DOC[n]
        off = 0 if c == 2 else 5
        docD, doctau, doctmn, docxs, docgt = d[off:off + 5]
        pis = sorted(int(k) for k in m["pi_hist"])
        row = dict(n=n, c=c, D=m["D"], tau=m["max_tau"], tmn=m["max_tau"] - n, xs=m["max_rmt"], gt=m["over_tau"],
                   gtp=m["over_tau_plus_pi"], pi=pis, n_deep=m["n_deep"], argmax=m["argmax_tau"], words=m["words"],
                   hc=m["by_grammar"]["hc"], narrow=m["by_grammar"]["narrow"], fibres=m.get("distinct_fibres_visited"),
                   src_fibres=m.get("distinct_source_fibres"), tau_le_n=m["tau_le_n"])
        rows.append(row)
        # vs document table
        for name, dv, mv in (("D", docD, m["D"]), ("tau", doctau, m["max_tau"]), ("tau-n", doctmn, m["max_tau"] - n),
                             ("xs", docxs, m["max_rmt"]), (">", docgt, m["over_tau"])):
            if dv != mv:
                issues.append(f"DOC TABLE n={n} c={c} {name}: doc {dv} checker {mv}")
        docpi = [int(x) for x in d[10].split(",")]
        if c == 2 and n == 14:
            docpi = [4]
        if c == 3 and n == 14:
            docpi = [8]
        if pis != docpi:
            issues.append(f"DOC TABLE n={n} c={c} pi: doc {docpi} checker {pis}")
        # vs record
        for key in ("D", "n_deep", "max_tau", "argmax_tau", "max_pi", "over_tau", "over_tau_plus_pi", "words"):
            mv = {"max_pi": max(pis)}.get(key, m.get(key))
            if r[key] != mv:
                issues.append(f"RECORD n={n} c={c} {key}: record {r[key]} checker {mv}")
        if r["max_rho_minus_tau"] != m["max_rmt"]:
            issues.append(f"RECORD n={n} c={c} max_rho_minus_tau: record {r['max_rho_minus_tau']} checker {m['max_rmt']}")
        for h in ("tau_hist", "pi_hist", "rho_hist", "rho_minus_tau_hist"):
            rh = {int(k): v for k, v in r[h].items()}
            mh = {int(k): v for k, v in m[h].items()}
            if rh != mh:
                issues.append(f"RECORD n={n} c={c} {h} differs")
        if m.get("distinct_fibres_visited") is not None and r["distinct_fibres"] != m["distinct_fibres_visited"]:
            issues.append(f"RECORD n={n} c={c} distinct_fibres: record {r['distinct_fibres']} checker visited {m['distinct_fibres_visited']} source {m.get('distinct_source_fibres')}")
        for g in ("hc", "narrow"):
            for key in ("words", "D", "max_tau", "argmax_tau"):
                if r["by_grammar"][g][key] != m["by_grammar"][g][key]:
                    issues.append(f"RECORD n={n} c={c} by_grammar.{g}.{key}: record {r['by_grammar'][g][key]} checker {m['by_grammar'][g][key]}")
        # deep lists: record is a prefix (<= 50) of the enumeration-order list
        rd = [(x["W"], x["rho"], x["tau"], x["pi"]) for x in r["deep"]]
        md = [(x["W"], x["rho"], x["tau"], x["pi"]) for x in m["deep"]]
        if md[:len(rd)] != rd or (len(rd) < len(md) and len(rd) != 50):
            issues.append(f"RECORD n={n} c={c} deep list differs (record {len(rd)}, checker {len(md)})")
        if n in RECORDED_WIDE_D and RECORDED_WIDE_D[n][c - 2] != m["D"]:
            issues.append(f"RECORDED WIDE D n={n} c={c}: {RECORDED_WIDE_D[n][c-2]} checker {m['D']}")

print("\n".join(issues) if issues else "NO MISMATCHES against document table, record and recorded wide D")

# --- derived claims
def slope(xs, ys):
    return float(np.polyfit(xs, ys, 1)[0])

out = {"issues": issues, "rows": rows}
ns = [n for n in range(10, 19) if (n, 2) in mine]
for c in (2, 3):
    tau = [mine[(n, c)]["max_tau"] for n in ns]
    xs = [mine[(n, c)]["max_rmt"] for n in ns]
    all_n = [n for n in range(10, 23) if (n, c) in mine]
    tau_all = [mine[(n, c)]["max_tau"] for n in all_n]
    xs_all = [mine[(n, c)]["max_rmt"] for n in all_n]
    tmn_all = [mine[(n, c)]["max_tau"] - n for n in all_n]
    out[f"c{c}"] = {
        "max_tau_10_18": tau, "slope_max_tau_10_18": round(slope(ns, tau), 3),
        "max_rmt_10_18": xs, "slope_max_rmt_10_18": round(slope(ns, xs), 3), "max_rmt_at_18": mine[(18, c)]["max_rmt"] if (18, c) in mine else None,
        "max_tau_all": tau_all, "slope_max_tau_10_22": round(slope(all_n, tau_all), 3) if len(all_n) > 1 else None,
        "slope_max_tau_10_15": round(slope(all_n[:6], tau_all[:6]), 3),
        "slope_max_tau_16_22": round(slope(all_n[6:], tau_all[6:]), 3) if len(all_n) > 7 else None,
        "slope_max_rmt_10_22": round(slope(all_n, xs_all), 3) if len(all_n) > 1 else None,
        "slope_max_rmt_15_22": round(slope(all_n[5:], xs_all[5:]), 3) if len(all_n) > 6 else None,
        "max_rmt_all": xs_all, "tau_minus_n_all": tmn_all,
        "tau_minus_n_nondecreasing": all(b >= a for a, b in zip(tmn_all, tmn_all[1:])),
        "min_tau_minus_n": min(tmn_all), "max_xs_all": max(xs_all),
        "tau_le_n_fraction": {n: round(mine[(n, c)]["tau_le_n"] / mine[(n, c)]["words"], 3) for n in all_n},
    }
    # percentiles at n = 18 from my histogram
    if (18, c) in mine:
        h = {int(k): v for k, v in mine[(18, c)]["tau_hist"].items()}
        ks = sorted(h)
        cum = np.cumsum([h[k] for k in ks])
        tot = cum[-1]
        def pct(q):
            return ks[int(np.searchsorted(cum, q * tot))]
        vals = np.repeat(ks, [h[k] for k in ks])
        out[f"c{c}"]["n18_median_tau"] = float(np.median(vals))
        out[f"c{c}"]["n18_p90_tau"] = float(np.percentile(vals, 90))
        out[f"c{c}"]["n18_p90_tau_lower"] = pct(0.9)
        out[f"c{c}"]["n18_frac_tau_gt_n"] = float((vals > 18).mean())
        out[f"c{c}"]["n18_frac_tau_gt_22"] = float((vals > 22).mean())
    print(f"c={c}:", json.dumps(out[f"c{c}"]))

# deep words
deep_all = []
for (n, c), m in sorted(mine.items()):
    for x in m["deep"]:
        deep_all.append((n, c, x["W"], x["rho"], x["tau"], x["pi"]))
viol = [d for d in deep_all if d[3] > d[4]]
margin_lt2 = [d for d in deep_all if d[4] - d[3] < 2]
n18c2 = [(d[3], d[4]) for d in deep_all if d[0] == 18 and d[1] == 2]
n18c3 = [(d[3], d[4]) for d in deep_all if d[0] == 18 and d[1] == 3]
n22c2 = [d for d in deep_all if d[0] == 22 and d[1] == 2]
out["deep"] = {"total": len(deep_all), "rho_gt_tau": viol, "margin_lt_2": margin_lt2,
               "n18_c2": sorted(set(n18c2)), "n18_c2_count": len(n18c2), "n18_c3": sorted(set(n18c3)), "n18_c3_count": len(n18c3),
               "n22_c2_count": len(n22c2), "n22_c2_unrecorded_last10": [(d[2], d[3], d[4]) for d in n22c2[50:]],
               "deep_tau_le_n_count": sum(1 for d in deep_all if d[4] <= d[0]),
               "deep_tau_le_n_cells": sorted(set((d[0], d[1]) for d in deep_all if d[4] <= d[0])),
               "min_margin_by_cell": {f"{n},{c}": min(d[4] - d[3] for d in deep_all if d[0] == n and d[1] == c) for (n, c) in sorted(mine)}}
print("deep:", json.dumps(out["deep"]))

# grammar equality and named words
gram = {}
for (n, c), m in sorted(mine.items()):
    gram[f"{n},{c}"] = {"wide": m["max_tau"], "hc": m["by_grammar"]["hc"]["max_tau"], "narrow": m["by_grammar"]["narrow"]["max_tau"],
                        "equal": m["max_tau"] == m["by_grammar"]["hc"]["max_tau"] == m["by_grammar"]["narrow"]["max_tau"],
                        "hc_words": m["by_grammar"]["hc"]["words"], "narrow_words": m["by_grammar"]["narrow"]["words"],
                        "narrow_argmax": m["by_grammar"]["narrow"]["argmax_tau"]}
fib = [0, 1]
for _ in range(40):
    fib.append(fib[-1] + fib[-2])
out["grammar"] = gram
out["grammar_all_equal"] = all(g["equal"] for g in gram.values())
out["hc_words_is_F_n_plus_2"] = all(gram[f"{n},{c}"]["hc_words"] == fib[n + 2] for (n, c) in mine)
print("grammar all equal:", out["grammar_all_equal"], "hc=F(n+2):", out["hc_words_is_F_n_plus_2"])
for k in ("18,2", "18,3", "22,2", "22,3"):
    if k in gram:
        print(k, gram[k])

# periods
out["pi_by_cell"] = {f"{n},{c}": sorted(int(k) for k in m["pi_hist"]) for (n, c), m in sorted(mine.items())}
out["pi_single_valued_everywhere"] = all(len(v) == 1 for v in out["pi_by_cell"].values())
out["pi_multiple_of_4"] = all(all(p % 4 == 0 for p in v) for v in out["pi_by_cell"].values())
out["total_sources"] = sum(m["words"] for (n, c), m in mine.items() if c == 2)
out["total_pairs"] = sum(m["words"] for m in mine.values())
print("pi:", out["pi_by_cell"], out["pi_single_valued_everywhere"], out["pi_multiple_of_4"])
print("total sources", out["total_sources"], "pairs", out["total_pairs"])
# record elapsed sums
el = {n: rec[(n, 2)]["elapsed_s"] for n in range(10, 23)}
out["record_elapsed_sums"] = {"10_18": round(sum(el[n] for n in range(10, 19)), 1), "19_21": round(sum(el[n] for n in range(19, 22)), 1), "22": el[22]}
print("record elapsed sums:", out["record_elapsed_sums"])
json.dump(out, open(os.path.join(OUT, "report.json"), "w"), indent=1, default=str)
