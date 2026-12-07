"""Two independent decisions of the registered fifteen-cell unit falsifier."""

from __future__ import annotations

import json
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory

from defect_rank import core_step
from relay_noncrossing import compile_program
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent


def direct_decision() -> dict:
    candidates = endpoints = captures = negatives = survivors = 0
    maximum_units = maximum_seed = 0
    for seed in range(2, 1 << 15, 4):
        if seed & 127 == 2:
            continue
        candidates += 1
        core, debt, units = seed, 0, 0
        for n in range(54):
            if debt < 0:
                negatives += 1
                break
            if core & 16383 in cap_states():
                captures += 1
                break
            endpoints += 1
            if 4 * units > seed.bit_length():
                return {"counterexample": seed, "endpoint": n, "units": units}
            if units > maximum_units:
                maximum_units, maximum_seed = units, seed
            if n == 53:
                survivors += 1
                break
            change, successor = core_step(core)
            if debt + change < 0:
                negatives += 1
                break
            units += change == 1
            debt += change
            core = successor
    assert candidates == captures + negatives + survivors
    return {"counterexample": None, "candidates": candidates,
            "admissible_endpoints": endpoints, "captures": captures,
            "negative_exits": negatives, "horizon_exits": survivors,
            "maximum_units": maximum_units, "least_maximum_seed": maximum_seed}


def verify() -> dict:
    packed = direct_decision()
    with TemporaryDirectory(prefix="rule30-unit-budget-") as directory:
        executable = Path(directory) / "checker"
        compile_program("check_unit_budget_15.c", executable)
        run = subprocess.run([str(executable)], input=struct.pack("<15I", *sorted(cap_states())),
                             capture_output=True, check=True)
    numbered = json.loads(run.stdout)
    assert numbered == packed, (numbered, packed)
    return {"substance": "certified finite computation", "input_width": 15,
            "horizon": 53, "physical_support_bound": 227, "decision": packed}


if __name__ == "__main__":
    report = verify()
    (HERE / "initial-unit-budget-decision.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))
