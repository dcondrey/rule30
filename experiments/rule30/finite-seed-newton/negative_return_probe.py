"""Refute absorption of a negative debt in a complete virtual probe."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import normalize
from post_control_exit_budget import first_exit, history
from unit_deletion_signature import independent
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent
SOURCE = 119938
HORIZON = 54


def audit() -> dict:
    cases = []
    row = SOURCE
    while True:
        if row & 3 == 2:
            states = history(row, HORIZON)
            stopped = first_exit(states)
            if stopped is not None and states[stopped][0] < 0:
                returned = next((k for k in range(stopped + 1, HORIZON + 1)
                                 if states[k][0] >= 0), None)
                if returned is not None:
                    cases.append((row, stopped, returned))
        if row == 0:
            break
        row = (row - 1) & SOURCE
    assert cases
    row, stopped, returned = min(cases)
    states = independent(row, HORIZON)
    assert first_exit(states) == stopped and states[stopped][0] < 0
    assert all(states[k][0] < 0 for k in range(stopped, returned))
    assert states[returned][0] >= 0
    caps = cap_states()
    assert states[returned][1] & 16383 not in caps
    capture = next((k for k, (_, core) in enumerate(states) if core & 16383 in caps), None)
    report = {
        "substance": "certified finite counter to218; no renewed admissible prefix",
        "source": SOURCE, "minimized_row": row, "initial_sigma": normalize(row)[0],
        "normalized_core": normalize(row)[1], "first_game_exit": stopped,
        "first_nonnegative_return": returned, "first_virtual_X": capture,
        "first_failed_absorption_inequality": [states[returned][0], -1],
        "return_transition": [returned - 1, states[returned - 1][0], states[returned][0]],
        "intervening_rows": [[k, states[k][0], str(states[k][1])]
                             for k in range(stopped, returned + 1)],
        "all_states": [[debt, str(core)] for debt, core in states],
        "prefix_survival_at_return": False,
        "current_debt_nonnegative_and_no_X": True,
        "minimization_scope": "least initial submask of119938 with raw head01 and return by54",
    }
    (HERE / "negative-return-probe-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    result = audit()
    print(json.dumps({k: v for k, v in result.items() if k != "all_states"}), flush=True)
