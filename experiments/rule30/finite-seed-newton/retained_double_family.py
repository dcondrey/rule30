"""Decide post-extinction doubles and unit pairs on a retained relay family."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from post_control_exit_budget import first_exit
from raw_parent_reduction import raw_orbit
from relay_height_witnesses import lift
from unit_deletion_signature import independent
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent
CORE = 336507429606
HORIZON = 100


def proper_status(row: int, source: int) -> dict:
    exits = {}
    one_deletions = [row ^ (1 << j) for j in range(row.bit_length()) if row >> j & 1]

    def controls():
        yield from one_deletions
        sub = (row - 1) & row
        while True:
            if sub not in exits:
                yield sub
            if sub == 0:
                return
            sub = (sub - 1) & row

    for p in controls():
        stopped = first_exit(raw_orbit(p, source))
        if stopped is None:
            actual = independent(p, source)
            assert p != row and p & row == p and first_exit(actual) is None
            return {"extinction_observed": False, "proper_survivor": str(p),
                    "proper_sigma": normalize(p)[0],
                    "proper_states": [[d, str(v)] for d, v in actual]}
        exits[p] = stopped
    assert len(exits) == (1 << row.bit_count()) - 1
    for p, stopped in exits.items():
        assert first_exit(independent(p, stopped)) == stopped
    return {"extinction_observed": True, "extinction": max(exits.values()),
            "proper_exits": [[str(p), normalize(p)[0], stopped] for p, stopped in sorted(exits.items())]}


def audit(core: int = CORE) -> dict:
    states = independent(core, HORIZON)
    assert normalize(core) == (0, core)
    capture = next((k for k, (_, v) in enumerate(states) if v & 16383 in cap_states()), None)
    last = HORIZON if capture is None else capture - 1
    units = [k for k in range(last) if states[k + 1][0] - states[k][0] == 1]
    events = [{"kind": "double", "source": j, "endpoint": j + 1}
              for j in range(last) if states[j + 1][0] - states[j][0] == 2]
    events += [{"kind": "pair", "source": k, "second_source": l, "endpoint": l + 1}
               for k, l in zip(units, units[1:]) if states[l][0] >= states[k][0]]
    checked = []
    for event in events:
        j, n = event["source"], event["endpoint"]
        buffer = max(0, -min(d for d, _ in states[:j + 1]))
        assert min(d for d, _ in states[:n + 1]) == min(d for d, _ in states[:j + 1])
        row = assemble(buffer, core)
        actual = independent(row, n)
        assert first_exit(actual) is None
        status = proper_status(row, j)
        if not status["extinction_observed"]:
            p = int(status["proper_survivor"])
            higher = lift(p, 1)
            assert higher & lift(row, 1) == higher and higher != lift(row, 1)
            assert independent(higher, j) == tuple((d + 1, v) for d, v in independent(p, j))
        record = {**event, "critical_buffer": buffer, "critical_raw_row": str(row), **status}
        if event["kind"] == "double":
            erased = row ^ (1 << (row.bit_length() - 1))
            control = independent(erased, j)
            record.update(highest_control_row=str(erased), highest_control_sigma=normalize(erased)[0],
                          highest_first_exit=first_exit(control))
        checked.append(record)
    counters = [event for event in checked if event["extinction_observed"]]
    selected = min(counters, key=lambda event: (int(event["critical_raw_row"]), event["endpoint"])) if counters else None
    report = {"substance": "registered critical-event decision; universal family implication in RESULTS.md174",
              "core": core, "capture": capture, "unit_sources": units,
              "unit_source_heights": [states[k][0] for k in units], "events": checked,
              "certified_all_relays": capture is not None and not counters,
              "counter": selected,
              "states": [[d, str(v)] for d, v in states[:last + 2]]}
    if capture is not None:
        report["core_guard"] = max(core.bit_length(), 7,
                                   *[14 + 7 * d + 4 * k for k, (d, _) in enumerate(states[:capture + 1])],
                                   *[18 + 7 * d + 4 * k for k, (d, _) in enumerate(states[:capture])])
    if selected is not None:
        row = int(selected["critical_raw_row"])
        replay = independent(row, HORIZON)
        stopped = first_exit(replay)
        report["counter_first_game_exit"] = stopped
        report["counter_exit_kind"] = None if stopped is None else ("negative" if replay[stopped][0] < 0 else "X")
    name = "retained-double-family-verification.json" if core == CORE else f"relay-double-{core}-verification.json"
    (HERE / name).write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    result = audit()
    print(json.dumps({key: value for key, value in result.items() if key not in ("states", "events")}), flush=True)
