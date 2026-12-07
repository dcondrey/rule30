"""Check the unit-capacity increment for one added highest initial bit."""

from __future__ import annotations

from functools import cache
import json
from pathlib import Path

from defect_rank import normalize
from raw_parent_reduction import numbered_raw_orbit, raw_orbit
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent


@cache
def history(row: int) -> dict:
    states = raw_orbit(row, 100)
    stop = next((k for k, (debt, core) in enumerate(states)
                 if debt < 0 or core & 16383 in cap_states()), None)
    checked = 100 if stop is None else stop
    last = checked - int(stop is not None)
    assert numbered_raw_orbit(row, checked) == states[:checked + 1]
    sigma, core = normalize(row)
    events = [k for k in range(last) if states[k + 1][0] - states[k][0] == 1]
    doubles = [k for k in range(last) if states[k + 1][0] - states[k][0] == 2]
    return {"raw_row": row, "sigma": sigma, "normalized_core": core,
            "initial_ones": row.bit_count(), "width": row.bit_length(),
            "first_game_exit": stop, "unit_source_indices": events,
            "double_source_indices": doubles,
            "admissible_units": len(events),
            "certified_capacity": None if stop is None else len(events),
            "exit_debt": None if stop is None else states[stop][0],
            "exit_has_X": None if stop is None else states[stop][1] & 16383 in cap_states(),
            "exit_change": None if stop in (None, 0) else states[stop][0] - states[stop - 1][0],
            "states": [list(state) for state in states[:checked + 1]]}


def compare(base: int, added_bit: int) -> dict:
    assert base & 3 == 2 and added_bit >= base.bit_length()
    child = base + (1 << added_bit)
    before, after = history(base), history(child)
    capacity = before["certified_capacity"]
    budget = None if capacity is None else capacity + 1
    failure = None
    if budget is not None and after["admissible_units"] > budget:
        failure = after["unit_source_indices"][budget] + 1
        debt, core = after["states"][failure]
        assert debt >= 0 and core & 16383 not in cap_states()
    return {"base": base, "child": child, "added_bit": added_bit,
            "base_sigma": before["sigma"], "child_sigma": after["sigma"],
            "base_units": capacity, "child_units": after["certified_capacity"],
            "proposed_budget": budget, "first_failed_endpoint": failure,
            "capacity_increment": None if capacity is None or after["certified_capacity"] is None
            else after["certified_capacity"] - capacity,
            "base_exit": before["first_game_exit"], "child_exit": after["first_game_exit"],
            "exit_resolved": capacity is not None and after["certified_capacity"] is not None}


def submask_pairs(base: int, added_bit: int) -> list[dict]:
    pairs = []
    sub = base
    while True:
        if sub & 3 == 2:
            pairs.append(compare(sub, added_bit))
        if sub == 0:
            break
        sub = (sub - 1) & base
    return sorted(pairs, key=lambda case: case["child"])


def audit() -> dict:
    normalized_pairs = submask_pairs(358, 12)
    raw_pairs = submask_pairs(130, 10)
    switches = [compare(base, child.bit_length() - 1) for base, child in
                ((2, 130), (130, 1154), (2130178, 18907394), (1766, 3814), (358, 4454))]
    for case, (_, child) in zip(switches, ((2, 130), (130, 1154),
                                         (2130178, 18907394), (1766, 3814), (358, 4454))):
        assert case["child"] == child
    failures = [case for case in normalized_pairs if case["first_failed_endpoint"] is not None]
    raw_failures = [case for case in raw_pairs if case["first_failed_endpoint"] is not None]
    unresolved = [case for case in normalized_pairs + raw_pairs + switches if not case["exit_resolved"]]
    minima = [failures[0], raw_failures[0]]
    repetitions = []
    for row in (1154, 18907394):
        states = history(row)["states"]
        intervals = [[states[k][0], states[k + 1][0]] for k in (6, 21)]
        assert intervals[0] == intervals[1]
        repetitions.append({"raw_row": row, "intervals_at_6_and_21": intervals})
    return {"substance": "certified finite computation; universal increment law refuted",
            "normalized_submask_pairs": normalized_pairs, "raw_submask_pairs": raw_pairs,
            "switches": switches, "minimum_failures": minima, "unresolved": unresolved,
            "repeated_core9_intervals": repetitions,
            "histories": [history(row) for row in sorted({case[key] for case in
                normalized_pairs + raw_pairs + switches for key in ("base", "child")})]}


if __name__ == "__main__":
    report = audit()
    (HERE / "highest-bit-capacity-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"minimum_failures": report["minimum_failures"],
                      "switches": report["switches"], "unresolved": report["unresolved"]}))
