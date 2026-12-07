"""Check exact buffered predecessor transfers for initial-support counters."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from raw_parent_reduction import numbered_raw_orbit, raw_orbit
from surplus_ancestry import ROWS
from zero_parent_reduction import FIXTURES, exact_parent
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent


def canonical_parent(row: int) -> dict | None:
    sigma, core = normalize(row)
    result = exact_parent(core)
    if result is None:
        return None
    before, change = result
    buffer = max(0, sigma - change)
    surplus = buffer + change - sigma
    parent = assemble(buffer, before)
    assert surplus == max(0, change - sigma) and 0 <= surplus <= 2
    assert parent & 3 == 2 and normalize(parent) == (buffer, before)
    assert parent.bit_length() == row.bit_length() - 4 + 7 * surplus
    return {"parent": parent, "parent_core": before, "parent_sigma": buffer,
            "parent_change": change, "surplus": surplus,
            "child_sigma": sigma, "child_core": core}


def audit() -> dict:
    old = json.loads((HERE / "highest-bit-capacity-verification.json").read_text())
    limits = {row: 100 for row in ROWS + FIXTURES}
    limits.update({case["raw_row"]: 100 for case in old["histories"]})
    saved = json.loads((HERE / "zero-before-restoration-verification.json").read_text())
    double_case = next(case for case in saved["cases"] if case["q"] == 321026)
    limits[321026] = len(double_case["q_orbit"]) - 1
    caps = cap_states()
    cases = []
    counterexamples = []
    buffer_lowerings = []
    for row, horizon in sorted(limits.items()):
        assert row & 3 == 2
        states = raw_orbit(row, horizon)
        stop = next((k for k, (debt, core) in enumerate(states)
                     if debt < 0 or core & 16383 in caps), None)
        checked = horizon if stop is None else stop
        last = checked - int(stop is not None)
        assert numbered_raw_orbit(row, checked) == states[:checked + 1]
        repeats = []
        if row in (1154, 18907394):
            repeats = [[states[k][0], states[k + 1][0]] for k in (6, 21)]
            assert repeats[0] == repeats[1]
        record = {"raw_row": row, "sigma": normalize(row)[0],
                  "first_game_exit": stop, "checked_last_endpoint": last,
                  "repeated_intervals_at_6_and_21": repeats}
        sigma, core = normalize(row)
        for endpoint in range(1, last + 1):
            if states[endpoint][0] - states[endpoint - 1][0] != 1:
                continue
            minimum = min(debt for debt, _ in states[:endpoint + 1])
            critical = max(int(core & 3 != 2), sigma - minimum)
            removed = sigma - critical
            assert removed >= 0
            lowered = assemble(critical, core)
            assert lowered & 3 == 2
            tail = raw_orbit(lowered, endpoint)
            assert tail == tuple((debt - removed, current) for debt, current in states[:endpoint + 1])
            assert min(debt for debt, _ in tail) == 0 and tail[-1][0] >= 1
            assert row.bit_count() - lowered.bit_count() == removed
            if removed:
                assert numbered_raw_orbit(lowered, endpoint) == tail
                buffer_lowerings.append({"source": row, "endpoint": endpoint,
                                         "sigma": sigma, "critical_sigma": critical,
                                         "lowered_raw_row": lowered, "removed_ones": removed,
                                         "first_zero": next(k for k, (debt, _) in enumerate(tail) if debt == 0)})
        if last < 0:
            record["excluded"] = "already in X"
            cases.append(record)
            continue
        parent = canonical_parent(row)
        record["canonical_parent"] = parent
        if parent is None:
            cases.append(record)
            continue
        p = parent["parent"]
        before = raw_orbit(p, checked + 1)
        assert numbered_raw_orbit(p, checked + 1) == before
        assert before[1:] == tuple((debt + parent["surplus"], core)
                                   for debt, core in states[:checked + 1])
        assert all(debt >= 0 and core & 16383 not in caps for debt, core in before[:last + 2])
        allowance, parent_allowance = row.bit_count(), p.bit_count()
        eligible = parent_allowance <= allowance
        added_unit = int(parent["parent_change"] == 1)
        q_units, p_units = 0, added_unit
        endpoints = []
        first_counter = None
        for end in range(last + 1):
            if end:
                q_units += int(states[end][0] - states[end - 1][0] == 1)
                p_units += int(before[end + 1][0] - before[end][0] == 1)
            assert p_units == q_units + added_unit
            if eligible and q_units > allowance:
                assert p_units > parent_allowance
            if p_units > parent_allowance and first_counter is None:
                first_counter = end + 1
            endpoints.append({"child_endpoint": end, "parent_endpoint": end + 1,
                              "child_units": q_units, "parent_units": p_units})
        if first_counter is not None:
            counterexamples.append({"parent": p, "source_child": row,
                                    "first_failed_endpoint": first_counter,
                                    "initial_ones": parent_allowance})
        record.update(child_ones=allowance, parent_ones=parent_allowance,
                      support_step_eligible=eligible,
                      width_change=p.bit_length() - row.bit_length(),
                      added_unit=added_unit, endpoints=endpoints,
                      first_parent_support_counter=first_counter)
        cases.append(record)
    return {"substance": "certified finite computation; universal ancestry reduction proved separately",
            "cases": cases, "actual_support_counters": counterexamples,
            "buffer_lowerings": buffer_lowerings}


if __name__ == "__main__":
    report = audit()
    (HERE / "support-parent-reduction-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    parents = [case for case in report["cases"] if case.get("canonical_parent") is not None]
    print(json.dumps({"sources": len(report["cases"]), "parents": len(parents),
                      "eligible": sum(case["support_step_eligible"] for case in parents),
                      "wider_eligible": [case["raw_row"] for case in parents
                                         if case["support_step_eligible"] and case["width_change"] > 0],
                      "changes": sorted({case["canonical_parent"]["parent_change"] for case in parents}),
                      "buffer_lowerings": len(report["buffer_lowerings"]),
                      "actual_support_counters": report["actual_support_counters"],
                      "named": [{key: case[key] for key in
                          ("raw_row", "canonical_parent", "child_ones", "parent_ones", "support_step_eligible")}
                          for case in parents if case["raw_row"] in (34, 4454, 32778, 321026)]}))
