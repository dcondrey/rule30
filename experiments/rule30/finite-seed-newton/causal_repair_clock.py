"""Decide the registered causal repair clock on a retained capture pair."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from highest_deletion_transfer import erase
from post_control_exit_budget import first_exit
from raw_parent_reduction import raw_orbit
from retained_double_family import proper_status
from unit_deletion_signature import independent
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
HORIZON = 100


def decide(row: int) -> dict:
    if row & 3 != 2:
        return {"status": "outside", "reason": "original head"}
    r, v = normalize(row)
    if v == 0:
        return {"status": "outside", "reason": "empty body"}
    parent = erase(row)
    parent_r, p = normalize(parent)
    if parent & 3 != 2 or parent_r != r:
        return {"status": "outside", "reason": "parent head or unequal initial sigma"}
    l = v.bit_length() - 1
    assert v == p + (1 << l) and l >= p.bit_length()
    parent_states = raw_orbit(parent, HORIZON)
    c = first_exit(parent_states)
    if c is None:
        return {"status": "unresolved", "reason": "parent has no observed exit"}
    if parent_states[c][0] < 0 or parent_states[c][1] & 16383 not in cap_states():
        return {"status": "outside", "reason": "parent first exit is negative"}
    deadline = c + (l + 3) // 4 + 2
    if deadline > HORIZON:
        return {"status": "unresolved", "reason": "deadline outside registered horizon"}
    survives = first_exit(raw_orbit(row, deadline)) is None
    return {"status": "counter" if survives else "holds", "sigma": r, "body": str(v),
            "parent": str(parent), "parent_body": str(p), "parent_first_X": c,
            "erased_body_position": l, "deadline": deadline}


def audit() -> dict:
    parent_body, body = 34, 4130
    c = first_exit(independent(parent_body, HORIZON))
    assert c == 1
    position = body.bit_length() - 1
    deadline = c + (position + 3) // 4 + 2
    relative = raw_orbit(body, deadline)
    buffer = max(0, -min(d for d, _ in relative))
    producer = assemble(buffer, body)
    assert decide(producer)["status"] == "counter"
    candidates = []
    decisions = []
    sub = producer
    while True:
        result = decide(sub)
        decisions.append({"row": str(sub), **result})
        if result["status"] == "counter":
            candidates.append((sub, result))
        if sub == 0:
            break
        sub = (sub - 1) & producer
    assert not [r for r in decisions if r["status"] == "unresolved"]
    row, result = min(candidates, key=lambda item: item[0])
    producer_states = independent(producer, HORIZON)
    producer_stop = first_exit(producer_states)
    assert producer_stop is not None
    parent, deadline, c = int(result["parent"]), result["deadline"], result["parent_first_X"]
    original = independent(row, HORIZON)
    parent_states = independent(parent, c)
    stopped = first_exit(original)
    assert first_exit(original[:deadline + 1]) is None
    assert first_exit(parent_states) == c and parent_states[-1][0] >= 0
    assert parent_states[-1][1] & 16383 in cap_states()
    assert stopped is not None and stopped > deadline
    assert parent != row and parent & row == parent
    shadow = HORIZON + 1
    r, v = normalize(row)
    parent_r, p = normalize(parent)
    physical_original = list(numbered_rows(assemble(shadow + r, v), 4 * stopped, DRIVE))
    physical_parent = list(numbered_rows(assemble(shadow + parent_r, p), 4 * c, DRIVE))
    for i, cells in enumerate(physical_original[::4]):
        packed = sum(bit << j for j, bit in enumerate(cells))
        count, core = normalize(packed)
        assert count > 0 and (count - shadow, core) == original[i]
    for i, cells in enumerate(physical_parent[::4]):
        packed = sum(bit << j for j, bit in enumerate(cells))
        count, core = normalize(packed)
        assert count > 0 and (count - shadow, core) == parent_states[i]
    scope = []
    for current, states, exit_at, info in ((row, original, stopped, result),
                                         (producer, producer_states, producer_stop, decide(producer))):
        doubles = [j for j in range(exit_at - 1) if states[j + 1][0] - states[j][0] == 2]
        failing = [j for j in doubles if j >= info["parent_first_X"]]
        scope.append({"row": str(current), "admissible_double_sources": doubles,
                      "double_sources_after_parent_X": failing,
                      "unrestricted_proper": {str(j): proper_status(current, j) for j in failing}})
    report = {"substance": "certified finite counter to246;234 scope checked separately", "producer": str(producer),
              "producer_buffer": buffer, "row": str(row), **result,
              "producer_decision": decide(producer), "producer_actual_first_exit": producer_stop,
              "producer_actual_exit_kind": "negative" if producer_states[producer_stop][0] < 0 else "X",
              "producer_states": [[d, str(v)] for d, v in producer_states[:producer_stop + 1]],
              "scope": scope,
              "decisions_in_producer_cube": sorted(decisions, key=lambda item: int(item["row"])),
              "actual_first_exit": stopped,
              "actual_exit_kind": "negative" if original[stopped][0] < 0 else "X",
              "first_failed_clock_index": deadline, "first_failed_clock_value": -1,
              "physical_shadow_relays": shadow,
              "deadline_state": [original[deadline][0], str(original[deadline][1])],
              "original_states": [[d, str(v)] for d, v in original[:stopped + 1]],
              "parent_states": [[d, str(v)] for d, v in parent_states],
              "physical_original_macro_rows": [str(sum(bit << j for j, bit in enumerate(cells)))
                                               for cells in physical_original[::4]],
              "physical_parent_macro_rows": [str(sum(bit << j for j, bit in enumerate(cells)))
                                             for cells in physical_parent[::4]]}
    (HERE / "causal-repair-clock-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    report = audit()
    print(json.dumps({k: v for k, v in report.items() if k not in
                      ("decisions_in_producer_cube", "producer_states", "original_states", "parent_states",
                       "physical_original_macro_rows", "physical_parent_macro_rows")}, indent=2), flush=True)
