"""Certify post-extinction height descent for every buffer of fixed cores."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from post_exit_unit_heights import violation
from unit_deletion_signature import independent
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent
CORES = (1, 9, 4386, 4454, 33674, 3814)
HORIZON = 100


def lift(row: int, relays: int) -> int:
    sigma, core = normalize(row)
    result = assemble(relays + sigma, core)
    expected = (row << (7 * relays)) | sum(2 << (7 * j) for j in range(relays))
    assert result == expected
    return result


def core_certificate(core: int) -> dict:
    assert normalize(core) == (0, core)
    states = independent(core, HORIZON)
    caps = cap_states()
    capture = next((k for k, (_, row) in enumerate(states) if row & 16383 in caps), None)
    if capture is None:
        return {"core": core, "certified": False, "capture": None,
                "unpaid": "no X observed at the registered horizon100"}
    states = states[:capture + 1]
    units = [k for k in range(max(0, capture - 1)) if states[k + 1][0] - states[k][0] == 1]
    proper = []
    submask = (core - 1) & core
    while True:
        proper.append(submask)
        if submask == 0:
            break
        submask = (submask - 1) & core
    proper.sort()
    cuts = []
    for cut in range(capture):
        case = {"debt_at_extinction": states[cut][0],
                "post_extinction_units": [k for k in units if k >= cut],
                "original_states": states}
        failed = violation(case)
        if failed is None:
            continue
        endpoint = failed["endpoint"]
        buffer = max(0, -min(debt for debt, _ in states[:endpoint + 1]))
        witness = None
        for control in proper:
            actual = independent(control, cut)
            if any(row & 16383 in caps for _, row in actual):
                continue
            minimum = min(debt for debt, _ in actual)
            if minimum + buffer >= 0:
                witness = {"row": control, "initial_sigma": normalize(control)[0],
                           "minimum_actual_debt": minimum,
                           "buffered_minimum": buffer + minimum,
                           "states_through_cut": [[debt, str(row)] for debt, row in actual]}
                break
        record = {"cut": cut, "first_height_violation": failed,
                  "minimum_original_buffer": buffer, "proper_body_witness": witness}
        if witness is None:
            candidate = lift(core, buffer)
            record["minimum_buffer_row"] = str(candidate)
            record["minimum_buffer_states_through_violation"] = [
                [debt, str(row)] for debt, row in independent(candidate, endpoint)]
        else:
            original = lift(core, buffer)
            control = lift(witness["row"], buffer)
            assert control != original and control & original == control
            lifted = independent(control, cut)
            expected = tuple((buffer + debt, row)
                             for debt, row in independent(witness["row"], cut))
            assert lifted == expected
            assert all(debt >= 0 and row & 16383 not in caps for debt, row in lifted)
        cuts.append(record)
    uncovered = [record["cut"] for record in cuts if record["proper_body_witness"] is None]
    return {"core": core, "capture": capture, "certified": not uncovered,
            "valid_initial_relay_minimum": int(core & 3 != 2),
            "states_through_capture": [[debt, str(row)] for debt, row in states],
            "unit_sources": units, "unit_start_heights": [states[k][0] for k in units],
            "bad_cuts": cuts, "uncovered_cuts": uncovered}


def audit() -> dict:
    families = [core_certificate(core) for core in CORES]
    report = {"substance": "certified finite cut witnesses; all-buffer implication proved in RESULTS.md157",
              "horizon": HORIZON, "families": families,
              "certified_cores": [case["core"] for case in families if case["certified"]],
              "unpaid_cores": [case["core"] for case in families if not case["certified"]]}
    (HERE / "relay-height-witnesses-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    result = audit()
    print(json.dumps({"certified_cores": result["certified_cores"], "unpaid_cores": result["unpaid_cores"],
                      "families": [{"core": case["core"], "capture": case["capture"],
                                    "bad_cuts": len(case.get("bad_cuts", [])),
                                    "uncovered_cuts": case.get("uncovered_cuts", [])}
                                   for case in result["families"]]}), flush=True)
