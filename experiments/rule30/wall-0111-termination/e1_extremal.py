"""Gap structure of the extremal seeds of e1_budget.json against the 28-block motif (gaps 3,10,2,10,3).

Usage: uv run --offline --no-project python -B e1_extremal.py
For each exact width and each argmax seed: the gap sequence, and the number of gaps lying in a maximal
run that agrees with some cyclic rotation of (3, 10, 2, 10, 3). Writes e1_extremal.json.
"""
import json

MOTIF = (3, 10, 2, 10, 3)
d = json.load(open("e1_budget.json"))
out = {}
for w, e in d["B_exact_width"].items():
    rows = []
    for a in e["argmax"]:
        v = a["visits"]
        g = [b - c for b, c in zip(v[1:], v)]
        inm = [False] * len(g)
        for i in range(len(g)):
            for r in range(5):
                j = i
                while j < len(g) and g[j] == MOTIF[(r + j - i) % 5]:
                    j += 1
                if j - i >= 5:
                    for q in range(i, j):
                        inm[q] = True
        rows.append({"seed": a["seed"], "visits": len(v), "gaps": g, "gaps_in_motif_runs": sum(inm)})
    out[w] = rows
json.dump(out, open("e1_extremal.json", "w"), indent=1)
for w in out:
    r = out[w][0]
    print(w, r["seed"], r["visits"], "in-motif gaps", r["gaps_in_motif_runs"], "of", len(r["gaps"]))
