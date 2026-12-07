"""Test erasing the highest initial one as a double-event proper witness."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import normalize
from post_control_exit_budget import first_exit, inspect_current_debt
from raw_parent_reduction import raw_orbit
from retained_double_family import CORE, proper_status
from unit_deletion_signature import independent


HERE = Path(__file__).resolve().parent


def failed_sources(row: int, endpoint: int) -> list[int]:
    if row & 3 != 2 or endpoint < 1:
        return []
    states = raw_orbit(row, endpoint)
    if first_exit(states) is not None:
        return []
    erased = row ^ (1 << (row.bit_length() - 1))
    stopped = first_exit(raw_orbit(erased, endpoint))
    return [j for j in range(endpoint) if states[j + 1][0] - states[j][0] == 2
            and stopped is not None and stopped <= j]


def audit() -> dict:
    old = json.loads((HERE / "current-debt-post-exit-verification.json").read_text())
    cases = old["node_cases"] + [old["fixture"]]
    cases += [inspect_current_debt(row) for row in (266530, 2147488034)]
    tested = [(int(case["row"]), case["first_game_exit"] - 1) for case in cases]
    tested.append((CORE, 24))
    retained = json.loads((HERE / "post-control-exit-budget-retained-rows.json").read_text())
    assert len(retained) == 31
    tested += [(int(case["row"]), case["first_exit"] - 1) for case in retained]
    for row in (9626, 163362, 2434186, 9585922, 262118):
        stopped = first_exit(raw_orbit(row, 100))
        assert stopped is not None
        tested.append((row, stopped - 1))
    tested = list(dict.fromkeys(tested))
    failures = []
    for row, endpoint in tested:
        bad = failed_sources(row, endpoint)
        if bad:
            failures.append((row, bad[0]))
    if not failures:
        return {"substance": "finite pass only;234 and its iteration remain unfinished"}
    producer, j = min(failures)
    endpoint = j + 1
    candidates = []
    row = producer
    while True:
        bad = failed_sources(row, endpoint)
        if bad:
            candidates.append((row, bad[0]))
        if row == 0:
            break
        row = (row - 1) & producer
    row, j = min(candidates)
    erased = row ^ (1 << (row.bit_length() - 1))
    original = independent(row, 100)
    control = independent(erased, j)
    assert first_exit(original[:endpoint + 1]) is None
    assert original[j + 1][0] - original[j][0] == 2
    assert first_exit(control) is not None
    stopped = first_exit(original)
    report = {"substance": "certified finite counter to234;233 checked separately",
              "producer": str(producer), "fixed_endpoint": endpoint, "row": str(row),
              "sigma": normalize(row)[0], "source": j,
              "debts": [original[j][0], original[j + 1][0]],
              "erased_initial_bit": row.bit_length() - 1, "erased_row": str(erased),
              "erased_sigma": normalize(erased)[0], "erased_first_exit": first_exit(control),
              "erased_exit_kind": "negative" if control[first_exit(control)][0] < 0 else "X",
              "erased_states": [[d, str(v)] for d, v in control],
              "unrestricted": proper_status(row, j), "first_game_exit": stopped,
              "exit_kind": None if stopped is None else ("negative" if original[stopped][0] < 0 else "X"),
              "original_states": [[d, str(v)] for d, v in original[:None if stopped is None else stopped + 1]]}
    (HERE / "highest-double-witness-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    result = audit()
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("original_states", "erased_states")}), flush=True)
