"""Check equal debt and complete last-unit functions across one excursion."""

from __future__ import annotations

import json
from pathlib import Path

from admissibility_cube import cube
from defect_rank import normalize
from unit_deletion_signature import independent
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent


def audit() -> dict:
    result = cube(4386)
    original = independent(4386, 22)
    caps = cap_states()
    assert normalize(4386)[0] == 0 and 4386 & 3 == 2
    assert all(d >= 0 and core & 16383 not in caps for d, core in original[:22])
    assert original[22][0] == -1
    units = [k for k in range(21) if original[k + 1][0] - original[k][0] == 1]
    assert units == [3, 14]
    start, end = 10, 15
    height = original[start][0]
    assert height == 1 and original[start + 1][0] - height == -1
    assert all(d < height for d, _ in original[start + 1:end])
    assert original[end][0] == height and original[end][0] - original[end - 1][0] == 1
    memories = [max(k for k in units if k < n) for n in (start, end)]
    functions = [
        [int(control["states"][k + 1][0] - control["states"][k][0] == 1)
         for control in result["controls"]]
        for k in memories
    ]
    assert memories == [3, 14]
    assert functions[0] == functions[1] == [0] * 15 + [1]
    assert result["truth_B"][start] != result["truth_B"][end]
    proper_exits = [control["first_exit"] for control in result["controls"][:-1]]
    assert all(stop is not None and stop <= 12 for stop in proper_exits)
    assert max(control["initial_sigma"] for control in result["controls"]) == 2
    contrast_original = independent(4454, 6)
    contrast_control = independent(358, 6)
    assert all(d >= 0 and core & 16383 not in caps for d, core in contrast_original)
    assert contrast_original[1][0] == contrast_original[6][0] == 1
    assert all(contrast_original[k + 1][0] - contrast_original[k][0] == 1 for k in (0, 5))
    contrast_values = [int(contrast_control[k + 1][0] - contrast_control[k][0] == 1)
                       for k in (0, 5)]
    assert contrast_values == [1, 0]
    assert contrast_control[5][1] & 16383 in caps
    quiet = independent(3814, 17)
    quiet_units = [k for k in range(17) if quiet[k + 1][0] - quiet[k][0] == 1]
    quiet_consumptions = [k for k in range(17) if quiet[k + 1][0] - quiet[k][0] == -1]
    assert quiet_units == [0] and quiet_consumptions == [11]
    assert all(d >= 0 and core & 16383 not in caps for d, core in quiet[:17])
    assert quiet[17][0] >= 0 and quiet[17][1] & 16383 in caps
    return {
        "substance": "certified finite obstruction to195; equal arguments forbid every strict drop",
        "seed": 4386, "one_positions": result["one_positions"],
        "excursion": [start, end], "excursion_states": [
            [k, original[k][0], str(original[k][1])] for k in range(start, end + 1)],
        "latest_unit_sources": memories, "truth_C": functions,
        "truth_B_at_endpoints": [result["truth_B"][n] for n in (start, end)],
        "unit_counts_at_endpoints": [sum(k < n for k in units) for n in (start, end)],
        "controls": result["controls"],
        "minimality": "every proper initial submask exits by12, before endpoint15",
        "original_first_exit": ["negative", 22],
        "first_violated_inequality": "F_4386(1,AND4) strictly precedes itself",
        "finite_exterior_guard": 424,
        "contrast": {"seed": 4454, "control": 358, "endpoints": [1, 6],
                     "original_debts": [1, 1], "control_initial_sigma": normalize(358)[0],
                     "control_unit_values": contrast_values},
        "quiet_switch": {"seed": 3814, "unit_sources": quiet_units,
                         "consumption_sources": quiet_consumptions, "first_exit": ["X", 17],
                         "completed_unit_restoration_excursions": []},
        "scope": "full-excursion strict descent using immutable q, current debt and latest untagged unit function only",
    }


if __name__ == "__main__":
    result = audit()
    (HERE / "latest-unit-excursion-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in (
        "seed", "excursion", "excursion_states", "latest_unit_sources", "truth_C",
        "unit_counts_at_endpoints", "first_violated_inequality", "contrast")}), flush=True)
