"""Decide the registered one-bit refill after the proper4386 stop guards."""

from __future__ import annotations

import json
from pathlib import Path

from admissibility_cube import audit as cube_audit
from defect_rank import normalize
from post_control_exit_budget import checked_counter, first_exit, history, minimize
from support_stop_cylinders import audit_witness
from unit_deletion_signature import independent
from zero_suffix import stopping_witness


HERE = Path(__file__).resolve().parent
BASE = 4386
HORIZON = 100


def audit() -> dict:
    cube = cube_audit()
    assert cube["seed"] == BASE
    proper = []
    for control in cube["controls"][:-1]:
        row, exit_at = control["seed"], control["first_exit"]
        if row & 3 != 2:
            assert normalize(row)[0] == 0
            assert first_exit(independent(row, 1)) == exit_at <= 1
            guard, stop = 14, None
        else:
            stop = audit_witness(stopping_witness(row, HORIZON))
            guard = stop["initial_guard"]
            assert stop["stop"] + int(stop["stop_kind"] == "rise") == exit_at
        proper.append({"row": row, "exit": exit_at, "guard": guard, "physical_stop": stop})
    maximum = max(case["guard"] for case in proper)
    old_extinction = max(case["exit"] for case in proper)
    base_stop = audit_witness(stopping_witness(BASE, HORIZON))
    base_guard = base_stop["initial_guard"]
    base_exit = first_exit(independent(BASE, 22))
    assert base_exit == 22 and old_extinction == 12
    assert base_stop["stop"] + int(base_stop["stop_kind"] == "rise") == base_exit
    cases = []
    failures = []
    for bit in range(maximum, base_guard):
        row = BASE | (1 << bit)
        assert normalize(row)[0] == 0
        states = history(row, HORIZON)
        exit_at = first_exit(states)
        end = HORIZON if exit_at is None else exit_at
        assert independent(row, end) == states[:end + 1]
        exits = {BASE: base_exit}
        for control in proper:
            for altered in (control["row"], control["row"] | (1 << bit)):
                assert first_exit(history(altered, base_exit)) == control["exit"]
                exits[altered] = control["exit"]
        assert len(exits) == 31 and max(exits.values()) == base_exit
        last = HORIZON if exit_at is None else exit_at - 1
        units = [k for k in range(max(last, 0)) if states[k + 1][0] - states[k][0] == 1]
        late = [k for k in units if k >= base_exit]
        case = {"bit": bit, "row": str(row), "initial_sigma": 0,
                "first_exit": exit_at,
                "exit_kind": None if exit_at is None else ("negative" if states[exit_at][0] < 0 else "X"),
                "last_admissible_endpoint": last, "unit_sources": units,
                "proper_extinction": base_exit, "post_extinction_units": late,
                "budget_violated": len(late) > 1,
                "exit_state": None if exit_at is None else [str(x) for x in states[exit_at]]}
        cases.append(case)
        if len(late) > 1:
            failures.append(case)
    result = {"substance": "certified finite computation; infinite-index coverage proved separately",
              "base": BASE, "base_stop": base_stop, "proper_control_guards": proper,
              "proper_guard": maximum, "base_guard": base_guard,
              "old_extinction": old_extinction, "new_extinction": base_exit,
              "extinction_increment": base_exit - old_extinction,
              "fixed_exit_bound": HORIZON,
              "cases": cases, "all_exposed_exit_within_bound": all(case["first_exit"] is not None for case in cases),
              "budget_failure_bits": [case["bit"] for case in failures],
              "uncaptured_bits": [case["bit"] for case in cases if case["first_exit"] is None]}
    if failures:
        first = min(failures, key=lambda case: int(case["row"]))
        producer = int(first["row"])
        endpoint = first["post_extinction_units"][1] + 1
        minimized = minimize(producer, endpoint)
        counter = checked_counter(minimized, endpoint, producer)
        (HERE / "post-control-exit-budget-counter-verification.json").write_text(json.dumps(counter, indent=2) + "\n")
        result["counter"] = {key: counter[key] for key in (
            "minimized_row", "initial_sigma", "extinction", "first_failed_endpoint",
            "first_violated_inequality", "first_game_exit")}
    return result


