"""Certify the registered long relay-hole's common capture prefix."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from support_stop_cylinders import audit_witness
from unit_deletion_signature import independent
from zero_suffix import cap_states, stopping_witness


HERE = Path(__file__).resolve().parent


def audit() -> dict:
    core, layers, blocks = 33674, 51, 22
    seed = 128 * assemble(layers, core)
    states = independent(seed, blocks)
    assert normalize(seed) == (0, seed)
    assert seed & 32767 == 256
    units = [k for k in range(blocks) if states[k + 1][0] - states[k][0] == 1]
    first_x = next(k for k, (_, value) in enumerate(states) if value & 16383 in cap_states())
    assert units == [] and first_x == 2
    assert [d for d, _ in states] == [0] + [-1] * blocks
    extra = blocks + 1
    physical = assemble(extra, seed)
    stop = audit_witness(stopping_witness(physical, first_x))
    assert stop["stop_kind"] == "cap" and stop["stop"] == 2
    assert stop["explicit_stop_width"] == 7 * (extra - 1) + 14 == 168
    assert stop["initial_guard"] == 176
    signed_guard = stop["initial_guard"] - 7 * extra
    assert signed_guard == 15
    return {"substance": "certified finite computation; universal capture and graph implications proved in RESULTS.md",
            "reference_seed": str(seed), "reference_layers": layers, "reference_tail": core,
            "debt_record": [d for d, _ in states], "unit_sources": units,
            "first_X": first_x, "fixed_extra_relays": extra,
            "physical_stop": stop, "signed_initial_guard": signed_guard,
            "initial_prefix": seed & ((1 << signed_guard) - 1),
            "states": [[d, str(value)] for d, value in states]}


if __name__ == "__main__":
    report = audit()
    (HERE / "relay-hole-capture-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "states"}), flush=True)
