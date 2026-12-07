"""Independent Z3/formula checks of the new LUT-CNF cone certificates."""
from __future__ import annotations

import json
from pathlib import Path

from z3 import Bool, BoolVal, Or, Solver, Xor, sat, unsat


HERE = Path(__file__).resolve().parent


def z3_query(word: str) -> str:
    width = 3 * len(word) - 2
    solver = Solver()
    row = [Bool(f"s_0_{x}") for x in range(1, width + 1)]
    for t in range(width):
        if t % 3 == 0:
            solver.add(row[0] == BoolVal(word[t // 3] == "1"))
        following = [Bool(f"s_{t+1}_{x}") for x in range(1, len(row))]
        for x, output in enumerate(following):
            left = row[x - 1] if x else BoolVal(t % 3 != 0)
            solver.add(output == Xor(left, Or(row[x], row[x + 1])))
        row = following
    result = solver.check()
    assert result in (sat, unsat), result
    return str(result)


def replay(initial: str) -> str:
    row = [int(x) for x in initial]
    samples = []
    for t in range(len(initial)):
        if t % 3 == 0:
            samples.append(str(row[0]))
        row = [
            (int(t % 3 != 0) if x == 0 else row[x - 1]) ^ (row[x] | row[x + 1])
            for x in range(len(row) - 1)
        ]
    return "".join(samples)


def main() -> None:
    records = []
    for filename in ("fibonacci-gap-cones.json", "dyadic-gap-cones.json"):
        source = json.loads((HERE / filename).read_text())
        for case in source["cases"]:
            assert case["status"] == "shortest_prefix_unsat"
            word = case["forbidden_prefix"]
            assert z3_query(word) == "unsat"
            assert z3_query(word[:-1]) == "sat"
            assert replay(case["predecessor"]["initial_right_row"]) == word[:-1]
            records.append({
                "case": case["name"], "shortest_prefix": len(word),
                "independent_z3_unsat": True, "independent_z3_predecessor_sat": True,
                "retained_predecessor_replayed": True,
            })
    result = {"evidence": "C", "cases": records, "all_checks_pass": True}
    (HERE / "general-cones-independent-check.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
