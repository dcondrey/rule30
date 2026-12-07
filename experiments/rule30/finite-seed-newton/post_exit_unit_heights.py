"""Decide the registered post-extinction unit-height descent law."""

from __future__ import annotations

import json
from pathlib import Path

from post_control_exit_budget import first_exit
from unit_deletion_signature import independent


HERE = Path(__file__).resolve().parent


def violation(case: dict) -> dict | None:
    height = case["debt_at_extinction"]
    previous = None
    for source in case["post_extinction_units"]:
        actual = case["original_states"][source][0]
        bound = height if previous is None else previous[1] - 1
        if actual > bound:
            return {"source": source, "endpoint": source + 1,
                    "previous_unit": previous, "actual": actual, "bound": bound}
        previous = [source, actual]
    return None


def audit() -> dict:
    verified = json.loads((HERE / "current-debt-post-exit-verification.json").read_text())
    cases = verified["node_cases"] + [verified["fixture"]]
    failures = [(case, violation(case)) for case in cases]
    failures = [(case, failed) for case, failed in failures if failed is not None]
    if not failures:
        report = {"substance": "certified finite check; all-gap coverage proved in RESULTS.md155",
                  "counter_found": False, "checked_cases": len(cases),
                  "certificate_sha256": verified["certificate_sha256"],
                  "unit_height_sequences": [
                      {"row": case["row"], "extinction": case["extinction"],
                       "debt_at_extinction": case["debt_at_extinction"],
                       "unit_sources": case["post_extinction_units"],
                       "unit_start_heights": [case["original_states"][k][0]
                                              for k in case["post_extinction_units"]]}
                      for case in cases]}
    else:
        case, failed = min(failures, key=lambda pair: int(pair[0]["row"]))
        row = int(case["row"])
        original = independent(row, case["first_game_exit"])
        assert [[d, str(core)] for d, core in original] == case["original_states"]
        assert first_exit(original) == case["first_game_exit"]
        for control in case["proper_controls"]:
            states = independent(int(control["row"]), control["first_exit"])
            assert first_exit(states) == control["first_exit"] <= case["extinction"]
        assert case["extinction"] <= failed["source"]
        sources = [failed["source"]]
        if failed["previous_unit"] is not None:
            assert failed["previous_unit"][0] >= case["extinction"]
            sources.insert(0, failed["previous_unit"][0])
        report = {"substance": "certified finite counter to208; not an infinite escape",
                  "counter_found": True, "row": case["row"], "initial_sigma": case["initial_sigma"],
                  "extinction": case["extinction"], "debt_at_extinction": case["debt_at_extinction"],
                  "first_violated_inequality": failed,
                  "unit_pairs": [[k, [str(x) for x in original[k]], [str(x) for x in original[k + 1]]]
                                 for k in sources],
                  "proper_controls": case["proper_controls"],
                  "original_states": case["original_states"],
                  "first_game_exit": case["first_game_exit"], "exit_kind": case["exit_kind"],
                  "207_comparison": [len(case["post_extinction_units"]), case["debt_at_extinction"] + 1],
                  "minimality": "all proper initial submasks exit by E, before the fixed failed endpoint"}
    (HERE / "post-exit-unit-heights-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    result = audit()
    print(json.dumps({k: v for k, v in result.items() if k not in ("original_states", "proper_controls")}), flush=True)
