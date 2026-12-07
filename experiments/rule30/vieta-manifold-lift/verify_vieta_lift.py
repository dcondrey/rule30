#!/usr/bin/env python3
"""Exact checks for the integer Vieta lift and its stated obstructions."""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path

import sympy as sp


def invariant(a, b, c):
    return a * a + b * b + c * c - a * b * c - a - b - c


def lift(a, b, c):
    return 1 + b * c - a


def truth30(a: int, b: int, c: int) -> int:
    return (30 >> (4 * a + 2 * b + c)) & 1


def local_symbolic_checks() -> dict:
    a, b, c = sp.symbols("a b c")
    v = lift(a, b, c)
    assert sp.expand(lift(v, b, c) - a) == 0
    assert sp.expand(invariant(v, b, c) - invariant(a, b, c)) == 0
    determinant = sp.Matrix([v, b, c]).jacobian([a, b, c]).det()
    assert determinant == -1

    # Algebra on unrestricted integer inputs, before any Boolean quotient.
    x, y, z = sp.symbols("x y z")
    complemented = 1 - lift(1 - x, 1 - y, 1 - z)
    rule30_anf = x + y + z + y * z
    parity_difference = sp.Poly(sp.expand(complemented - rule30_anf), x, y, z)
    assert all(int(v) % 2 == 0 for v in parity_difference.coeffs())

    cases = 0
    wrong_parity = []
    for original in itertools.product((0, 1), repeat=3):
        aa, bb, cc = (1 - v for v in original)
        assert (1 - lift(aa, bb, cc)) % 2 == truth30(*original)
        wrong = (1 - (bb * cc - aa)) % 2
        if wrong != truth30(*original):
            wrong_parity.append(list(original))
        cases += 1
    assert len(wrong_parity) == 8

    # The plus-sign lift has the right parity but not this cubic invariant.
    plus_v = 1 + b * c + a
    failed_invariant = sp.factor(invariant(plus_v, b, c) - invariant(a, b, c))
    assert sp.expand(failed_invariant - 2 * a * (b * c + 1)) == 0
    assert failed_invariant != 0
    assert sp.expand(plus_v - v) == 2 * a
    return {
        "involution": "symbolically verified",
        "cubic_invariant": "symbolically verified",
        "jacobian_determinant": int(determinant),
        "unrestricted_parity_difference": str(parity_difference.as_expr()),
        "numeric_rule30_truth_table_cases": cases,
        "incorrect_parity_lift_rejected_cases": len(wrong_parity),
        "same_parity_noninvariant_lift_difference": str(failed_invariant),
    }


def critical_points() -> dict:
    a, b, c, v = sp.symbols("a b c v")
    I = invariant(a, b, c)
    gradient = [sp.diff(I, q) for q in (a, b, c)]
    assert sp.factor(gradient[0] - gradient[1]) == (a - b) * (c + 2)
    assert sp.expand((2 * v - v * v - 1) + (v - 1) ** 2) == 0
    assert sp.expand((v + 2) * (v - sp.Rational(5, 2))) == v * v - v / 2 - 5
    expected = {(sp.Integer(1),) * 3}
    expected.update(itertools.permutations((-2, -2, sp.Rational(5, 2))))
    actual = set(sp.solve_poly_system(gradient, a, b, c))
    assert actual == expected
    records = []
    for point in sorted(actual):
        mapping = dict(zip((a, b, c), point))
        assert all(expr.subs(mapping) == 0 for expr in gradient)
        h = I.subs(mapping)
        assert h == (-1 if point == (1, 1, 1) else sp.Rational(23, 4))
        records.append({"point": [str(v) for v in point], "level": str(h)})
    # The four-coordinate graph is smooth even at these points.
    h = sp.symbols("h")
    assert sp.diff(I - h, h) == -1
    return {"complete_critical_point_list": records, "graph_h_derivative": -1}


