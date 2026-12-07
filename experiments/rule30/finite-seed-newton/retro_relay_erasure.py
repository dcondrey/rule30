"""Test retroactive relay erasure as a proper-control constructor."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from g_root_width import eta
from post_control_exit_budget import first_exit
from raw_parent_reduction import physical_parent
from support_stop_cylinders import physical_history
from unit_deletion_signature import independent


HERE = Path(__file__).resolve().parent
SOURCE = 1154
K, L = 6, 21
ENDPOINT = L + 1


def audit() -> dict:
    full = independent(SOURCE, 100)
    assert first_exit(full[:ENDPOINT + 1]) is None
    assert full[K][0] == full[L][0]
    assert full[K + 1][0] - full[K][0] == full[L + 1][0] - full[L][0] == 1
    assert all(full[j + 1][0] - full[j][0] != 1 for j in range(K + 1, L))
    physical = physical_history(SOURCE, ENDPOINT)
    assert physical == tuple(assemble(debt, core) for debt, core in full[:ENDPOINT + 1])
    image = physical[-1]
    assert image & 127 == 2
    target = image >> 7
    assert target == assemble(full[ENDPOINT][0] - 1, full[ENDPOINT][1])
    inverse = [target]
    failure = None
    for reverse_step in range(1, ENDPOINT + 1):
        before = physical_parent(inverse[-1])
        if before is None:
            failure = {"reverse_step": reverse_step,
                       "target_time": ENDPOINT - reverse_step + 1,
                       "target_row": str(inverse[-1]),
                       "preimage_count": 0, "required_count": 1}
            break
        inverse.append(before)
    assert physical_history(0, 1) == (0, 2)
    controls = []
    admissible_submasks = []
    sub = SOURCE
    while True:
        states = independent(sub, ENDPOINT)
        if sub & 3 == 2 and first_exit(states) is None:
            admissible_submasks.append(sub)
        if sub != SOURCE:
            actual = physical_history(sub, ENDPOINT)
            assert eta(actual[-1]) == eta(sub) + 4 * ENDPOINT
            controls.append({"row": str(sub), "sigma": normalize(sub)[0],
                             "initial_eta": eta(sub), "image": str(actual[-1]),
                             "image_eta": eta(actual[-1]), "matches_target": actual[-1] == target,
                             "first_game_exit_through22": first_exit(states)})
        if sub == 0:
            break
        sub = (sub - 1) & SOURCE
    assert admissible_submasks == [SOURCE]
    assert not any(p["matches_target"] for p in controls)
    assert first_exit(independent(130, K)) is None
    higher_source = assemble(2, 9)
    higher_image = physical_history(higher_source, ENDPOINT)[-1]
    higher_target = higher_image >> 7
    higher_inverse = [higher_target]
    for _ in range(ENDPOINT):
        before = physical_parent(higher_inverse[-1])
        assert before is not None
        higher_inverse.append(before)
    assert higher_inverse[-1] == SOURCE
    assert SOURCE & higher_source != SOURCE
    assert first_exit(independent(SOURCE, K)) is None
    stopped = first_exit(full)
    report = {"substance": "certified finite counter to229; width obstruction proved in RESULTS.md172",
              "row": SOURCE, "sigma": normalize(SOURCE)[0], "normalized_core": normalize(SOURCE)[1],
              "sources": [K, L], "source_heights": [full[K][0], full[L][0]],
              "endpoint": ENDPOINT, "actual_image": str(image), "erased_target": str(target),
              "actual_image_width": image.bit_length(), "target_width": target.bit_length(),
              "required_initial_eta": eta(target) - 4 * ENDPOINT,
              "initial_one_indices": [j for j in range(SOURCE.bit_length()) if SOURCE >> j & 1],
              "inverse_rows": [str(row) for row in inverse], "first_inverse_failure": failure,
              "full_inverse_initial_row": None if failure else str(inverse[-1]),
              "proper_controls": controls, "target_matches": 0,
              "unrestricted_proper_survivor": 130, "survivor_sigma": normalize(130)[0],
              "first_game_exit": stopped,
              "exit_kind": "negative" if full[stopped][0] < 0 else "X",
              "extra_initial_relay": {"row": higher_source, "sigma": 2,
                                      "inverse_initial_row": higher_inverse[-1],
                                      "inverse_sigma": normalize(higher_inverse[-1])[0],
                                      "is_proper_submask": False,
                                      "inverse_rows": [str(row) for row in higher_inverse]},
              "original_states": [[debt, str(core)] for debt, core in full[:stopped + 1]]}
    (HERE / "retro-relay-erasure-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    report = audit()
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ("original_states", "inverse_rows", "proper_controls", "extra_initial_relay")}), flush=True)
