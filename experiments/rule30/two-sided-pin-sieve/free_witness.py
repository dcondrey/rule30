"""Step 1c: witnesses that a free zero residue stays free through a given depth, by simulation alone.

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with numpy python -B free_witness.py TMAX [cones.json] [out.json]

Constancy is monotone along a residue class (forced at T implies forced at T + p), so if random rows show both
values of x_1 at the deepest time T_d <= TMAX of a class, the class is forced at no time <= T_d.  For every open word
and every zero residue unforced in cones.json this records whether such a witness exists (32,768 random rows of
densities 1/2, 1/8, 7/8).  Residues without a witness are left undecided here.  Writes free-witness.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from cones import simulate_x1

HERE = Path(__file__).resolve().parent


def main():
    Tmax = int(sys.argv[1])
    src = sys.argv[2] if len(sys.argv) > 2 else "cones.json"
    out_path = HERE / (sys.argv[3] if len(sys.argv) > 3 else "free-witness.json")
    cones = json.loads((HERE / src).read_text())
    rule = cones["rule"]
    out = {}
    n_free = n_wit = 0
    for w, r in cones["words"].items():
        p = len(w)
        free = [int(k) for k, v in r["residues"][str(p)].items() if v is None]
        if not free:
            continue
        s0, s1, _ = simulate_x1(rule, w, Tmax, K=512, seed=23)
        rec = {}
        for q in free:
            Td = q + ((Tmax - q) // p) * p
            rec[str(q)] = bool(s0[Td] and s1[Td])
        n_free += len(free)
        n_wit += sum(rec.values())
        out[w] = {"deepest": {str(q): q + ((Tmax - q) // p) * p for q in free}, "both_values_seen": rec}
    undecided = {w: [q for q, ok in v["both_values_seen"].items() if not ok] for w, v in out.items()
                 if not all(v["both_values_seen"].values())}
    summary = {"Tmax": Tmax, "free_residues": n_free, "witnessed_free_through_Tmax": n_wit,
               "words_with_an_unwitnessed_residue": len(undecided)}
    print(json.dumps(summary))
    out_path.write_text(json.dumps({"date": "2026-10-07", "summary": summary, "undecided": undecided,
                                    "words": out}, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
