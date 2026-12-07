"""Check a debt refund after both complete control summaries have stabilized."""

from __future__ import annotations

import json
from pathlib import Path

from admissibility_cube import audit as admissibility_audit
from latest_unit_excursion import audit as latest_audit


HERE = Path(__file__).resolve().parent


def audit() -> dict:
    cube = admissibility_audit()
    latest = latest_audit()
    original = cube["controls"][-1]["states"]
    debt = [state[0] for state in original]
    counts = [sum(table) for table in cube["truth_B"]]
    resource = [count - d for count, d in zip(counts, debt)]
    increases = [k for k in range(21) if resource[k + 1] > resource[k]]
    first = increases[0]
    assert first == 10 and resource[first + 1] - resource[first] == 1
    assert counts[first] == counts[first + 1] == 2
    assert [debt[first], debt[first + 1]] == [1, 0]
    assert debt[14] == debt[21] == 0 and debt[15] == 1
    assert all(cube["truth_B"][n] == [0] * 15 + [1] for n in range(14, 22))
    units = [k for k in range(21) if debt[k + 1] - debt[k] == 1]
    assert units == [3, 14]
    memories = [max(k for k in units if k < n) for n in (14, 21)]
    functions = [
        [int(control["states"][k + 1][0] - control["states"][k][0] == 1)
         for control in cube["controls"]]
        for k in memories
    ]
    assert memories == [3, 14]
    assert functions[0] == functions[1] == [0] * 15 + [1]
    refunds = [k for k in range(15, 21) if [debt[k], debt[k + 1]] == [1, 0]]
    assert refunds == [15]
    assert all(control["first_exit"] <= 12 for control in cube["controls"][:-1])
    return {
        "substance": "certified finite refund and equal-state obstruction to198",
        "seed": 4386, "return_endpoints": [14, 21],
        "return_states": [[n, debt[n], original[n][1]] for n in (14, 21)],
        "short_return_endpoints": [14, 16],
        "short_return_states": [[n, debt[n], original[n][1]] for n in range(14, 17)],
        "debts14_through21": debt[14:22], "B_counts14_through21": counts[14:22],
        "latest_unit_sources": memories, "truth_C": functions,
        "truth_B_at_return": [cube["truth_B"][n] for n in (14, 21)],
        "first_resource_increase": {"source": first, "endpoint": first + 1,
                                    "before": resource[first], "after": resource[first + 1],
                                    "increment": 1, "failed_nonincrease": [resource[first + 1], resource[first]],
                                    "negative_exit_within": 22 - (first + 1)},
        "later_refunds": [{"source": k, "endpoint": k + 1,
                           "before": resource[k], "after": resource[k + 1], "increment": 1,
                           "negative_exit_within": 22 - (k + 1)} for k in refunds],
        "resource_values0_through21": resource[:22],
        "incompatible_inequalities": ["b <= a-1 at unit14", "a <= b at each later 1-to-0 refund"],
        "a": "F_4386(0,B_14,C_14)", "b": "F_4386(1,B_14,C_14)",
        "first_game_exit": ["negative", 22], "finite_exterior_guard": 424,
        "minimality": "every proper low submask exits by12, before the14--21 return",
        "contrast": latest["contrast"], "quiet_switch": latest["quiet_switch"],
        "scope": "potentials F_q(D,B,C) nonincreasing at every admissible step and strictly dropping at every unit",
    }


if __name__ == "__main__":
    result = audit()
    (HERE / "debt-control-refund-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in (
        "seed", "return_endpoints", "return_states", "debts14_through21",
        "short_return_endpoints", "short_return_states", "first_resource_increase",
        "later_refunds", "incompatible_inequalities")}), flush=True)
