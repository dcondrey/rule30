"""Complete inverse cones and the minimum adjacent-double witness."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, core_step, inverse_prefix, normalize
from first_double_guard import SELECTORS
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states, stopping_witness


HERE = Path(__file__).resolve().parent


def verify() -> dict:
    cases = []
    parents = []
    for target in sorted(SELECTORS):
        cones = inverse_prefix(assemble(3, target), 39)
        assert cones == inverse_prefix(assemble(3, target), 39, independent=True)
        eligible = []
        for raw in cones:
            layers, source = normalize(raw)
            if layers != 1:
                continue
            change, child = core_step(source)
            assert change == 2 and child & ((1 << 18) - 1) == target
            second, last = core_step(child)
            assert second == 2
            row = list(numbered_rows(raw, 8, DRIVE))[-1]
            assert normalize(sum(bit << j for j, bit in enumerate(row))) == (5, last)
            eligible.append(source)
        cases.append({"target": target, "all_inverse_cones": list(cones),
                      "eligible_sources": sorted(eligible)})
        parents.extend(eligible)
    source = min(parents)
    assert source == 943137930
    orbit = list(debt_orbit(source, 100))
    stop = next((k for k, (d, v) in enumerate(orbit)
                 if d < 0 or v & 16383 in cap_states()), None)
    horizon = 100 if stop is None else stop
    observed = orbit[:horizon + 1]
    numbered = []
    for time, row in enumerate(numbered_rows(assemble(2, source), 4 * horizon, DRIVE)):
        if time % 4:
            continue
        layers, core = normalize(sum(bit << j for j, bit in enumerate(row)))
        numbered.append((layers - 2, core))
    assert numbered == observed
    raw = stopping_witness(source, 101)
    return {"substance": "certified finite computation", "parent_core_cells": 36,
            "cases": cases, "eligible_count": len(parents),
            "least_witness": {"seed": source, "sigma": 0,
                "minimum_scope": "finite normalized sources with changes two then two",
                "orbit": [list(state) for state in observed], "first_exit": stop,
                "exit_kind": None if stop is None else "negative" if observed[-1][0] < 0 else "X",
                "raw_checker": {"kind": raw.kind, "block": raw.block},
                "historical_cone_bits": max(18 + 7 * d + 4 * k
                                             for k, (d, _) in enumerate(observed))}}


if __name__ == "__main__":
    report = verify()
    (HERE / "double-double-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "cases"}))
