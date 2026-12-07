"""Decide all relay buffers on the two registered retained extension families."""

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
BASES = (4386, 130954)
HORIZON = 100


def capture(states: tuple) -> int | None:
    return next((i for i, (_, v) in enumerate(states) if v & 16383 in cap_states()), None)


def fails_at(row: int, source: int) -> bool:
    if row & 3 != 2:
        return False
    states = raw_orbit(row, source + 1)
    if first_exit(states) is not None or states[source + 1][0] - states[source][0] != 2:
        return False
    return first_exit(raw_orbit(erase(row), source)) is not None


def inspect(core: int, added: int) -> dict:
    states = raw_orbit(core, HORIZON)
    c = capture(states)
    endpoint = HORIZON if c is None else c
    assert independent(core, endpoint) == states[:endpoint + 1]
    last = HORIZON if c is None else c - 1
    events = []
    for j in range(last):
        if states[j + 1][0] - states[j][0] != 2:
            continue
        b = max(0, -min(d for d, _ in states[:j + 1]))
        row = assemble(b, core)
        actual = independent(row, j + 1)
        assert first_exit(actual) is None and actual[j + 1][0] - actual[j][0] == 2
        p = erase(row)
        control = independent(p, j)
        stopped = first_exit(control)
        if stopped is not None:
            assert j >= 3 and stopped >= 2
        events.append({"source": j, "buffer": b, "row": str(row), "parent": str(p),
                       "parent_sigma": normalize(p)[0], "parent_first_exit": stopped,
                       "parent_exit_kind": None if stopped is None else
                       ("negative" if control[stopped][0] < 0 else "X"),
                       "violates": stopped is not None})
    return {"core": str(core), "added_position": added, "first_X": c, "events": events,
            "states": [[d, str(v)] for d, v in states[:endpoint + 1]]}


def audit() -> dict:
    families = []
    candidates = []
    for base in BASES:
        base_states = independent(base, HORIZON)
        c = capture(base_states)
        assert c is not None
        guard = max(7, *[14 + 7 * d + 4 * i for i, (d, _) in enumerate(base_states[:c + 1])],
                    *[18 + 7 * d + 4 * i for i, (d, _) in enumerate(base_states[:c])])
        records = [inspect(base | (1 << s), s) for s in range(2, guard) if not (base >> s & 1)]
        for record in records:
            candidates.extend((int(event["row"]), event["source"]) for event in record["events"]
                              if event["violates"])
        complete = all(record["first_X"] is not None for record in records)
        families.append({"base": base, "base_first_X": c, "guard": guard, "records": records,
                         "all_near_captured": complete,
                         "uniform_first_X_bound": max(c, *(r["first_X"] for r in records)) if complete else None,
                         "base_states": [[d, str(v)] for d, v in base_states[:c + 1]]})
        print(json.dumps({"base": base, "guard": guard, "near_count": len(records),
                          "uncaptured": [r["added_position"] for r in records if r["first_X"] is None],
                          "counter_events": sum(e["violates"] for r in records for e in r["events"])}), flush=True)
    report = {"substance": "all-buffer decision on exactly two retained constructors",
              "families": families}
    if candidates:
        producer, j = min(candidates)
        matches = []
        tested = 0
        sub = producer
        while True:
            tested += 1
            if fails_at(sub, j):
                matches.append(sub)
            if sub == 0:
                break
            sub = (sub - 1) & producer
        row = min(matches)
        p = erase(row)
        states = independent(row, HORIZON)
        control = independent(p, j)
        stopped, control_stop = first_exit(states), first_exit(control)
        assert first_exit(states[:j + 2]) is None
        assert states[j + 1][0] - states[j][0] == 2 and control_stop is not None
        assert j >= 3 and control_stop >= 2
        unrestricted = proper_status(row, j)
        report["counter"] = {"producer": str(producer), "row": str(row), "source": j,
                             "sigma": normalize(row)[0], "parent": str(p),
                             "parent_sigma": normalize(p)[0], "parent_first_exit": control_stop,
                             "parent_exit_kind": "negative" if control[control_stop][0] < 0 else "X",
                             "cube_size": tested, "realizing_submasks": [str(s) for s in sorted(matches)],
                             "source_debts": [states[j][0], states[j + 1][0]],
                             "first_actual_exit": stopped, "first_virtual_X": capture(states),
                             "exit_kind": None if stopped is None else ("negative" if states[stopped][0] < 0 else "X"),
                             "unrestricted_proper": unrestricted,
                             "original_states": [[d, str(v)] for d, v in states[:None if stopped is None else stopped + 1]],
                             "control_states_through_source": [[d, str(v)] for d, v in control]}
    else:
        report["counter"] = None
    (HERE / "lifted-retained-extensions-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    report = audit()
    counter = report["counter"]
    print(json.dumps({"families": [{"base": f["base"], "base_first_X": f["base_first_X"],
                                    "guard": f["guard"], "near_count": len(f["records"]),
                                    "all_near_captured": f["all_near_captured"],
                                    "uniform_first_X_bound": f["uniform_first_X_bound"],
                                    "double_count": sum(len(r["events"]) for r in f["records"])}
                                   for f in report["families"]],
                      "counter": None if counter is None else {k: v for k, v in counter.items()
                                                                if k not in ("original_states", "control_states_through_source",
                                                                             "realizing_submasks")}}, indent=2), flush=True)
