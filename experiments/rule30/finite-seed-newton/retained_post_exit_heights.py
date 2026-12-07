"""Confront post-extinction height descent with the retained source pool."""

from __future__ import annotations

import json
from pathlib import Path

from post_control_exit_budget import first_exit, inspect_current_debt
from post_exit_unit_heights import violation
from support_stop_cylinders import audit_witness
from unit_deletion_signature import independent
from zero_suffix import stopping_witness


HERE = Path(__file__).resolve().parent


def audit() -> dict:
    retained = json.loads((HERE / "post-control-exit-budget-retained-rows.json").read_text())
    assert len(retained) == 31
    cases = []
    failures = []
    for old in retained:
        row = int(old["row"])
        assert old["first_exit"] is not None
        original = independent(row, old["first_exit"])
        assert first_exit(original) == old["first_exit"]
        if old.get("extinction_observed"):
            case = inspect_current_debt(row)
            failed = violation(case)
            if failed is not None:
                failures.append({"case": case, "violation": failed})
            cases.append({"row": str(row), "active": True,
                          "extinction": case["extinction"],
                          "debt_at_extinction": case["debt_at_extinction"],
                          "unit_sources": case["post_extinction_units"],
                          "unit_start_heights": [case["original_states"][k][0]
                                                 for k in case["post_extinction_units"]]})
        elif old.get("outside_domain"):
            assert old["first_exit"] == 0
            cases.append({"row": str(row), "active": False, "initial_exit": True})
        else:
            proper = old["surviving_proper_control"]
            assert proper != row and proper & row == proper
            assert first_exit(independent(proper, old["last_checked_admissible_endpoint"])) is None
            cases.append({"row": str(row), "active": False, "proper_survivor": str(proper)})
    if failures:
        failed = min(failures, key=lambda record: int(record["case"]["row"]))
        case, bad = failed["case"], failed["violation"]
        sources = [bad["source"]]
        if bad["previous_unit"] is not None:
            sources.insert(0, bad["previous_unit"][0])
        result = {"substance": "certified finite counter to208; not an infinite escape",
                  "counter_found": True, "row": case["row"],
                  "initial_sigma": case["initial_sigma"], "extinction": case["extinction"],
                  "debt_at_extinction": case["debt_at_extinction"],
                  "first_violated_inequality": bad,
                  "unit_pairs": [[k, case["original_states"][k], case["original_states"][k + 1]]
                                 for k in sources],
                  "proper_controls": case["proper_controls"], "original_states": case["original_states"],
                  "first_game_exit": case["first_game_exit"], "exit_kind": case["exit_kind"],
                  "207_comparison": [len(case["post_extinction_units"]), case["debt_at_extinction"] + 1],
                  "202_comparison": case["initial_sigma_budget"],
                  "minimality": "every proper initial submask exits by E before the fixed failed endpoint"}
    else:
        cylinders = []
        for old in retained:
            row = int(old["row"])
            stop = audit_witness(stopping_witness(row, 100))
            assert stop["stop"] + int(stop["stop_kind"] == "rise") == old["first_exit"]
            cylinders.append({"base": str(row), "guard": max(stop["initial_guard"], row.bit_length()),
                              "first_game_exit": old["first_exit"], "stop": stop})
        result = {"substance": "certified finite histories; all-tail coverage proved in RESULTS.md156",
                  "counter_found": False, "cases": cases, "cylinders": cylinders}
    (HERE / "retained-post-exit-heights-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


if __name__ == "__main__":
    result = audit()
    print(json.dumps({k: v for k, v in result.items()
                      if k not in ("original_states", "proper_controls", "cases", "cylinders")}), flush=True)
