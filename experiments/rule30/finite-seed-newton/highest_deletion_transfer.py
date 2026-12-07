"""Decide the registered highest-deletion transfer implication on retained rows."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import normalize
from post_control_exit_budget import first_exit
from raw_parent_reduction import raw_orbit
from survivors import macro
from unit_deletion_signature import independent
from verify import numbered_rows
from zero_suffix import DRIVE


HERE = Path(__file__).resolve().parent
ROWS = (1154, 3814, 4386, 4454, 33674, 336507429606, 577242250,
        36177034, 9626, 163362, 2434186, 9585922, 262118)
HORIZON = 100


def erase(row: int) -> int:
    return row ^ (1 << (row.bit_length() - 1)) if row else 0


def failure(row: int, endpoint: int | None = None) -> int | None:
    if row & 3 != 2:
        return None
    limit = HORIZON if endpoint is None else endpoint
    original = raw_orbit(row, limit)
    erased = raw_orbit(erase(row), limit)
    e = first_exit(erased)
    if e is None or e < 2 or (endpoint is not None and e != endpoint):
        return None
    if first_exit(original[:e + 1]) is not None:
        return None
    successor_control = erase(macro(row))
    if first_exit(raw_orbit(successor_control, e - 1)) is not None:
        return None
    return e


def checked_history(row: int, endpoint: int) -> dict:
    states = independent(row, endpoint)
    return {"row": str(row), "sigma": normalize(row)[0],
            "first_exit": first_exit(states),
            "states": [[d, str(v)] for d, v in states]}


def audit() -> dict:
    failures = [(row, e) for row in sorted(ROWS) if (e := failure(row)) is not None]
    if not failures:
        return {"substance": "finite pass only;236 and its iteration remain unfinished"}
    producer, endpoint = min(failures)
    candidates = []
    sub = producer
    while True:
        if failure(sub, endpoint) is not None:
            candidates.append(sub)
        if sub == 0:
            break
        sub = (sub - 1) & producer
    row = min(candidates)
    erased, successor = erase(row), macro(row)
    refreshed = erase(successor)
    original_stop = first_exit(independent(row, HORIZON))
    assert original_stop is not None and endpoint < original_stop
    original = checked_history(row, original_stop)
    control = checked_history(erased, endpoint)
    refreshed_control = checked_history(refreshed, endpoint - 1)
    assert first_exit(independent(row, endpoint)) is None
    assert first_exit(independent(erased, 1)) is None
    assert refreshed_control["first_exit"] is None
    assert control["first_exit"] == endpoint
    physical = list(numbered_rows(row, 4 * original_stop, DRIVE))
    erased_physical = list(numbered_rows(erased, 4 * endpoint, DRIVE))
    successor_physical = sum(bit << j for j, bit in enumerate(physical[4]))
    assert successor_physical == successor
    assert sum(bit << j for j, bit in enumerate(erased_physical[4])) == macro(erased)
    assert refreshed & macro(erased) == refreshed
    assert refreshed != macro(erased)
    assert normalize(refreshed)[0] == normalize(macro(erased))[0]
    assert len(physical[-1]) == max(1, row.bit_length()) + 4 * original_stop
    assert len(erased_physical[-1]) == max(1, erased.bit_length()) + 4 * endpoint
    exit_debt, exit_core = independent(erased, endpoint)[-1]
    report = {"substance": "certified finite counter to236 only", "producer": str(producer),
              "row": str(row), "endpoint": endpoint, "h": endpoint - 1,
              "minimum_within_producer_at_endpoint": str(row),
              "failing_submasks": [str(p) for p in sorted(candidates)],
              "successor": str(successor), "inherited_control": str(macro(erased)),
              "refreshed_control": str(refreshed),
              "refreshed_is_proper_submask_of_inherited": True,
              "inherited_initial_sigma": normalize(macro(erased))[0],
              "refreshed_initial_sigma": normalize(refreshed)[0],
              "erased_initial_bit": row.bit_length() - 1,
              "erased_successor_bit": successor.bit_length() - 1,
              "original": original, "erased": control, "refreshed": refreshed_control,
              "erased_exit_kind": "negative" if exit_debt < 0 else "X",
              "erased_exit_debt": exit_debt, "erased_exit_core": str(exit_core),
              "original_first_exit": original_stop,
              "original_exit_kind": "negative" if int(original["states"][-1][0]) < 0 else "X",
              "physical_original_macro_rows": [str(sum(bit << j for j, bit in enumerate(cells)))
                                               for cells in physical[::4]],
              "physical_erased_macro_rows": [str(sum(bit << j for j, bit in enumerate(cells)))
                                             for cells in erased_physical[::4]]}
    (HERE / "highest-deletion-transfer-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    result = audit()
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("original", "erased", "refreshed",
                                     "physical_original_macro_rows", "physical_erased_macro_rows")}), flush=True)
