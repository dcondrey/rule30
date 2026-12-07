"""Check that a nondecreasing unit pair needs no later buffer minimum."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from post_control_exit_budget import first_exit
from unit_deletion_signature import independent


HERE = Path(__file__).resolve().parent


def audit() -> dict:
    old = json.loads((HERE / "consecutive-unit-gap-verification.json").read_text())["pairs"]
    extra = json.loads((HERE / "retro-relay-erasure-verification.json").read_text())["extra_initial_relay"]
    cases = [p for p in old if p["gain"] >= 0]
    cases.append({"row": str(extra["row"]), "sources": [6, 21], "gain": 0})
    checked = []
    for case in cases:
        row = int(case["row"])
        k, l = case["sources"]
        n = l + 1
        sigma, core = normalize(row)
        states = independent(row, n)
        assert first_exit(states) is None and states[l][0] >= states[k][0]
        assert states[k + 1][0] - states[k][0] == states[l + 1][0] - states[l][0] == 1
        assert all(states[j + 1][0] - states[j][0] != 1 for j in range(k + 1, l))
        past_minimum = min(debt for debt, _ in states[:k + 1])
        assert min(debt for debt, _ in states) == past_minimum
        buffer = max(0, sigma - past_minimum)
        critical_row = assemble(buffer, core)
        critical = independent(critical_row, n)
        assert critical == tuple((debt - sigma + buffer, v) for debt, v in states)
        assert first_exit(critical) is None
        zero = next(j for j, (debt, _) in enumerate(critical) if debt == 0)
        assert buffer <= zero <= k
        checked.append({"row": str(row), "initial_sigma": sigma, "sources": [k, l],
                        "critical_buffer": buffer, "critical_raw_row": str(critical_row),
                        "first_actual_zero": zero, "minimum_at_first_source": past_minimum,
                        "critical_is_initial_submask": critical_row & row == critical_row})
    report = {"substance": "certified finite checks; universal231 proved in RESULTS.md173", "cases": checked}
    (HERE / "historical-unit-buffer-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    result = audit()
    print(json.dumps(result), flush=True)
