"""Decide the registered complete extension family of the retained control130."""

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


def inspect(core: int) -> dict:
    states = raw_orbit(core, HORIZON)
    capture = next((i for i, (_, v) in enumerate(states) if v & 16383 in cap_states()), None)
    endpoint = HORIZON if capture is None else capture
    assert independent(core, endpoint) == states[:endpoint + 1]
    last = HORIZON if capture is None else capture - 1
    units = [j for j in range(last) if states[j + 1][0] - states[j][0] == 1]
    events = [{"kind": "double", "source": j, "endpoint": j + 1}
              for j in range(last) if states[j + 1][0] - states[j][0] == 2]
    events += [{"kind": "pair", "source": k, "second_source": l, "endpoint": l + 1}
               for k, l in zip(units, units[1:]) if states[l][0] >= states[k][0]]
    checked = []
    for event in events:
        j, n = event["source"], event["endpoint"]
        b = max(1, -min(d for d, _ in states[:j + 1]))
        row = assemble(b, core)
        actual = independent(row, n)
        assert first_exit(actual) is None
        record = {**event, "buffer": b, "row": str(row)}
        if event["kind"] == "double":
            p = erase(row)
            control = independent(p, j)
            stopped = first_exit(control)
            record.update(highest_control=str(p), highest_sigma=normalize(p)[0],
                          highest_first_exit=stopped, violates=stopped is not None)
            if stopped is not None:
                record["unrestricted_proper"] = proper_status(row, j)
        else:
            status = proper_status(row, j)
            record.update(proper=status, violates=status["extinction_observed"])
        checked.append(record)
    return {"core": core, "capture": capture, "unit_sources": units,
            "unit_source_heights": [states[j][0] for j in units], "events": checked,
            "states": [[d, str(v)] for d, v in states[:endpoint + 1]]}


def first_failure(row: int, kind: str) -> dict | None:
    if row & 3 != 2:
        return None
    states = raw_orbit(row, HORIZON)
    stopped = first_exit(states)
    last = HORIZON if stopped is None else stopped - 1
    if kind == "double":
        control_stop = first_exit(raw_orbit(erase(row), HORIZON))
        if control_stop is None:
            return None
        j = next((i for i in range(last) if states[i + 1][0] - states[i][0] == 2
                  and control_stop <= i), None)
        return None if j is None else {"source": j, "endpoint": j + 1}
    units = [j for j in range(last) if states[j + 1][0] - states[j][0] == 1]
    for k, l in zip(units, units[1:]):
        if states[l][0] < states[k][0]:
            continue
        status = proper_status(row, k)
        if status["extinction_observed"]:
            return {"source": k, "second_source": l, "endpoint": l + 1, "proper": status}
    return None


def audit() -> dict:
    base = independent(1, HORIZON)
    capture = next((i for i, (_, v) in enumerate(base) if v & 16383 in cap_states()), None)
    control130 = independent(130, HORIZON)
    assert first_exit(control130) == 17 and control130[17][0] == -1 and control130[21][0] == 0
    assert control130 == tuple((d + 1, v) for d, v in base)
    if capture is None:
        return {"substance": "base uncaptured horizon;245 unfinished", "base_capture": None}
    guard = max(7, *[14 + 7 * d + 4 * i for i, (d, _) in enumerate(base[:capture + 1])],
                *[18 + 7 * d + 4 * i for i, (d, _) in enumerate(base[:capture])])
    records = [inspect(1 | (1 << l)) for l in range(1, guard)]
    failures = [(int(e["row"]), e["source"], e["kind"], e)
                for record in records for e in record["events"] if e["violates"]]
    nine = next(record for record in records if record["core"] == 9)
    assert 6 in nine["unit_sources"] and 21 in nine["unit_sources"]
    report = {"substance": "complete retained-parent extension decision with far-bit reduction",
              "base_core": 1, "base_capture": capture, "base_guard": guard,
              "base_states": [[d, str(v)] for d, v in base[:capture + 1]],
              "control130_first_negative_exit": 17, "control130_virtual_return": 21,
              "records": records, "all_near_captured": all(r["capture"] is not None for r in records)}
    if failures:
        producer, _, kind, _ = min(failures, key=lambda item: item[:3])
        candidates = []
        sub = producer
        while True:
            if (failure := first_failure(sub, kind)) is not None:
                candidates.append((sub, failure))
            if sub == 0:
                break
            sub = (sub - 1) & producer
        row, failure = min(candidates, key=lambda item: item[0])
        n, j = failure["endpoint"], failure["source"]
        states = independent(row, HORIZON)
        stopped = first_exit(states)
        assert first_exit(states[:n + 1]) is None
        counter = {"producer": str(producer), "row": str(row), "sigma": normalize(row)[0],
                   "kind": kind, **failure, "first_game_exit": stopped,
                   "exit_kind": None if stopped is None else ("negative" if states[stopped][0] < 0 else "X"),
                   "states": [[d, str(v)] for d, v in states[:None if stopped is None else stopped + 1]],
                   "minimized_in_producer_cube": [str(p) for p, _ in sorted(candidates, key=lambda item: item[0])]}
        if kind == "double":
            p = erase(row)
            control = independent(p, j)
            assert states[j + 1][0] - states[j][0] == 2 and first_exit(control) is not None
            counter.update(highest_control=str(p), highest_sigma=normalize(p)[0],
                           highest_first_exit=first_exit(control),
                           control_states=[[d, str(v)] for d, v in control],
                           unrestricted_proper=proper_status(row, j))
        report["counter"] = counter
    else:
        report["counter"] = None
        if report["all_near_captured"]:
            report["uniform_first_X_bound"] = max(capture, *(r["capture"] for r in records))
    (HERE / "negative-parent-extension-family-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    report = audit()
    counter = report.get("counter")
    print(json.dumps({"base_capture": report["base_capture"], "base_guard": report.get("base_guard"),
                      "near_count": len(report.get("records", [])),
                      "all_near_captured": report.get("all_near_captured"),
                      "uniform_first_X_bound": report.get("uniform_first_X_bound"),
                      "uncaptured_cores": [r["core"] for r in report.get("records", []) if r["capture"] is None],
                      "counter": None if counter is None else {k: v for k, v in counter.items()
                                                               if k not in ("states", "control_states")}}, indent=2),
          flush=True)
