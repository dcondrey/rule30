"""Check the rank obstruction after every proper control record has stopped."""

from __future__ import annotations

import json
from pathlib import Path

from admissibility_cube import audit as admissibility_audit
from debt_control_refund import audit as refund_audit
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent


def stopped_records(cube: dict, endpoint: int) -> tuple:
    records = []
    caps = cap_states()
    for control in cube["controls"][:-1]:
        observed = control["states"][:endpoint + 1]
        exit_at = next((k for k, (debt, core) in enumerate(observed)
                        if debt < 0 or int(core) & 16383 in caps), None)
        end = endpoint if exit_at is None else exit_at
        history = tuple(tuple(state) for state in observed[:end + 1])
        cause = None if exit_at is None else ("negative" if observed[exit_at][0] < 0 else "X")
        records.append((control["mask"], control["seed"], control["initial_sigma"],
                        history, exit_at, cause))
    return tuple(records)


def audit() -> dict:
    cube = admissibility_audit()
    refund = refund_audit()
    original = cube["controls"][-1]["states"]
    early = [stopped_records(cube, n) for n in (4, 5)]
    assert original[4][0] == original[5][0] == 1
    assert cube["truth_B"][4] == cube["truth_B"][5]
    assert early[0] != early[1]
    differing = [left[0] for left, right in zip(*early) if left != right]
    assert differing == [7, 9, 11]
    assert stopped_records(cube, 11) != stopped_records(cube, 12)
    assert stopped_records(cube, 12) == stopped_records(cube, 13)
    late = [stopped_records(cube, n) for n in (14, 15, 16)]
    assert late[0] == late[1] == late[2]
    assert [original[n][0] for n in (14, 15, 16)] == [0, 1, 0]
    proper_exits = [control["first_exit"] for control in cube["controls"][:-1]]
    assert max(proper_exits) == 12
    units = [k for k in range(21) if original[k + 1][0] - original[k][0] == 1]
    assert units == [3, 14]
    functions = [[int(control["states"][k + 1][0] - control["states"][k][0] == 1)
                  for control in cube["controls"]] for k in units]
    assert functions == [[0] * 15 + [1]] * 2
    assert refund["short_return_states"] == [[n, original[n][0], original[n][1]]
                                            for n in range(14, 17)]
    return {
        "substance": "certified finite equal-input return excluding201",
        "seed": cube["seed"], "initial_one_positions": cube["one_positions"],
        "proper_exits": [{"seed": control["seed"], "endpoint": control["first_exit"]}
                         for control in cube["controls"][:-1]],
        "strictly_additional_information": {
            "endpoints": [4, 5], "common_debt": 1,
            "common_B": cube["truth_B"][4],
            "different_stopped_history_masks": differing,
            "no_intervening_unit": True,
        },
        "return_states": refund["short_return_states"],
        "stopped_proper_histories_at_all_three_endpoints": late[0],
        "last_proper_exit": max(proper_exits),
        "unit_sources": units, "complete_unit_functions": functions,
        "incompatible_inequalities": ["b strictly precedes a at unit14",
                                      "a is at most b at consumption15"],
        "first_game_exit": {"kind": "negative", "endpoint": 22},
        "minimality": "all proper initial submasks exit by12, before this admissible return",
        "scope": "stepwise nonincrease and strict unit decrease for H_q(D,Xi,m199)",
        "exterior_extension_asserted": False,
    }


if __name__ == "__main__":
    result = audit()
    (HERE / "stopped-control-history-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in (
        "seed", "proper_exits", "strictly_additional_information", "return_states",
        "last_proper_exit", "incompatible_inequalities", "first_game_exit")}), flush=True)
