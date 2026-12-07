"""Second check of B(r): exact-width maxima from ../entry-descent/adv_budget_W26.json (bad-event counts N).

Usage: uv run --offline --no-project python -B check_budget_crossref.py
V = N - (y mod 2), so the exact-width maximum of V is maxN - 1 when every argmax seed is odd and maxN
otherwise; decided only when the argmax list is complete. Compared with e1_budget.json for widths
<= 24; widths 25 and 26 are reported from adv_budget alone. Writes check_budget_crossref.json.
"""
import json

a = json.load(open("../entry-descent/adv_budget_W26.json"))["per_width"]
e = json.load(open("e1_budget.json"))["B_exact_width"]
out = {}
for w, r in a.items():
    am = r["argmax"]
    complete = len(am) == r["argmax_count"]
    v = r["maxN"] - (1 if all(y % 2 for y in am) else 0) if complete or not all(y % 2 for y in am) else None
    out[w] = {"from_adv_budget": v, "e1": e.get(w, {}).get("B"), "agree": None if w not in e or v is None else v == e[w]["B"]}
run, cum = 0, {}
for w in sorted(out, key=int):
    if out[w]["from_adv_budget"] is not None:
        run = max(run, out[w]["from_adv_budget"])
    cum[w] = run
json.dump({"per_width": out, "B_r_from_adv_budget": cum}, open("check_budget_crossref.json", "w"), indent=1)
print("disagreements:", [w for w, r in out.items() if r["agree"] is False], "undecided:", [w for w, r in out.items() if r["from_adv_budget"] is None])
print("B(r) 22..26 from adv_budget:", {w: cum[w] for w in ("22", "23", "24", "25", "26") if w in cum})
