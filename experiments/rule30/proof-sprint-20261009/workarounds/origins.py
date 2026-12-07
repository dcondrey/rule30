from __future__ import annotations

import gzip
import json
import sys
from pathlib import Path

from pysat.solvers import Solver

from core import center, singleton_history, singleton_right

HERE = Path(__file__).resolve().parent
WORDS = ("0001", "0011", "0111")
sys.path.insert(0, str(HERE.parents[1] / "long-zero-basin-entry"))
from verify_entry import verify_trace


def formula(word: str, max_onset: int, horizon: int):
    end = max_onset + horizon - 1
    cells = [{i: 2 + t * t + i + t for i in range(-t, t + 1)}
             for t in range(end + 1)]
    clauses = [[-1], [2]]
    for t in range(end):
        for i, out in cells[t + 1].items():
            inputs = [cells[t].get(j, 1) for j in (i - 1, i, i + 1)]
            for bits in range(8):
                l, c, r = bits >> 2 & 1, bits >> 1 & 1, bits & 1
                value = l ^ (c | r)
                clauses.append([v * (-1 if b else 1) for v, b in zip(inputs, (l, c, r))]
                               + [out * (1 if value else -1)])
    total = (end + 1) ** 2 + 1
    selectors = []
    for onset in range(max_onset + 1):
        for phase in range(4):
            total += 1
            selectors.append((total, onset, phase))
            for k in range(horizon):
                bit = int(word[(k + phase) % 4])
                clauses.append([-total, cells[onset + k][0] * (1 if bit else -1)])
    clauses.append([var for var, _, _ in selectors])
    return clauses, total, selectors


def main():
    max_onset = 64
    history = singleton_history(max_onset + 256)
    records = []
    certificates = HERE / "certificates"
    certificates.mkdir(exist_ok=True)
    for word in WORDS:
        best = (-1, -1, -1)
        for onset in range(max_onset + 1):
            for phase in range(4):
                k = 0
                while center(history[onset + k], onset + k) == int(word[(k + phase) % 4]):
                    k += 1
                    assert k < 256, "matching-tail search cap reached"
                best = max(best, (k, onset, phase))
        horizon = best[0] + 1
        margins = []
        for h in (horizon - 1, horizon, horizon + 1):
            clauses, variables, selectors = formula(word, max_onset, h)
            with Solver(name="cadical153", bootstrap_with=clauses) as solver:
                sat = solver.solve()
                model = set(solver.get_model() or ()) if sat else set()
            assert sat == (h < horizon), (word, h, sat)
            rec = {"horizon": h, "sat": sat, "variables": variables,
                   "clauses": len(clauses)}
            if sat:
                rec["witness"] = next({"onset": t, "phase": ph}
                                      for v, t, ph in selectors if v in model)
            else:
                proof = ["0"]
                rec["unit_refutation"] = verify_trace(proof, clauses, variables)
                path = certificates / f"origin-{word}-h{h}.drup.gz"
                with gzip.open(path, "wt") as f:
                    f.write("\n".join(proof) + "\n")
                rec["proof"] = path.relative_to(HERE).as_posix()
            margins.append(rec)
        records.append({"word": word, "max_onset": max_onset,
                        "longest_match": {"length": best[0], "onset": best[1], "phase": best[2]},
                        "boundary_checks": margins})
    origin_rows = [{"onset": t, "full_row_left_to_right": format(history[t], f"0{2*t+1}b")[::-1],
                    "right_seed_x1_first": format(singleton_right(history[t], t), f"0{t}b")[::-1]
                    if t else "", "history": [str(x) for x in history[:t + 1]]}
                   for t in (0, 1, 8, 16, 32, 64)]
    out = {"schema": "rule30.period4.actual-origin.v1", "records": records,
           "origin_certificates": origin_rows,
           "scope": "Exact singleton origin; all onsets 0..64 and all phases. No arbitrary-onset theorem."}
    (HERE / "origins.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({"origin_onsets": [0, max_onset],
                      "longest_matches": {r["word"]: r["longest_match"] for r in records}}))


if __name__ == "__main__":
    main()
