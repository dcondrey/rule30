"""Exact Newton update of a genuine singleton spacetime truncation.

The all-length proof is in RESULTS-p3-prefix-newton-tail.md.  These controls
compare its additive-tail formula with an independent physical-coordinate
Rule 30 lookup and a Newton solve formed from truth-table differences.
They do not rerun the older Newton schedule experiment or infer a rate for
center-only queries.

Run: uv run --offline --no-project python experiments/rule30/p3_prefix_newton_tail.py
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


def rule30_table(left: int, center: int, right: int) -> int:
    return (30 >> (4 * left + 2 * center + right)) & 1


def truth_rows(horizon: int) -> list[list[int]]:
    """Fixed physical coordinates, with a two-cell margin beyond the cone."""
    width = 2 * horizon + 5
    origin = horizon + 2
    rows = [[int(i == origin) for i in range(width)]]
    for _ in range(horizon):
        row = rows[-1]
        rows.append([
            rule30_table(row[i - 1] if i else 0, row[i],
                         row[i + 1] if i + 1 < width else 0)
            for i in range(width)
        ])
    return rows


def truth_newton(reference: list[list[int]]) -> list[list[int]]:
    """Boolean derivatives obtained by flipping each truth-table input.

    No generating-series, packed Newton formula, or additive-tail identity
    is used here.  The triangular solve retains the supplied initial row.
    """
    width = len(reference[0])
    updated = [reference[0][:]]
    for a in reference[:-1]:
        v = updated[-1]
        row = []
        for i in range(width):
            aa = [a[i - 1] if i else 0, a[i],
                  a[i + 1] if i + 1 < width else 0]
            vv = [v[i - 1] if i else 0, v[i],
                  v[i + 1] if i + 1 < width else 0]
            value = rule30_table(*aa)
            out = value
            for k in range(3):
                changed = aa[:]
                changed[k] ^= 1
                out ^= (value ^ rule30_table(*changed)) & (vv[k] ^ aa[k])
            row.append(out)
        updated.append(row)
    return updated


def moving_rows(physical: list[list[int]]) -> list[int]:
    """r(t,j)=u(t,t-j); j=t is the physical center."""
    origin = len(physical[0]) // 2
    packed = []
    for t, row in enumerate(physical):
        assert all(bit == 0 for i, bit in enumerate(row)
                   if abs(i - origin) > t)
        packed.append(sum(row[origin + t - j] << j for j in range(2 * t + 1)))
    return packed


def g(row: int) -> int:
    return row ^ ((row << 1) | (row << 2))


def additive(row: int) -> int:
    """Multiplication by 1+X+X^2 in F_2[X]."""
    return row ^ (row << 1) ^ (row << 2)


def nonlinear(row: int) -> int:
    """X*(row Hadamard (X*row)), using polynomial coefficientwise product."""
    return (row & (row << 1)) << 1


def claimed_newton(rows: list[int], m: int) -> list[int]:
    assert 1 <= m < len(rows)
    answer = rows[:m] + [rows[m]]
    while len(answer) < len(rows):
        answer.append(additive(answer[-1]))
    return answer


def verify() -> dict:
    horizon = 13
    cuts = (1, 2, 3, 6, 9)
    physical = truth_rows(horizon)
    rows = moving_rows(physical)
    packed = [1]
    for _ in range(horizon):
        packed.append(g(packed[-1]))
    assert rows == packed
    assert rows[:3] == [1, 7, 25]

    local_checks = 0
    for row in (0, 1, 2, 3, 7, 25, 85, 170, 255):
        assert g(row) == additive(row) ^ nonlinear(row)
        local_checks += 1

    for t in range(1, horizon + 1):
        assert rows[t].bit_length() == 2 * t + 1
        assert rows[t] >> (2 * t - 1) == 3

    records = []
    for m in cuts:
        reference = physical[:m] + [[0] * len(physical[0])
                                    for _ in range(horizon + 1 - m)]
        actual_newton = moving_rows(truth_newton(reference))
        formula = claimed_newton(rows, m)
        assert actual_newton == formula
        first = next(t for t in range(horizon + 1)
                     if formula[t] != rows[t])
        assert first == m + 1
        difference = formula[m + 1] ^ rows[m + 1]
        assert difference == nonlinear(rows[m])
        assert (difference >> (2 * m + 1)) & 1

        # Directly check the finite restriction of the series proof.  P has
        # temporal support <m and the correction H has support >=m, so both
        # linearized Hadamard cross terms vanish at every time.
        prefix = rows[:m] + [0] * (horizon + 1 - m)
        correction = [x ^ p for x, p in zip(formula, prefix)]
        for t in range(horizon + 1):
            p, h = prefix[t], correction[t]
            assert (p & (h << 1)) == 0
            assert (h & (p << 1)) == 0
            derivative_row = h
            if t:
                derivative_row ^= additive(correction[t - 1])
            assert derivative_row == (rows[m] if t == m else 0)
        records.append({
            "retained_row_count": m,
            "newton_rows_checked": horizon + 1,
            "first_wrong_row": first,
            "first_wrong_row_difference": difference,
            "certified_nonzero_moving_index": 2 * m + 1,
            "certified_nonzero_physical_position": -m,
        })

    root = Path(__file__).resolve().parents[2]
    dependencies = [
        Path(__file__).resolve(),
        root / "docs/rule30/RESULTS-p3-prefix-newton-tail.md",
        root / "experiments/rule30/p3_global_newton.py",
        root / "docs/rule30/RESULTS-p3-global-newton.md",
        root / "docs/rule30/RESULTS-p3-dyadic-sections.md",
    ]
    return {
        "schema": "rule30.p3-prefix-newton-tail.v1",
        "status": "all-length additive-tail identity with bounded independent controls",
        "scope": {
            "actual_singleton_truncations": True,
            "whole_row_precision_gain_exactly_one": "every m>=1",
            "center_only_convergence_bound_proved": False,
            "special_old_newton_iterate_rate_proved": False,
            "sublinear_query_algorithm_proved": False,
        },
        "bounded_contract": {"horizon": horizon, "cuts": list(cuts)},
        "independent_actual_rows": horizon + 1,
        "local_polynomial_identity_controls": local_checks,
        "prefix_newton_controls": records,
        "sources": {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
                    for path in dependencies},
        "cost_scope": "All prefix construction, supplied coefficients, and wide arithmetic are charged. These controls are not a complexity estimate.",
    }


if __name__ == "__main__":
    result = verify()
    target = Path(__file__).with_name("p3-prefix-newton-tail.json")
    target.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"],
                      "independent_actual_rows": result["independent_actual_rows"],
                      "newton_truncations_checked": len(result["prefix_newton_controls"]),
                      "output": str(target)}, indent=2))
