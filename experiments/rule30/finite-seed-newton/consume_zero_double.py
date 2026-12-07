"""Certify absence of the temporal word consumption, zero, double."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import inverse_prefix, normalize
from double_zero_predecessors import verify as verify_double_cones


HERE = Path(__file__).resolve().parent


def verify() -> dict:
    parents = sorted(p for case in verify_double_cones()["cases"]
                     for p in case["eligible_parents"])
    assert len(parents) == len(set(parents)) == 28
    cases = []
    for target in parents:
        cones = inverse_prefix(target, 22)
        assert cones == inverse_prefix(target, 22, independent=True)
        eligible = [source >> 7 for source in cones if normalize(source)[0] == 1]
        assert not eligible, f"consumption predecessor for {target}"
        cases.append({"target": target, "inverse_cones": list(cones),
                      "eligible_preceding_cores": eligible})
    assert any(case["target"] == 163362 for case in cases)
    return {"substance": "certified finite computation", "target_count": 28,
            "target_core_cells": 22, "physical_input_cells": 26,
            "preceding_core_cells": 19, "cases": cases,
            "forbidden_changes": [-1, 0, 2]}


if __name__ == "__main__":
    report = verify()
    (HERE / "consume-zero-double-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "cases"}))
