"""Decide the bounded monomial core shapes and their complete relay families."""

from __future__ import annotations

import json
from pathlib import Path

from relay_pair_family import HORIZON, family
from unit_deletion_signature import independent
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent


def audit() -> dict:
    empty = independent(0, HORIZON)
    capture = next((k for k, (_, core) in enumerate(empty) if core & 16383 in cap_states()), None)
    assert capture is not None
    guard = max(7, *[14 + 7 * debt + 4 * k for k, (debt, _) in enumerate(empty[:capture + 1])],
                *[18 + 7 * debt + 4 * k for k, (debt, _) in enumerate(empty[:capture])])
    cases = [family(1 << j) for j in range(guard) if j != 1]
    counters = [case["counter"] for case in cases if "counter" in case]
    selected = min(counters, key=lambda case: (int(case["critical_raw_row"]), case["endpoint"])) if counters else None
    guards = {str(case["core"].bit_length() - 1):
              max(7, max(14 + 7 * debt + 4 * k
                         for k, (debt, _) in enumerate(case["states"][:case["capture"] + 1])),
                  max(18 + 7 * debt + 4 * k
                      for k, (debt, _) in enumerate(case["states"][:case["capture"]])))
              for case in cases if case["capture"] is not None}
    result = {"substance": "registered finite shape decision; all-index coverage in RESULTS.md167",
              "empty_core_capture": capture, "core_guard": guard,
              "empty_core_states": [[debt, str(core)] for debt, core in empty[:capture + 1]],
              "families": cases, "core_guards": guards, "least_counter": selected,
              "certified_all_monomials": all(case["certified_all_relays"] for case in cases),
              "unpaid_cores": [case["core"] for case in cases
                               if not case["certified_all_relays"] and "counter" not in case]}
    (HERE / "monomial-relay-families-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


if __name__ == "__main__":
    result = audit()
    print(json.dumps({"empty_core_capture": result["empty_core_capture"],
                      "core_guard": result["core_guard"],
                      "core_guards": result["core_guards"],
                      "certified_all_monomials": result["certified_all_monomials"],
                      "families": [{key: case[key] for key in
                                    ("core", "capture", "unit_sources", "unit_source_heights", "certified_all_relays")}
                                   for case in result["families"]],
                      "least_counter": result["least_counter"],
                      "unpaid_cores": result["unpaid_cores"]}), flush=True)
