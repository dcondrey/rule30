"""Decide every zero/unit prefill of the two complete small double tails."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_parent_reduction import exact_parent
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent


def audit() -> dict:
    cases = []
    for base in (9626, 26010):
        core = base
        initial_width = base.bit_length()
        units = zeros = 0
        chain = [{"core": core, "units": 0, "zeros": 0, "width": initial_width,
                  "width_minus_unit_cost": initial_width}]
        ending = None
        for depth in range(1, initial_width + 2):
            evidence = []
            parent = exact_parent(core, evidence)
            if parent is None or parent[1] not in (0, 1):
                ending = {"kind": "parent_stop", "depth": depth,
                          "parent": None if parent is None else list(parent),
                          "inverse_cases": evidence}
                break
            core, change = parent
            assert core & 3 == 2 and normalize(core) == (0, core)
            units += change == 1
            zeros += change == 0
            width = core.bit_length()
            value = initial_width - units - 4 * zeros
            assert width == initial_width + 3 * units - 4 * zeros
            assert value == width - 4 * units
            assert value < chain[-1]["width_minus_unit_cost"]
            observed = debt_orbit(core, depth + 11)
            assert observed[depth][1] == base
            assert observed[-1][1] & 16383 in cap_states()
            assert all(d >= 0 and v & 16383 not in cap_states() for d, v in observed[:-1])
            assert sum(observed[j + 1][0] - observed[j][0] == 1
                       for j in range(len(observed) - 1)) == units
            independent = []
            for time, row in enumerate(numbered_rows(assemble(2, core), 4 * (depth + 11), DRIVE)):
                if time % 4 == 0:
                    layers, v = normalize(sum(bit << j for j, bit in enumerate(row)))
                    independent.append((layers - 2, v))
            assert independent == list(observed)
            chain.append({"core": core, "units": units, "zeros": zeros, "width": width,
                          "incoming_change": change, "width_minus_unit_cost": value,
                          "inverse_cases": evidence,
                          "first_X": depth + 11})
            if value < 0:
                ending = {"kind": "unit_budget_counterexample", "depth": depth, "seed": core,
                          "orbit": [list(state) for state in observed]}
                break
        assert ending is not None
        cases.append({"base": base, "registered_inverse_limit": initial_width + 1,
                      "chain": chain, "ending": ending})
    return {"substance": "certified finite computation", "cases": cases}


if __name__ == "__main__":
    report = audit()
    (HERE / "small-double-prefills-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))
