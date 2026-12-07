"""Test the registered monomial proper-control witness class."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import normalize
from post_control_exit_budget import at_endpoint, first_exit, history
from raw_parent_reduction import raw_orbit
from unit_deletion_signature import independent


HERE = Path(__file__).resolve().parent


def pool(row: int) -> list[int]:
    result = []
    sub = (row - 1) & row
    while True:
        if normalize(sub)[1].bit_count() <= 1:
            result.append(sub)
        if sub == 0:
            return sorted(result)
        sub = (sub - 1) & row


def failures(row: int, endpoint: int, universe: list[int] | None = None,
             exits: dict[int, int | None] | None = None) -> list[tuple[int, int]]:
    if row & 3 != 2:
        return []
    states = raw_orbit(row, endpoint)
    if first_exit(states) is not None:
        return []
    units = [k for k in range(endpoint) if states[k + 1][0] - states[k][0] == 1]
    controls = pool(row) if universe is None else [p for p in universe if p != row and p & row == p]
    return [(k, l) for k, l in zip(units, units[1:])
            if states[l][0] >= states[k][0]
            and all((first_exit(history(p, k)) is not None if exits is None
                     else exits[p] is not None and exits[p] <= k) for p in controls)]


def audit() -> dict:
    retained = json.loads((HERE / "consecutive-unit-gap-verification.json").read_text())["pairs"]
    retained.sort(key=lambda pair: (int(pair["row"]), pair["sources"][1]))
    producer = None
    for pair in retained:
        if pair["gain"] >= 0:
            row, endpoint = int(pair["row"]), pair["sources"][1] + 1
            if failures(row, endpoint):
                producer = row, endpoint
                break
    if producer is None:
        return {"substance": "finite pass only;226 and its iteration remain unfinished"}
    row, endpoint = producer
    print(json.dumps({"producer": str(row), "endpoint": endpoint}), flush=True)
    universe = pool(row)
    exits = {p: first_exit(raw_orbit(p, endpoint)) for p in universe}
    sub = 0
    while True:
        bad = failures(sub, endpoint, universe, exits)
        if bad:
            break
        if sub == 0:
            assert row > 0
        assert sub != row
        sub = (sub - row) & row
    row, (k, l) = sub, bad[0]
    original = independent(row, 100)
    stopped = first_exit(original)
    assert first_exit(original[:endpoint + 1]) is None
    assert original[k + 1][0] - original[k][0] == original[l + 1][0] - original[l][0] == 1
    assert all(original[j + 1][0] - original[j][0] != 1 for j in range(k + 1, l))
    assert original[l][0] >= original[k][0]
    controls = []
    for p in pool(row):
        states = independent(p, k)
        observed = first_exit(states)
        assert observed is not None and observed <= k
        controls.append({"row": str(p), "sigma": normalize(p)[0],
                         "core": str(normalize(p)[1]), "first_exit": observed,
                         "kind": "negative" if states[observed][0] < 0 else "X",
                         "states": [[d, str(v)] for d, v in states]})
    unrestricted = at_endpoint(row, k)
    if not unrestricted["extinction_observed"]:
        p = unrestricted["surviving_proper_control"]
        actual = independent(p, k)
        assert first_exit(actual) is None
        unrestricted = {"extinction_observed": False, "proper_survivor": str(p),
                        "survivor_core_ones": normalize(p)[1].bit_count(),
                        "survivor_states": [[d, str(v)] for d, v in actual]}
    else:
        for p, observed in unrestricted["proper_exits"]:
            assert first_exit(independent(p, observed)) == observed
    report = {"substance": "certified finite counter to226;219 compared separately",
              "producer_row": str(producer[0]), "minimization_endpoint": endpoint,
              "row": str(row), "sigma": normalize(row)[0], "sources": [k, l],
              "source_heights": [original[k][0], original[l][0]],
              "first_failed_survival_inequality": [0, 1],
              "restricted_controls": controls, "unrestricted": unrestricted,
              "first_game_exit": stopped,
              "exit_kind": None if stopped is None else ("negative" if original[stopped][0] < 0 else "X"),
              "original_states": [[d, str(v)] for d, v in original[:None if stopped is None else stopped + 1]]}
    (HERE / "monomial-control-witness-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    result = audit()
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("restricted_controls", "original_states")}), flush=True)
