"""Refute one-deletion detection of full proper-control extinction."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import normalize
from post_control_exit_budget import first_exit, history
from unit_deletion_signature import independent


HERE = Path(__file__).resolve().parent
SOURCE = 8590065546
CHECKPOINT = 35


def audit() -> dict:
    exits = {}
    submask = SOURCE
    while True:
        exits[submask] = first_exit(history(submask, CHECKPOINT))
        if submask == 0:
            break
        submask = (submask - 1) & SOURCE
    alive = sorted(row for row, exit_at in exits.items() if exit_at is None)
    chosen = None
    for row in alive:
        single = [row ^ (1 << bit) for bit in range(row.bit_length()) if row >> bit & 1]
        if any(exits[control] is None for control in single):
            continue
        proper = next((control for control in alive if control != row and control & row == control), None)
        if proper is not None:
            chosen = row, proper, single
            break
    assert chosen is not None
    row, proper, single = chosen
    assert row & 3 == 2
    original = independent(row, CHECKPOINT)
    survivor = independent(proper, CHECKPOINT)
    assert first_exit(original) is None and first_exit(survivor) is None
    singles = []
    for control in single:
        exit_at = exits[control]
        assert exit_at is not None
        states = independent(control, exit_at)
        assert first_exit(states) == exit_at
        singles.append({"removed_bit": (row ^ control).bit_length() - 1,
                        "row": str(control), "initial_sigma": normalize(control)[0],
                        "first_exit": exit_at,
                        "exit_kind": "negative" if states[-1][0] < 0 else "X"})
    first_false = max(control["first_exit"] for control in singles)
    assert first_false <= CHECKPOINT
    complete = independent(row, 100)
    original_exit = first_exit(complete)
    if original_exit is not None:
        complete = complete[:original_exit + 1]
    report = {
        "substance": "certified finite counter to216; not an infinite escape",
        "source": str(SOURCE), "checkpoint": CHECKPOINT,
        "minimized_original": str(row), "initial_sigma": normalize(row)[0],
        "proper_survivor": str(proper), "proper_initial_sigma": normalize(proper)[0],
        "erased_bits": [bit for bit in range(row.bit_length()) if (row ^ proper) >> bit & 1],
        "one_deletion_exits": singles, "first_false_proxy_endpoint": first_false,
        "first_violated_inequality": [1, 0],
        "original_state_at_proxy": [str(x) for x in original[first_false]],
        "proper_state_at_proxy": [str(x) for x in survivor[first_false]],
        "proper_states_through_checkpoint": [[d, str(core)] for d, core in survivor],
        "first_game_exit": original_exit,
        "original_exit_kind": None if original_exit is None else ("negative" if complete[-1][0] < 0 else "X"),
        "original_states_through_exit_or100": [[d, str(core)] for d, core in complete],
        "minimization": {"domain": "all initial submasks of the retained source at fixed endpoint35",
                         "tested_submasks": len(exits), "surviving_submasks": len(alive),
                         "selection": "least integer q with the proxy gap; least surviving proper p"},
        "scope": "216 only; no failure of full-cube202,207,208 is inferred",
    }
    (HERE / "one-deletion-extinction-proxy-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    result = audit()
    print(json.dumps({k: v for k, v in result.items()
                      if k not in ("proper_states_through_checkpoint", "original_states_through_exit_or100")}), flush=True)