def near_extensions() -> dict:
    previous = json.loads((HERE / "delayed-control-refill-verification.json").read_text())
    assert previous["base"] == BASE and previous["proper_guard"] == 45
    assert previous["base_guard"] == 85 and previous["all_exposed_exit_within_bound"]
    cases = []
    failures = []
    for bit in range(2, previous["proper_guard"]):
        if BASE >> bit & 1:
            continue
        row = BASE | (1 << bit)
        states = history(row, HORIZON)
        exit_at = first_exit(states)
        end = HORIZON if exit_at is None else exit_at
        assert independent(row, end) == states[:end + 1]
        controls = []
        submask = (row - 1) & row
        while True:
            control_states = history(submask, 41)
            control_exit = first_exit(control_states)
            assert control_exit is not None and control_exit <= 41
            assert first_exit(independent(submask, control_exit)) == control_exit
            controls.append({"row": str(submask), "sigma": normalize(submask)[0],
                             "first_exit": control_exit})
            if submask == 0:
                break
            submask = (submask - 1) & row
        assert len(controls) == 31
        extinction = max(control["first_exit"] for control in controls)
        last = HORIZON if exit_at is None else exit_at - 1
        units = [k for k in range(max(last, 0)) if states[k + 1][0] - states[k][0] == 1]
        late = [k for k in units if k >= extinction]
        case = {"bit": bit, "row": str(row), "initial_sigma": normalize(row)[0],
                "first_exit": exit_at,
                "exit_kind": None if exit_at is None else ("negative" if states[exit_at][0] < 0 else "X"),
                "proper_controls": controls, "proper_extinction": extinction,
                "unit_sources": units, "post_extinction_units": late,
                "budget_violated": len(late) > normalize(row)[0] + 1,
                "exit_state": None if exit_at is None else [str(x) for x in states[exit_at]]}
        cases.append(case)
        if case["budget_violated"]:
            failures.append(case)
    assert len(cases) == 40
    result = {"substance": "certified finite computation; complete one-bit coverage proved in RESULTS.md153",
              "base": BASE, "near_cases": cases,
              "far_verification": "delayed-control-refill-verification.json",
              "fixed_exit_bound": HORIZON,
              "all_near_exit_within_bound": all(case["first_exit"] is not None for case in cases),
              "budget_failure_bits": [case["bit"] for case in failures],
              "uncaptured_bits": [case["bit"] for case in cases if case["first_exit"] is None]}
    if failures:
        first = min(failures, key=lambda case: int(case["row"]))
        producer = int(first["row"])
        endpoint = first["post_extinction_units"][normalize(producer)[0] + 1] + 1
        minimized = minimize(producer, endpoint)
        counter = checked_counter(minimized, endpoint, producer)
        (HERE / "post-control-exit-budget-counter-verification.json").write_text(json.dumps(counter, indent=2) + "\n")
        result["counter"] = {key: counter[key] for key in (
            "minimized_row", "initial_sigma", "extinction", "first_failed_endpoint",
            "first_violated_inequality", "first_game_exit")}
    (HERE / "one-bit-control-refill-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def late_degrees() -> dict:
    near = json.loads((HERE / "one-bit-control-refill-verification.json").read_text())
    assert near["all_near_exit_within_bound"]
    checked = []
    for case in near["near_cases"]:
        for ordinal, source in enumerate(case["unit_sources"], 1):
            if source < 22:
                continue
            row = int(case["row"])
            original = independent(row, source + 1)
            assert first_exit(original) is None
            assert original[-1][0] - original[-2][0] == 1
            probes = []
            neighbors = []
            for bit in range(row.bit_length()):
                if not row >> bit & 1:
                    continue
                states = independent(row ^ (1 << bit), source + 1)
                unit = states[-1][0] - states[-2][0] == 1
                if not unit:
                    neighbors.append(bit)
                probes.append({"removed_bit": bit, "initial_sigma": normalize(row ^ (1 << bit))[0],
                               "source_debt": states[-2][0], "endpoint_debt": states[-1][0],
                               "unit": unit})
            record = {"row": str(row), "source": source, "unit_ordinal": ordinal,
                      "neighbor_columns": neighbors, "degree": len(neighbors), "probes": probes}
            checked.append(record)
            if len(neighbors) < ordinal:
                from early_chronological_degree import checked_witness, predicate
                producer = row
                while True:
                    for bit in range(row.bit_length() - 1, 1, -1):
                        if row >> bit & 1 and predicate(row ^ (1 << bit), source):
                            row ^= 1 << bit
                            break
                    else:
                        break
                counter = checked_witness(row, source, producer)
                (HERE / "one-bit-control-degree-counter.json").write_text(json.dumps(counter, indent=2) + "\n")
                return {"status": "finite179 counter", "counter_file": "one-bit-control-degree-counter.json"}
    report = {"substance": "certified finite exceptional rows; full constructor coverage proved in RESULTS.md153",
              "base": BASE, "late_rows": checked,
              "all_degrees_cover_ordinal": True,
              "earlier_source_coverage": "148/132 for every finite normalized input at sources0..21",
              "scope": "all-source179, Hall and S0 for every valid one-bit extension of4386"}
    (HERE / "one-bit-control-degree-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    report = audit()
    (HERE / "delayed-control-refill-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ("proper_control_guards", "cases")}), flush=True)
