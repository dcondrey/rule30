"""Classify all zero-change predecessors of the six double selectors."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, core_step, inverse_prefix, normalize
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states, stopping_witness


HERE = Path(__file__).resolve().parent
SELECTORS = (74890, 131046, 140426, 196582, 205962, 262118)


def verify() -> dict:
    cases = []
    all_parents = []
    for selector in SELECTORS:
        target = assemble(1, selector)
        cones = inverse_prefix(target, 25)
        assert cones == inverse_prefix(target, 25, independent=True)
        eligible = []
        for source in cones:
            layers, parent = normalize(source)
            if layers != 1:
                continue
            change, child = core_step(parent)
            assert change == 0 and child & ((1 << 18) - 1) == selector
            assert core_step(child)[0] == 2
            row = list(numbered_rows(source, 4, DRIVE))[-1]
            packed = sum(bit << j for j, bit in enumerate(row))
            assert normalize(packed) == (1, child)
            eligible.append(parent)
        cases.append({"selector": selector, "all_inverse_cones": list(cones),
                      "eligible_parents": sorted(eligible)})
        all_parents.extend(eligible)
    seed = min(all_parents)
    assert seed == 163362 and seed & 3 == 2
    orbit = debt_orbit(seed, 100)
    stop = next((k for k, (d, v) in enumerate(orbit)
                 if d < 0 or v & 16383 in cap_states()), None)
    horizon = 100 if stop is None else stop
    complete = list(orbit[:horizon + 1])
    assert [d for d, _ in complete[:3]] == [0, 0, 2]
    assert all(v & 16383 not in cap_states() for _, v in complete[:3])
    numbered = []
    for time, row in enumerate(numbered_rows(assemble(2, seed), 4 * horizon, DRIVE)):
        if time % 4:
            continue
        layers, core = normalize(sum(bit << j for j, bit in enumerate(row)))
        numbered.append((layers - 2, core))
    assert numbered == complete
    raw = stopping_witness(seed, 101)
    return {"substance": "certified finite computation", "cases": cases,
            "eligible_counts": [len(c["eligible_parents"]) for c in cases],
            "parent_cone_width": 22,
            "surviving_selectors": [c["selector"] for c in cases if c["eligible_parents"]],
            "least_witness": {"seed": seed, "sigma": 0,
                "minimum_scope": "all finite normalized cores with changes 0 then 2",
                "orbit": [list(state) for state in complete], "first_exit": stop,
                "exit_kind": None if stop is None else "negative" if complete[-1][0] < 0 else "X",
                "raw_checker": {"kind": raw.kind, "block": raw.block},
                "historical_cone_bits": max(18 + 7 * d + 4 * k
                                             for k, (d, _) in enumerate(complete))}}


if __name__ == "__main__":
    report = verify()
    (HERE / "double-zero-predecessors-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "cases"}))
