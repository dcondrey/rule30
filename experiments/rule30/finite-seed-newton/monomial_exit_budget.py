"""Decide the sigma budget after restricted monomial-control extinction."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import normalize
from monomial_control_witness import pool
from post_control_exit_budget import at_endpoint, first_exit, history
from raw_parent_reduction import raw_orbit
from unit_deletion_signature import independent


HERE = Path(__file__).resolve().parent
SOURCE = 577242250
ENDPOINT = 40


def audit() -> dict:
    cases = []
    row = SOURCE
    while True:
        if row & 3 == 2:
            states = raw_orbit(row, ENDPOINT)
            if first_exit(states) is None:
                exits = [(p, first_exit(history(p, ENDPOINT))) for p in pool(row)]
                if all(stopped is not None for _, stopped in exits):
                    extinction = max(stopped for _, stopped in exits)
                    units = [k for k in range(extinction, ENDPOINT)
                             if states[k + 1][0] - states[k][0] == 1]
                    if len(units) > normalize(row)[0] + 1:
                        cases.append((row, extinction, units, exits))
        if row == 0:
            break
        row = (row - 1) & SOURCE
    assert cases
    row, extinction, units, exits = min(cases)
    sigma = normalize(row)[0]
    failed = units[sigma + 1] + 1
    original = independent(row, 100)
    assert first_exit(original[:ENDPOINT + 1]) is None
    for p, stopped in exits:
        assert first_exit(independent(p, stopped)) == stopped <= extinction
    unrestricted = at_endpoint(row, ENDPOINT)
    if unrestricted["extinction_observed"]:
        for p, stopped in unrestricted["proper_exits"]:
            assert first_exit(independent(p, stopped)) == stopped
    else:
        p = unrestricted["surviving_proper_control"]
        assert first_exit(independent(p, ENDPOINT)) is None
    stopped = first_exit(original)
    report = {"substance": "certified finite counter to228;202 checked separately",
              "source": str(SOURCE), "fixed_endpoint": ENDPOINT, "row": str(row), "sigma": sigma,
              "restricted_extinction": extinction, "late_unit_sources": units,
              "first_failed_endpoint": failed,
              "first_violated_inequality": [sigma + 2, sigma + 1],
              "restricted_exits": [[str(p), normalize(p)[0], t] for p, t in exits],
              "unrestricted": unrestricted, "first_game_exit": stopped,
              "exit_kind": None if stopped is None else ("negative" if original[stopped][0] < 0 else "X"),
              "original_states": [[debt, str(v)] for debt, v in original[:None if stopped is None else stopped + 1]]}
    (HERE / "monomial-exit-budget-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    result = audit()
    print(json.dumps({k: v for k, v in result.items() if k not in ("original_states", "restricted_exits")}), flush=True)
