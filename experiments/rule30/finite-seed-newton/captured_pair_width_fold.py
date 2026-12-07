"""Decide the registered post-capture complete-width rank obstruction."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from highest_deletion_transfer import erase
from post_control_exit_budget import first_exit
from raw_parent_reduction import raw_orbit
from unit_deletion_signature import independent
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent
SOURCE = 25
ENDPOINT = 27
HORIZON = 100


def capture(states: tuple) -> int | None:
    return next((i for i, (_, v) in enumerate(states) if v & 16383 in cap_states()), None)


def signature(original: tuple, parent: tuple, i: int) -> tuple[int, int, int] | None:
    dw, v = original[i]
    dp, u = parent[i]
    return None if not v or not u else (dw, dp, v.bit_length() - u.bit_length())


def collision(row: int) -> dict | None:
    p = erase(row)
    if row & 3 != 2 or p & 3 != 2:
        return None
    original = raw_orbit(row, ENDPOINT)
    parent = raw_orbit(p, ENDPOINT)
    if first_exit(original) is not None:
        return None
    c = first_exit(parent)
    if c is None or c > SOURCE or parent[c][0] < 0 or parent[c][1] & 16383 not in cap_states():
        return None
    if original[26][0] - original[25][0] != 1 or original[27][0] - original[26][0] != -1:
        return None
    signatures = [signature(original, parent, i) for i in range(SOURCE, ENDPOINT + 1)]
    if None in signatures or signatures[0] != signatures[-1]:
        return None
    return {"parent": str(p), "parent_actual_first_X": c,
            "sigma": normalize(row)[0], "parent_sigma": normalize(p)[0],
            "signatures_25_26_27": signatures}


def audit() -> dict:
    core, parent_core = 4386, 290
    original_core_states = independent(core, HORIZON)
    parent_core_states = independent(parent_core, HORIZON)
    assert capture(original_core_states) == 28 and capture(parent_core_states) == 25
    b = max(0, -min(d for d, _ in original_core_states[:ENDPOINT + 1]),
            -min(d for d, _ in parent_core_states[:26]))
    producer = assemble(b, core)
    producer_collision = collision(producer)
    assert producer_collision is not None
    producer_original = independent(producer, 28)
    producer_parent = independent(erase(producer), ENDPOINT)
    assert first_exit(producer_parent) == 25 and first_exit(producer_original) == 28
    producer_data = [signature(producer_original, producer_parent, i)
                     for i in range(SOURCE, ENDPOINT + 1)]
    assert producer_data[0] == producer_data[2]
    assert producer_data[2][2] - producer_data[1][2] == 7
    assert producer_parent[26][0] == producer_parent[27][0]
    matches = []
    tested = 0
    sub = producer
    while True:
        tested += 1
        if (result := collision(sub)) is not None:
            matches.append((sub, result))
        if sub == 0:
            break
        sub = (sub - 1) & producer
    row, result = min(matches, key=lambda item: item[0])
    p = int(result["parent"])
    original = independent(row, HORIZON)
    parent = independent(p, HORIZON)
    first = first_exit(original)
    original_capture = capture(original)
    parent_capture = first_exit(parent)
    assert first_exit(original[:ENDPOINT + 1]) is None and parent_capture <= SOURCE
    assert parent[parent_capture][0] >= 0 and parent[parent_capture][1] & 16383 in cap_states()
    signatures = [signature(original, parent, i) for i in range(SOURCE, ENDPOINT + 1)]
    assert signatures[0] == signatures[-1]
    widths = [[original[i][1].bit_length(), parent[i][1].bit_length()]
              for i in range(SOURCE, ENDPOINT + 1)]
    initial_gap = row.bit_length() - p.bit_length()
    for i in range(SOURCE, ENDPOINT + 1):
        assert original[i][1] and parent[i][1]
        assert original[i][1].bit_length() - parent[i][1].bit_length() == \
            initial_gap - 7 * (original[i][0] - parent[i][0])
    report = {"substance": "certified finite equal-input obstruction to247; refill captured on exact relay family",
              "producer": str(producer), "producer_buffer": b,
              "producer_data": producer_collision,
              "producer_original_capture": 28, "producer_parent_actual_first_X": 25,
              "producer_actual_first_exit": first_exit(producer_original),
              "producer_refill_source": 26, "producer_refill_endpoint": 27,
              "producer_refill_increment": 7, "producer_steps_from_refill_to_X": 1,
              "row": str(row), **result, "source": SOURCE, "endpoint": ENDPOINT,
              "cube_size": tested, "realizing_submasks": [str(w) for w, _ in sorted(matches, key=lambda t: t[0])],
              "widths_25_26_27": widths,
              "original_actual_first_exit": first, "original_virtual_first_X": original_capture,
              "original_exit_kind": None if first is None else ("negative" if original[first][0] < 0 else "X"),
              "original_states": [[d, str(v)] for d, v in original[:None if first is None else first + 1]],
              "parent_states_through27": [[d, str(v)] for d, v in parent[:ENDPOINT + 1]],
              "parent_frozen_actual_history": [[d, str(v)] for d, v in parent[:parent_capture + 1]],
              "initial_width_gap": initial_gap}
    (HERE / "captured-pair-width-fold-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    report = audit()
    print(json.dumps({k: v for k, v in report.items() if k not in
                      ("original_states", "parent_states_through27", "parent_frozen_actual_history")},
                     indent=2), flush=True)
