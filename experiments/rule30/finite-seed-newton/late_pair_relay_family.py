"""Check the full relay family and sealed exterior of the226 witness."""

from __future__ import annotations

import json
from pathlib import Path

from post_control_exit_budget import first_exit
from relay_pair_family import family
from unit_deletion_signature import independent
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent
CORE = 577242250


def audit() -> dict:
    case = family(CORE)
    capture = case["capture"]
    assert capture is not None
    states = case["states"]
    guard = max(CORE.bit_length(), 7,
                *[14 + 7 * debt + 4 * k for k, (debt, _) in enumerate(states)],
                *[18 + 7 * debt + 4 * k for k, (debt, _) in enumerate(states[:-1])])
    extended = CORE | (1 << guard)
    actual = independent(extended, capture)
    assert [debt for debt, _ in actual] == [debt for debt, _ in states]
    assert [row & 16383 for _, row in actual] == [int(row) & 16383 for _, row in states]
    assert first_exit(actual) == first_exit(independent(CORE, capture))
    assert next(k for k, (_, row) in enumerate(actual) if row & 16383 in cap_states()) == capture
    report = {"substance": "certified finite checks; all-r and finite-exterior implications proved in RESULTS.md170",
              "family": case, "core_guard": guard,
              "concrete_extension": str(extended), "extension_first_game_exit": first_exit(actual),
              "extension_states": [[debt, str(row)] for debt, row in actual]}
    (HERE / "late-pair-relay-family-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    result = audit()
    print(json.dumps({"capture": result["family"]["capture"], "core_guard": result["core_guard"],
                      "unit_sources": result["family"]["unit_sources"],
                      "unit_source_heights": result["family"]["unit_source_heights"],
                      "certified_all_relays": result["family"]["certified_all_relays"],
                      "proper_witnesses": [(p["sources"], p["proper_survivor"], p["proper_sigma"])
                                           for p in result["family"]["pairs"]]}), flush=True)
