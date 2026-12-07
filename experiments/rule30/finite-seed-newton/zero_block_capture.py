"""Classify the exact fifteen-cell cap decision after an initial zero block."""

from __future__ import annotations

import json
from pathlib import Path

from unit_deletion_signature import independent
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent


def audit() -> dict:
    cases = []
    for tail in range(256):
        seed = 128 * tail
        states = independent(seed, 2)
        assert [debt for debt, _ in states] == [0, -1, -1]
        prefix = states[2][1] & 16383
        cases.append({"tail_prefix": tail, "seed": seed,
                      "block2_prefix": prefix,
                      "captured_by2": prefix in cap_states()})
    captured = [case["tail_prefix"] for case in cases if case["captured_by2"]]
    exceptions = [case["tail_prefix"] for case in cases if not case["captured_by2"]]
    assert len(captured) + len(exceptions) == 256
    first_exception = min(exceptions)
    rejected = independent(128 * first_exception, 2)
    return {"substance": "certified finite truth table; finite-extension coverage proved in RESULTS.md",
            "input_guard": 15, "initial_zero_cells": 7,
            "captured_prefixes": captured, "noncaptured_prefixes": exceptions,
            "least_failed_prefix": first_exception,
            "least_counterexample_states": [[debt, str(core)] for debt, core in rejected],
            "normalized_body_exceptions": [tail for tail in exceptions if tail & 127 != 2],
            "preceding_relay_exception_parities": [parity for parity in (0, 1)
                                                   if 2 + 128 * parity in exceptions],
            "cases": cases}


if __name__ == "__main__":
    result = audit()
    (HERE / "zero-block-capture-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "cases"}), flush=True)
