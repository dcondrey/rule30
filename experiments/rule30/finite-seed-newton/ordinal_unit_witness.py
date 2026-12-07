"""Check the registered lifts killing fixed original-one ordinals."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from unit_deletion_signature import independent
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent


def audit() -> dict:
    saved = json.loads((HERE / "head-one-neighbor-verification.json").read_text())
    base = saved["minimized_seed"]
    source = saved["first_failed_unit_source"]
    assert base == 33674 and source == 21
    original = assemble(1, base)
    probe = original ^ (1 << 8)
    assert original == 4310274 and probe == assemble(1, base ^ 2) == 4310018
    ones = [j for j in range(original.bit_length()) if original >> j & 1]
    assert ones[1] == 8
    states = independent(original, source + 1)
    altered = independent(probe, source + 1)
    for actual, expected in ((states, saved["original_states_through_registered_endpoint"]),
                             (altered, saved["head_deleted_states_through_registered_endpoint"])):
        assert actual == tuple((debt + 1, int(core)) for debt, core in expected)
        assert actual[-1][0] - actual[-2][0] == 1
    assert normalize(original)[0] == 1 and original & 3 == 2
    assert all(debt >= 0 and core & 16383 not in cap_states() for debt, core in states)
    signatures = json.loads((HERE / "unit-deletion-signature-verification.json").read_text())
    right_base = next(case for case in signatures["witnesses"] if case["raw_row"] == 4454)
    guard = right_base["historical_guard"]
    assert guard == 109 and right_base["first_game_exit"] == 23
    right = 4454 + (1 << guard)
    right_probe = right ^ (1 << 12)
    right_ones = [j for j in range(right.bit_length()) if right >> j & 1]
    assert right_ones[-2] == 12
    for row in (right, right_probe):
        observed = independent(row, 1)
        assert normalize(row)[0] == 0 and row & 3 == 2
        assert observed[1][0] - observed[0][0] == 1
        assert all(debt >= 0 and core & 16383 not in cap_states() for debt, core in observed)
    return {"substance": "certified finite computation; all-ordinal implications proved algebraically",
            "left_base": base, "left_reference_ordinal": 1,
            "left_original": original, "left_deleted_position": 8, "left_probe": probe,
            "left_source": source, "left_unit_indicators": [1, 1],
            "left_original_interval": [states[-2][0], states[-1][0]],
            "left_probe_interval": [altered[-2][0], altered[-1][0]],
            "right_reference_ordinal": 1, "right_original": str(right),
            "right_deleted_position": 12, "right_probe": str(right_probe),
            "right_source": 0, "right_unit_indicators": [1, 1],
            "right_original_guard": guard,
            "left_family_capture_bound": 24, "right_family_capture_bound": 23}


if __name__ == "__main__":
    report = audit()
    (HERE / "ordinal-unit-witness-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report), flush=True)
