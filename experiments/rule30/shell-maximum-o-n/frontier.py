"""Rejection frontier from shell-screen.json: for each start shell k0, the
smallest constant (or exponent) a bound claimed for all k >= k0 needs in order
to survive the recorded shells. A proposed bound below the frontier is
refuted by an exact witness; one above it is merely not refuted."""

import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
rows = json.loads((HERE / "shell-screen.json").read_text())["centre"]


def measures(r):
    n = 1 << r["k"]
    out = {
        "C_sqrt": r["M"] / math.sqrt(n),
        "C_lil": r["M"] / math.sqrt(2 * n * math.log(math.log(n))),
        "alpha": math.log(r["M"]) / math.log(n),
    }
    if not r["partial"]:
        out["C_energy"] = r["I"] / n**2
    return out


table = []
for k0 in range(min(r["k"] for r in rows), max(r["k"] for r in rows) + 1):
    tail = [(r["k"], measures(r)) for r in rows if r["k"] >= k0]
    entry = {"k0": k0}
    for key in ("C_sqrt", "C_lil", "alpha", "C_energy"):
        vals = [(m[key], k) for k, m in tail if key in m]
        if vals:
            v, k = max(vals)
            entry[key] = round(v, 4)
            entry[key + "_at"] = k
    table.append(entry)

(HERE / "frontier.json").write_text(json.dumps(table, indent=1) + "\n")
print("k0  C_sqrt(at)    C_lil(at)     alpha(at)     C_energy(at)")
for e in table:
    ce = f"{e['C_energy']:.4f}({e['C_energy_at']})" if "C_energy" in e else "-"
    print(f"{e['k0']:2d}  {e['C_sqrt']:.4f}({e['C_sqrt_at']})  {e['C_lil']:.4f}({e['C_lil_at']})  "
          f"{e['alpha']:.4f}({e['alpha_at']})  {ce}")
