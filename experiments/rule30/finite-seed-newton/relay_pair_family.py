"""Decide successive unit-height descent on a fixed core's relay family."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from post_control_exit_budget import at_endpoint, first_exit
from relay_height_witnesses import lift
from unit_deletion_signature import independent
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent
CORE = 8
HORIZON = 100


def family(core: int) -> dict:
    assert normalize(core) == (0, core)
    states = independent(core, HORIZON)
    capture = next((k for k, (_, row) in enumerate(states) if row & 16383 in cap_states()), None)
    last = HORIZON if capture is None else capture - 1
    units = [k for k in range(last) if states[k + 1][0] - states[k][0] == 1]
    pairs = []
    counters = []
    for k, l in zip(units, units[1:]):
        if states[l][0] < states[k][0]:
            continue
        n = l + 1
        buffer = max(0, -min(debt for debt, _ in states[:n + 1]))
        row = assemble(buffer, core)
        original = independent(row, n)
        assert first_exit(original) is None and row & 3 == 2
        observed = at_endpoint(row, k)
        assert observed["eligible"]
        record = {"sources": [k, l], "endpoint": n, "critical_buffer": buffer,
                  "critical_raw_row": str(row),
                  "source_heights": [original[k][0], original[l][0]]}
        if observed["extinction_observed"]:
            exits = []
            for proper, exit_at in observed["proper_exits"]:
                actual = independent(proper, exit_at)
                assert first_exit(actual) == exit_at <= k
                exits.append({"row": str(proper), "initial_sigma": normalize(proper)[0],
                              "first_exit": exit_at})
            record.update(counter=True, extinction=observed["extinction"], proper_exits=exits)
            counters.append(record)
        else:
            proper = observed["surviving_proper_control"]
            actual = independent(proper, k)
            assert proper != row and proper & row == proper and first_exit(actual) is None
            higher = lift(proper, 1)
            assert higher != lift(row, 1) and higher & lift(row, 1) == higher
            assert independent(higher, k) == tuple((debt + 1, current) for debt, current in actual)
            record.update(counter=False, proper_survivor=str(proper),
                          proper_sigma=normalize(proper)[0],
                          proper_states=[[debt, str(current)] for debt, current in actual])
        pairs.append(record)
    result = {"core": core, "capture": capture,
              "certified_all_relays": capture is not None and not counters,
              "states": [[debt, str(row)] for debt, row in states[:last + 2]],
              "unit_sources": units,
              "unit_source_heights": [states[k][0] for k in units], "pairs": pairs}
    if counters:
        selected = min(counters, key=lambda record: (int(record["critical_raw_row"]), record["endpoint"]))
        row = int(selected["critical_raw_row"])
        replay = independent(row, HORIZON)
        stopped = first_exit(replay)
        result["counter"] = {**selected, "first_game_exit": stopped,
                             "exit_kind": None if stopped is None else
                             ("negative" if replay[stopped][0] < 0 else "X"),
                             "original_states": [[debt, str(current)] for debt, current
                                                 in replay[:None if stopped is None else stopped + 1]]}
    return result


def audit() -> dict:
    report = {"substance": "registered finite critical-pair decision; all-r implication in RESULTS.md166",
              "family": family(CORE)}
    (HERE / "relay-pair-family-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    report = audit()
    result = report["family"]
    print(json.dumps({key: value for key, value in result.items() if key != "states"}), flush=True)
