"""Decide the complete seven-shape initial-X highest-erasure branch."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from highest_deletion_transfer import erase
from post_control_exit_budget import first_exit
from raw_parent_reduction import raw_orbit
from retained_double_family import proper_status
from unit_deletion_signature import independent
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent
HORIZON = 100
SHAPES = (2722, 3594, 3746, 5642, 5794, 8714, 12810)


def initial_x_shapes() -> tuple[int, ...]:
    caps = cap_states()
    candidates = set()
    for c in caps:
        for s in range(c.bit_length(), 14):
            v = c | (1 << s)
            if v not in caps:
                assert normalize(v) == (0, v)
                assert erase(v) == c
                candidates.add(v)
    result = tuple(sorted(candidates))
    assert result == SHAPES
    return result


def counter_source(row: int) -> int | None:
    if row & 3 != 2 or normalize(erase(row))[1] & 16383 not in cap_states():
        return None
    states = raw_orbit(row, HORIZON)
    stopped = first_exit(states)
    last = HORIZON if stopped is None else stopped - 1
    return next((j for j in range(last) if states[j + 1][0] - states[j][0] == 2), None)


def audit() -> dict:
    records = []
    candidates = []
    for v in initial_x_shapes():
        states = independent(v, HORIZON)
        capture = next((i for i, (_, c) in enumerate(states) if c & 16383 in cap_states()), None)
        last = HORIZON if capture is None else capture - 1
        doubles = []
        for j in range(last):
            if states[j + 1][0] - states[j][0] != 2:
                continue
            b = max(0, -min(d for d, _ in states[:j + 2]))
            row = assemble(b, v)
            actual = independent(row, j + 1)
            assert first_exit(actual) is None
            assert actual[j + 1][0] - actual[j][0] == 2
            assert first_exit(independent(erase(row), 0)) == 0
            doubles.append({"source": j, "critical_buffer": b, "row": str(row)})
            candidates.append((row, j))
        records.append({"core": v, "capture": capture, "doubles": doubles,
                        "states": [[d, str(c)] for d, c in states[:last + 2]]})
    report = {"substance": "complete initial-X erasure shape decision", "shapes": list(SHAPES),
              "shape_records": records, "all_captured": all(r["capture"] is not None for r in records)}
    if candidates:
        producer, source = min(candidates)
        smaller = []
        sub = producer
        while True:
            if (j := counter_source(sub)) is not None:
                smaller.append((sub, j))
            if sub == 0:
                break
            sub = (sub - 1) & producer
        row, source = min(smaller)
        states = independent(row, HORIZON)
        stopped = first_exit(states)
        control = erase(row)
        assert first_exit(states[:source + 2]) is None
        assert states[source + 1][0] - states[source][0] == 2
        assert first_exit(independent(control, 0)) == 0
        report["counter"] = {"producer": str(producer), "row": str(row), "source": source,
                             "sigma": normalize(row)[0], "erased": str(control),
                             "erased_sigma": normalize(control)[0], "erased_first_exit": 0,
                             "debts": [states[source][0], states[source + 1][0]],
                             "minimized_in_producer_cube": [[str(p), j] for p, j in sorted(smaller)],
                             "unrestricted_proper": proper_status(row, source),
                             "first_game_exit": stopped,
                             "exit_kind": None if stopped is None else
                             ("negative" if states[stopped][0] < 0 else "X"),
                             "states": [[d, str(c)] for d, c in states[:None if stopped is None else stopped + 1]]}
    else:
        report["counter"] = None
        if report["all_captured"]:
            report["uniform_first_X_bound"] = max(r["capture"] for r in records)
    (HERE / "initial-x-erasure-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    report = audit()
    counter = report["counter"]
    print(json.dumps({"shapes": report["shapes"], "all_captured": report["all_captured"],
                      "captures": [[r["core"], r["capture"], r["doubles"]] for r in report["shape_records"]],
                      "counter": None if counter is None else {k: v for k, v in counter.items()
                                                                if k != "states"}}, indent=2), flush=True)
