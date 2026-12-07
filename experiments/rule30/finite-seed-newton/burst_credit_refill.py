"""Decide the delayed-bit sigma allowance after the retained three-unit burst."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from defect_rank import normalize
from post_control_exit_budget import at_endpoint, checked_counter, first_exit, history, minimize
from post_exit_unit_heights import violation
from support_stop_cylinders import audit_witness
from unit_deletion_signature import independent
from zero_suffix import stopping_witness


HERE = Path(__file__).resolve().parent
BASE = 130954
HORIZON = 100


def audit(near: bool = False) -> dict:
    base = independent(BASE, 13)
    assert first_exit(base) == 13 and normalize(BASE)[0] == 0
    assert [base[k][0] for k in range(4)] == [0, 1, 2, 3]
    early_guard = max(*[14 + 7 * debt + 4 * k for k, (debt, _) in enumerate(base[:4])],
                      *[18 + 7 * debt + 4 * k for k, (debt, _) in enumerate(base[:3])])
    assert early_guard == 47
    stop = audit_witness(stopping_witness(BASE, HORIZON))
    assert stop["stop_kind"] == "cap" and stop["stop"] == 13
    assert stop["initial_guard"] == 73
    cases = []
    failures = []
    indices = range(2, early_guard) if near else range(early_guard, stop["initial_guard"])
    for bit in indices:
        if BASE >> bit & 1:
            continue
        row = BASE | (1 << bit)
        states = history(row, HORIZON)
        exit_at = first_exit(states)
        end = HORIZON if exit_at is None else exit_at
        assert independent(row, end) == states[:end + 1]
        assert normalize(row)[0] == 0
        preserves_burst = [states[k][0] for k in range(4)] == [0, 1, 2, 3] and first_exit(states[:4]) is None
        if not near:
            assert preserves_burst
        last = HORIZON if exit_at is None else exit_at - 1
        if last < 0:
            cases.append({"bit": bit, "row": str(row), "first_exit": exit_at,
                          "extinction_observed": False, "initial_exit": True})
            continue
        data = at_endpoint(row, last)
        case = {"bit": bit, "row": str(row), "first_exit": exit_at,
                "exit_kind": None if exit_at is None else ("negative" if states[exit_at][0] < 0 else "X"),
                "last_admissible_endpoint": last,
                "extinction_observed": data["extinction_observed"], "preserves_burst": preserves_burst}
        if data["extinction_observed"]:
            extinction = data["extinction"]
            for control, observed_exit in data["proper_exits"]:
                assert first_exit(independent(control, observed_exit)) == observed_exit
            sources = [k for k in range(extinction, last) if states[k + 1][0] - states[k][0] == 1]
            height = states[extinction][0]
            height_case = {"debt_at_extinction": height, "post_extinction_units": sources,
                           "original_states": states}
            case.update(extinction=extinction, debt_at_extinction=height,
                        post_extinction_units=sources, sigma_budget_violated=len(sources) > 1,
                        current_debt_budget_violated=len(sources) > height + 1,
                        height_violation=violation(height_case))
            if len(sources) > 1:
                failures.append(case)
        else:
            case["proper_survivor"] = str(data["surviving_proper_control"])
            assert first_exit(independent(data["surviving_proper_control"], last)) is None
        cases.append(case)
        print(json.dumps(case), flush=True)
    result = {"substance": "registered finite delayed-credit decision", "near": near,
              "base": BASE, "preserved_burst_guard": early_guard, "base_stop": stop,
              "cases": cases, "sigma_budget_failure_bits": [case["bit"] for case in failures],
              "current_debt_failure_bits": [case["bit"] for case in cases if case.get("current_debt_budget_violated")],
              "height_failure_bits": [case["bit"] for case in cases if case.get("height_violation")],
              "uncaptured_bits": [case["bit"] for case in cases if case["first_exit"] is None]}
    if failures:
        first = min(failures, key=lambda case: int(case["row"]))
        producer = int(first["row"])
        endpoint = first["post_extinction_units"][1] + 1
        row = minimize(producer, endpoint)
        counter = checked_counter(row, endpoint, producer)
        (HERE / "burst-credit-counter-verification.json").write_text(json.dumps(counter, indent=2) + "\n")
        result["counter"] = {key: counter[key] for key in (
            "minimized_row", "initial_sigma", "extinction", "first_failed_endpoint",
            "first_violated_inequality", "first_game_exit")}
        print(json.dumps(result["counter"]), flush=True)
    prefix = "burst-credit-near" if near else "burst-credit-refill"
    (HERE / f"{prefix}-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--near", action="store_true")
    audit(near=parser.parse_args().near)
