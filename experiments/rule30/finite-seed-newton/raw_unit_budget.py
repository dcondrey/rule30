"""Confront the physical-width unit budget with its registered raw switches."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
FIXTURES = (2, 130, 1154, 3714, 8194, 138, 4454, 33674, 130954)


def audit() -> dict:
    cases = []
    for raw in FIXTURES:
        sigma, core = normalize(raw)
        assert raw & 3 == 2
        states = tuple((sigma + d, v) for d, v in debt_orbit(core, 100))
        stop = next((k for k, (debt, v) in enumerate(states)
                     if debt < 0 or v & 16383 in cap_states()), None)
        end = stop if stop is not None else 100
        independent = []
        for time, row in enumerate(numbered_rows(assemble(sigma + 2, core), 4 * end, DRIVE)):
            if time % 4 == 0:
                layers, v = normalize(sum(bit << j for j, bit in enumerate(row)))
                independent.append((layers - 2, v))
        assert independent == list(states[:end + 1])
        units = 0
        failure = None
        last_admissible = stop - 1 if stop is not None else 100
        bank = []
        for k in range(last_admissible + 1):
            if k:
                units += states[k][0] - states[k - 1][0] == 1
            bank.append({"index": k, "units": units, "four_units": 4 * units,
                         "initial_physical_width": raw.bit_length()})
            if 4 * units > raw.bit_length() and failure is None:
                failure = k
        cases.append({"raw_seed": raw, "sigma": sigma, "core": core,
                      "physical_width": raw.bit_length(), "first_game_exit": stop,
                      "exit_kind": ("X" if states[end][1] & 16383 in cap_states() else "negative")
                      if stop is not None else "uncaptured_horizon",
                      "first_unit_budget_failure": failure, "admissible_units": units,
                      "bank": bank, "orbit": [list(state) for state in states[:end + 1]]})
    return {"substance": "certified finite computation with actual sigma retained", "cases": cases}


if __name__ == "__main__":
    report = audit()
    (HERE / "raw-unit-budget-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps([{key: case[key] for key in ("raw_seed", "sigma", "core", "physical_width",
                       "first_game_exit", "admissible_units", "first_unit_budget_failure")}
                      for case in report["cases"]]))
