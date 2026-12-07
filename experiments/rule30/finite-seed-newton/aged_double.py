"""Find the registered double source after four physical G blocks."""

from __future__ import annotations

import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def main() -> None:
    import z3

    from quiet64_cone import least_witness
    from first_double_guard import SELECTORS
    from survivors import macro
    from defect_rank import core_step
    from g_root_width import measure
    from zero_suffix import DRIVE

    initial = z3.BitVec("aged_double_physical_initial", 34)
    row = z3.ZeroExt(16, initial)
    for _ in range(4):
        for wall in DRIVE:
            row = ((row << 1) | wall) ^ (row | z3.LShR(row, 1))
    solver = z3.Solver()
    solver.add(z3.Or(*(z3.Extract(17, 0, row) == head for head in SELECTORS)))
    status = solver.check()
    print(f"four-ancestor double cone: {status}", flush=True)
    if status == z3.sat:
        seed = least_witness(solver, initial)
        q = seed
        physical = [q]
        for _ in range(4):
            q = macro(q)
            physical.append(q)
        delta, child = core_step(q)
        assert delta == 2 and q & ((1 << 18) - 1) in SELECTORS
        before, after = measure(q), measure(child)
        report = {"substance": "producer cone SAT; independent event replay pending",
                  "physical_initial": seed, "physical_blocks": physical,
                  "source": before, "successor": after,
                  "age_drop": before["age"] - after["age"]}
        (HERE / "aged-double-decision.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report), flush=True)
    elif status != z3.unsat:
        raise RuntimeError("registered cone undecided")


if __name__ == "__main__":
    main()
