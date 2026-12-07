"""Test the proposed exclusion of doubles after full proper extinction."""

from __future__ import annotations

import json
from pathlib import Path

from post_control_exit_budget import first_exit, inspect_current_debt
from unit_deletion_signature import independent


HERE = Path(__file__).resolve().parent


def audit() -> dict:
    recorded = json.loads((HERE / "current-debt-post-exit-verification.json").read_text())
    cases = recorded["node_cases"] + [recorded["fixture"]]
    cases += [inspect_current_debt(row) for row in (266530, 2147488034)]
    found = []
    for case in cases:
        states = case["original_states"]
        for j in range(case["extinction"], case["first_game_exit"] - 1):
            if states[j + 1][0] - states[j][0] == 2:
                found.append((int(case["row"]), j, case))
                break
    if not found:
        return {"substance": "finite pass only;233 and its iteration remain unfinished"}
    row, j, case = min(found, key=lambda item: item[:2])
    states = independent(row, case["first_game_exit"])
    assert [[debt, str(v)] for debt, v in states] == case["original_states"]
    assert first_exit(states) == case["first_game_exit"]
    assert first_exit(states[:j + 2]) is None
    assert states[j + 1][0] - states[j][0] == 2
    for control in case["proper_controls"]:
        actual = independent(int(control["row"]), control["first_exit"])
        assert first_exit(actual) == control["first_exit"] <= case["extinction"] <= j
    later_unit = next((k for k in range(j + 1, case["first_game_exit"] - 1)
                       if states[k + 1][0] - states[k][0] == 1), None)
    report = {"substance": "certified finite counter to233; no219 counter inferred",
              "row": str(row), "initial_sigma": case["initial_sigma"],
              "extinction": case["extinction"], "source": j,
              "debts": [states[j][0], states[j + 1][0]],
              "first_violated_inequality": [2, 1],
              "next_admissible_unit": later_unit,
              "first_game_exit": case["first_game_exit"], "exit_kind": case["exit_kind"],
              "proper_controls": case["proper_controls"], "original_states": case["original_states"]}
    (HERE / "post-extinction-double-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    result = audit()
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("proper_controls", "original_states")}), flush=True)