def local_assembly_failure() -> dict:
    initial = {0: 0}
    first = {}
    for i in (-1, 0, 1):
        value = lift(initial.get(i - 1, 1), initial.get(i, 1), initial.get(i + 1, 1))
        if value != 1:
            first[i] = value
    assert first == {-1: 0, 0: 0, 1: 2}
    initial_center = invariant(1, 0, 1)
    updated_center = invariant(0, 0, 2)
    gate_updated = invariant(0, 0, 1)
    assert (initial_center, updated_center, gate_updated) == (0, 2, 0)

    def charges(row):
        return [invariant(row.get(i - 1, 1), row.get(i, 1), row.get(i + 1, 1)) + 1
                for i in range(min(row) - 1, max(row) + 2)]

    initial_charges = charges(initial)
    first_charges = charges(first)
    assert initial_charges == [1, 1, 1]
    assert first_charges == [1, 1, 3, 3, 1]
    assert (sum(initial_charges), sum(first_charges)) == (3, 9)
    return {
        "integer_first_row_nonbackground_entries": [[i, first[i]] for i in sorted(first)],
        "center_triple_invariant_before_after": [initial_center, updated_center],
        "single_gate_invariant_before_after": [initial_center, gate_updated],
        "summed_charge_before_after": [sum(initial_charges), sum(first_charges)],
        "first_row_charges": first_charges,
        "local_integer_updates_evaluated": 3,
    }


def cube_obstruction() -> dict:
    x, a, b, c = sp.symbols("x a b c")
    u12, u13, u23 = lift(x, a, b), lift(x, a, c), lift(x, b, c)
    wa, wb, wc = lift(a, u12, u13), lift(b, u12, u23), lift(c, u13, u23)
    target = (a - b) * (c * (a * b + 1 - x) - 1)
    assert sp.expand(wa - wb - target) == 0
    witness = {x: 0, a: 0, b: 1, c: 0}
    lower = [int(value.subs(witness)) for value in (u12, u13, u23)]
    upper = [int(value.subs(witness)) for value in (wa, wb, wc)]
    assert lower == [1, 1, 1]
    assert upper == [2, 1, 2]
    residues = [v % 2 for v in upper]
    assert residues == [0, 1, 0]
    return {
        "difference_factor": str(target),
        "lower_initial_values_x_a_b_c": [0, 0, 1, 0],
        "three_lower_face_values": lower,
        "three_upper_face_values": upper,
        "three_upper_face_parities": residues,
        "cube_consistent": False,
    }


def unbounded_periodic_parity_control() -> dict:
    a, b, c = sp.symbols("a b c")
    assert sp.expand(invariant(b, c, lift(a, b, c)) - invariant(a, b, c)) == 0
    point = (0, 1, 1)
    initial_states = [point]
    for _ in range(3):
        point = (point[1], point[2], lift(*point))
        assert invariant(*point) == 0
        initial_states.append(point)
    assert point == (2, 2, 4)
    # Decompose the increment into terms nonnegative under 2<=a<=b<=c.
    increment = lift(a, b, c) - c
    assert sp.expand(increment - (1 + (b - 2) * c + (c - a))) == 0

    cycle = [(0, 1, 1), (1, 1, 0), (1, 0, 0), (0, 0, 0), (0, 0, 1)]
    for current, expected in zip(cycle, cycle[1:] + cycle[:1]):
        actual = (current[1], current[2], lift(*current) % 2)
        assert actual == expected
    assert len(set(cycle)) == 5
    return {
        "integer_initial_triples": [list(p) for p in initial_states],
        "constant_surface_level": 0,
        "growth_increment": "1 + (b-2)*c + (c-a) >= 1 when 2<=a<=b<=c",
        "closed_parity_cycle": [list(p) for p in cycle],
        "scalar_parity_period": "01100",
        "scalar_parity_density": "2/5",
        "is_rule30_row_update": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = {
        "status": "passed",
        "scope": "Exact local lift and two scoped failed assemblies; no prize solution.",
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "local_lift": local_symbolic_checks(),
        "geometry": critical_points(),
        "parallel_row_assembly": local_assembly_failure(),
        "scalar_cube_extension": cube_obstruction(),
        "unbounded_periodic_parity_control": unbounded_periodic_parity_control(),
        "long_trajectory_or_spectral_scans": 0,
    }
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({
        "status": result["status"],
        "critical_points": len(result["geometry"]["complete_critical_point_list"]),
        "row_invariant_before_after": result["parallel_row_assembly"]["center_triple_invariant_before_after"],
        "cube_upper_parities": result["scalar_cube_extension"]["three_upper_face_parities"],
        "long_scans": 0,
    }))


if __name__ == "__main__":
    main()
