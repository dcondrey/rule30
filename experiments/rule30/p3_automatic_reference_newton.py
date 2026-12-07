"""Finite-cone automatic reference with a provably nonautomatic Newton solve.

The all-length argument is in the linked report. Controls generate only a tiny
new linear-reference diagram, never an additional actual Rule30 center census.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

L = 0b111


def rule(bits):
    return bits[0] ^ (bits[1] | bits[2])


def newton_truth(reference, current):
    value = rule(reference)
    for k in range(3):
        changed = list(reference)
        changed[k] ^= 1
        value ^= (rule(changed) ^ rule(reference)) & (current[k] ^ reference[k])
    return value


def bit(row, j):
    return (row >> j) & 1 if j >= 0 else 0


def positive_power_of_two(t):
    return t > 0 and t & (t - 1) == 0


def reference_row(t, width):
    """Exact low-width prefix; high cells cannot feed left into this recurrence."""
    if positive_power_of_two(t):
        return 0
    return (1 << min(2 * t + 1, width)) - 1


def truth_newton_row(reference, current, width):
    result = 0
    for j in range(width):
        aa = [bit(reference, j - k) for k in range(3)]
        vv = [bit(current, j - k) for k in range(3)]
        result |= newton_truth(aa, vv) << j
    return result


def times_L(value):
    return value ^ (value << 1) ^ (value << 2)


def power_L(n):
    value = 1
    for _ in range(n):
        value = times_L(value)
    return value


def predicted_step(t, current):
    if positive_power_of_two(t):
        return times_L(current)
    return current ^ ((1 << (2 * t + 3)) - 2)


def dyadic_error(m):
    """E_m = L(1+X) sum_{tau=2^m+1}^{2^(m+1)-1} X^(2tau+3)."""
    value = 0
    for tau in range((1 << m) + 1, (1 << (m + 1))):
        value ^= 1 << (2 * tau + 3)
    return times_L(value ^ (value << 1))


def valuation(value):
    if value == 0:
        raise ValueError("The zero polynomial has no finite valuation")
    return (value & -value).bit_length() - 1


def verify():
    local_cases = 0
    for a in range(8):
        aa = [bit(a, k) for k in range(3)]
        for v in range(8):
            vv = [bit(v, k) for k in range(3)]
            expected = (vv[0] ^ ((1 ^ aa[2]) & vv[1])
                        ^ ((1 ^ aa[1]) & vv[2]) ^ (aa[1] & aa[2]))
            assert newton_truth(aa, vv) == expected
            local_cases += 1

    # Small complete row-kernel controls, not an orbit census. Both extreme
    # coefficients are constrained to1, precisely as in the induction theorem.
    row_cases = 0
    for t in range(4):
        possible = [1] if t == 0 else [1 | (middle << 1) | (1 << (2 * t))
                                      for middle in range(1 << (2 * t - 1))]
        for current in possible:
            full_reference = (1 << (2 * t + 1)) - 1
            expected = current ^ ((1 << (2 * t + 3)) - 2)
            assert truth_newton_row(full_reference, current, 2 * t + 3) == expected
            assert truth_newton_row(0, current, 2 * t + 3) == times_L(current)
            row_cases += 1

    # Full exact rows only through17 for this artificial linear reference.
    # This is enough to check F_1 throughF_4 and three exact error polynomials.
    horizon, width = 17, 37
    rows = [1]
    for t in range(horizon):
        new = truth_newton_row(reference_row(t, width), rows[-1], width)
        assert new == predicted_step(t, rows[-1])
        assert new.bit_length() - 1 == 2 * (t + 1)
        assert new & 1
        rows.append(new)
    f = {}
    for m in range(1, 5):
        w = rows[(1 << m) + 1]
        f[m] = w ^ (w << 2) ^ L
        assert valuation(f[m]) == 6
    assert f[1] == power_L(1) << 6
    block_controls = []
    for m in range(1, 4):
        error = dyadic_error(m)
        assert f[m + 1] == times_L(f[m]) ^ error
        assert valuation(error) == (1 << (m + 1)) + 5
        block_controls.append({"m": m, "F_m": str(f[m]),
                               "F_next": str(f[m + 1]), "error": str(error),
                               "error_valuation": valuation(error)})

    order_controls = []
    for period in (1, 2, 3, 4, 6, 8, 12, 16):
        expected = 1 << valuation(period)
        actual = valuation(power_L(period) ^ 1)
        assert actual == expected
        order_controls.append({"period": period, "valuation_L_to_P_plus1": actual})

    return {"complete_local_Newton_truth_cases": local_cases,
            "finite_cone_row_kernel_controls": row_cases,
            "linear_reference_horizon": horizon, "linear_reference_width": width,
            "linear_reference_scalar_Newton_cells": horizon * width,
            "initial_reference_and_solution": 1,
            "reference_zero_for_negative_indices": True,
            "reference_and_solution_supported_in_0_through_2t": True,
            "dyadic_F_controls": [{"m": m, "time": (1 << m) + 1,
                                   "F": str(f[m]), "valuation": valuation(f[m])}
                                  for m in range(1, 5)],
            "exact_dyadic_error_controls": block_controls,
            "characteristic_two_valuation_controls": order_controls,
            "all_length_theorem": {
                "reference_jointly_two_automatic": True,
                "Newton_solution_jointly_two_automatic": False,
                "reference_is_actual_first_Newton_iterate_L_to_t": False,
                "implies_query_complexity_lower_bound": False},
            "automaticity_contradiction_contract": {
                "common_eventual_period_P": "period of the fixed DFA transition on(0,0)",
                "threshold_m_may_depend_on_spatial_cutoff_K": True,
                "valuation_F_m": 6,
                "valuation_L_to_P_plus1": "2^v2(P)",
                "choose_K": "7+2^v2(P)",
                "large_m_contradiction": "F_(m+P)=F_m=L^P F_m moduloX^K"}}


def main():
    here = Path(__file__).resolve()
    root = here.parents[2]
    report = root / "docs/rule30/RESULTS-p3-automatic-reference-newton.md"
    sources = [here, report]
    result = {"schema": "rule30.p3-automatic-reference-newton.v1", "verification": verify(),
              "source_sha256": {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in sources}}
    here.with_name("p3-automatic-reference-newton.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "finite_cone_automatic_reference_counterexample": True,
                      "actual_first_Newton_reference_settled": False}))


if __name__ == "__main__":
    main()
