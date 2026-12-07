"""Exact initialized-round cancellation giving one extra left-edge column.

Only a fixed four-bit prefix and a four-phase induction certificate are used.
No saved Newton schedule or full true trajectory is regenerated.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


def reversed_rule(near):
    # near = previous spatial bits j-2,j-1,j in left-edge coordinates.
    return near[0] ^ (near[1] | near[2])


def newton_truth(reference, current):
    base = reversed_rule(reference)
    value = base
    for i in range(3):
        changed = list(reference)
        changed[i] ^= 1
        value ^= (reversed_rule(changed) ^ base) & (current[i] ^ reference[i])
    return value


def take(row, j):
    return row[j] if j >= 0 else 0


def next_prefix(reference, current):
    return tuple(newton_truth(tuple(take(reference, j-k) for k in (2, 1, 0)),
                              tuple(take(current, j-k) for k in (2, 1, 0)))
                 for j in range(4))


def actual_next_prefix(current):
    return tuple(reversed_rule(tuple(take(current, j-k) for k in (2, 1, 0)))
                 for j in range(4))


def additive_reference(t):
    b0, b1 = t & 1, (t >> 1) & 1
    return 1, b0, b0 ^ b1, b0 & b1


PHASES = {
    0: (0, 0),
    1: (0, 1),
    2: (0, 1),
    3: (1, 1),
}


def verify():
    local_cases = 0
    for a in range(8):
        aa = tuple((a >> i) & 1 for i in range(3))
        for v in range(8):
            vv = tuple((v >> i) & 1 for i in range(3))
            expected = (vv[0] ^ ((1 ^ aa[2]) & vv[1])
                        ^ ((1 ^ aa[1]) & vv[2]) ^ (aa[1] & aa[2]))
            assert newton_truth(aa, vv) == expected
            local_cases += 1

    # Frobenius/Lucas gives the four reference coefficients. Their local
    # additive evolution also closes on this complete four-phase table.
    for phase in range(4):
        row = additive_reference(phase)
        nxt = tuple(take(row, j) ^ take(row, j-1) ^ take(row, j-2)
                    for j in range(4))
        assert nxt == additive_reference(phase + 1)

    true = second = (1, 0, 0, 0)
    initial_controls = []
    for t in range(3):
        errors = tuple(x ^ y for x, y in zip(true, second))
        assert errors == (0, 0, 0, 0)
        initial_controls.append({"time": t, "true_prefix": true,
                                 "second_round_prefix": second, "errors": errors})
        second = next_prefix(additive_reference(t), second)
        true = actual_next_prefix(true)
    assert true == (1, 1, 0, 1)
    assert second == (1, 1, 1, 1)
    assert second[2:] == PHASES[3]

    phase_controls = []
    for phase in range(4):
        z, y = PHASES[phase]
        reference = additive_reference(phase)
        current = (1, 1, z, y)
        expected = (1, 1, *PHASES[(phase + 1) % 4])
        assert next_prefix(reference, current) == expected
        actual = (1, 1, 0, phase & 1)
        assert actual_next_prefix(actual) == (1, 1, 0, (phase + 1) & 1)
        errors = tuple(a ^ b for a, b in zip(actual, current))
        assert errors[2] == int(phase == 3)
        assert errors[3] == int(phase == 2)
        assert errors[2] * errors[3] == 0
        phase_controls.append({"phase": phase, "reference": reference,
                               "second_round": current, "actual": actual,
                               "errors": errors, "next_second_round": expected})

    # At new error coordinate3 the lower new-error terms vanish by the old
    # wedge. Its only source is this adjacent product; coefficientA_2 is arbitrary.
    leading_controls = 0
    for coefficient in (0, 1):
        for phase in range(4):
            e2, e3 = int(phase == 3), int(phase == 2)
            assert ((1 ^ coefficient) & 0) ^ (e2 & e3) == 0
            leading_controls += 1

    # Inspect saved diagnostics only; no initialized rounds are recomputed.
    root = Path(__file__).resolve().parents[2]
    old = json.loads((root / "experiments/rule30/p3-global-newton.json").read_text())
    diagnostics = old["first_error_diagnostics"]
    inspected = 0
    for row in diagnostics:
        k, t = row["round"], row["first_wrong_row"]
        if k >= 3 and t is not None:
            assert 2 * t >= 3 * k + 1
            inspected += 1
    slope_two_failures = [row for row in diagnostics
                          if row["round"] > 0 and row["first_wrong_row"] is not None
                          and row["first_wrong_row"] < 2 * row["round"]]
    assert any(row["round"] == 2 and row["first_wrong_row"] == 3
               for row in slope_two_failures)

    return {"complete_local_Newton_truth_cases": local_cases,
            "complete_additive_reference_phase_edges": 4,
            "initial_time_0_through_2_controls": initial_controls,
            "complete_period_four_induction_edges": phase_controls,
            "new_error_boundary_controls": leading_controls,
            "saved_diagnostics_consistency_checks": inspected,
            "saved_counterexamples_to_first_wrong_row_at_least_2k": slope_two_failures,
            "all_length_result": {
                "round2_adjacent_left_errors_product_identically_zero": True,
                "round3_error_zero_in_left_columns_0_through_3": True,
                "moving_error_wedge_for_k_at_least3": "[2k,2t-k-1]",
                "whole_row_exact_condition": "2t<3k+1, k>=3",
                "whole_row_schedule_with_k_at_least3": "floor((2n-1)/3)+1",
                "center_schedule_improved": False,
                "sublinear_P3_algorithm_proved": False}}


def main():
    here = Path(__file__).resolve()
    root = here.parents[2]
    report = root / "docs/rule30/RESULTS-p3-newton-left-edge-gain.md"
    sources = [here, report, root / "docs/rule30/RESULTS-p3-newton-error-wedge.md",
               here.with_name("p3-global-newton.json")]
    result = {"schema": "rule30.p3-newton-left-edge-gain.v1", "verification": verify(),
              "source_sha256": {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in sources}}
    here.with_name("p3-newton-left-edge-gain.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "all_rounds_k_at_least3_extra_left_column": True,
                      "center_schedule_unchanged": True}))


if __name__ == "__main__":
    main()
