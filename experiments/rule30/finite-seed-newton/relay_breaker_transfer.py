"""Check the registered five stopping guards for the exposed-tail constructor."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from support_stop_cylinders import audit_witness
from unit_deletion_signature import analyze, independent
from zero_suffix import cap_states, stopping_witness


HERE = Path(__file__).resolve().parent


def audit() -> dict:
    tail, layers = 130954, 10
    cases = []
    exposed = independent(assemble(layers, tail), 3)
    assert normalize(tail) == (0, tail)
    assert exposed[3][0] - exposed[2][0] == 1
    for bit in range(2, 7):
        seed = assemble(layers, tail) + (1 << bit)
        assert seed & 3 == 2 and normalize(seed) == (0, seed)
        report = analyze(seed, 100)
        endpoint = report["first_game_exit"]
        assert endpoint is not None
        states = independent(seed, endpoint)
        assert all(debt >= 0 and core & 16383 not in cap_states()
                   for debt, core in states[:endpoint])
        assert states[-1][0] < 0 or states[-1][1] & 16383 in cap_states()
        assert not report["unit_source_indices"]
        witness = stopping_witness(seed, 100)
        stop = audit_witness(witness)
        assert stop["initial_guard"] <= 7 * layers
        assert not stop["unit_indices"]
        assert endpoint == witness.block + int(witness.kind == "rise")
        assert states[3][0] - states[2][0] == 0
        modified = seed ^ (1 << bit)
        assert modified == assemble(layers, tail)
        assert normalize(modified) == (layers, tail)
        cases.append({"breaker_bit": bit, "seed": str(seed),
                      "first_game_exit": endpoint,
                      "exit_kind": "negative" if states[-1][0] < 0 else "X",
                      "physical_stop": stop,
                      "original_source2_unit": False,
                      "deleted_source2_unit": True,
                      "deleted_initial_sigma": layers,
                      "original_debts": [debt for debt, _ in states],
                      "original_states": [[debt, str(core)] for debt, core in states]})
    return {"substance": "certified finite computation; finite-tail implication proved in RESULTS.md",
            "reference_tail": tail, "reference_layers": layers,
            "shared_initial_width": 7 * layers,
            "uniform_game_exit_bound": max(case["first_game_exit"] for case in cases),
            "cases": cases}


if __name__ == "__main__":
    result = audit()
    (HERE / "relay-breaker-transfer-verification.json").write_text(
        json.dumps(result, indent=2) + "\n")
    print(json.dumps({**result, "cases": [
        {key: value for key, value in case.items() if key != "original_states"}
        for case in result["cases"]]}), flush=True)
