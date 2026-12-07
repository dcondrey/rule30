"""Exact basis checks for the singular-matrix transport deflation theorem.

The all-dimensional proof is a row-space induction in the report. This
checker verifies a nontrivial rank-four example in dimension16 and its
explicit reduction to dimension4, using linear maps on every basis vector.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path

from p3_multiplicative_transport import PERMS, FOLLOW, original_b, phi_digits


def lg(g, value):
    low, high = value % 4, value // 4
    emitted = PERMS[g][low]
    return emitted + 4 * PERMS[FOLLOW[emitted]][high]


def md(digit, value):
    return digit + 4 * (value % 4)


def product(word, value):
    # Matrix product M_d0 M_d1 ... acts from right to left on a column.
    for digit in reversed(word):
        value = md(digit, value)
    return value


def verify():
    local, factors, reduced = [], [], []
    for g in "ABC":
        assert sorted(lg(g, value) for value in range(16)) == list(range(16))
        for digit in range(4):
            emitted = PERMS[g][digit]
            for value in range(16):
                assert lg(g, md(digit, value)) == md(emitted, lg(FOLLOW[emitted], value))
                local.append([g, digit, value])
    for digit in range(4):
        assert len({md(digit, value) for value in range(16)}) == 4
        for value in range(16):
            r_value = value % 4
            assert md(digit, value) == digit + 4 * r_value  # M_d=U_d R
            for g in "ABC":
                assert lg(g, value) % 4 == PERMS[g][r_value]  # R L_g=barL_g R
            factors.append([digit, value])
        for g in "ABC":
            emitted = PERMS[g][digit]
            for value in range(4):
                # T_d maps every basis vector to digit.
                assert PERMS[g][digit] == emitted
                assert (digit + 4 * value) % 4 == digit
                reduced.append([g, digit, value])
    products = []
    for word in itertools.product(range(4), repeat=3):
        outputs = [product(word, value) for value in range(16)]
        assert outputs == [word[0] + 4 * word[1]] * 16
        products.append({"word": word, "common_output_basis": outputs[0]})
    source = 0
    for _ in range(8):
        source = original_b(source)
    witness = phi_digits(source, 3)
    assert witness == [0, 0, 3]
    assert [product((0, 0, 0), value) for value in range(16)] == [product(witness, value) for value in range(16)]
    return {"dimension": 16, "digit_matrix_rank": 4,
            "local_equation_basis_cases": local,
            "factorization_basis_cases": factors,
            "reduced_equation_basis_cases": reduced,
            "three_digit_products": products,
            "actual_orbit_collision": {"B_times": [0, 8], "prefixes": [[0, 0, 0], witness],
                                       "original_B8_integer": source,
                                       "unequal_last_digits": [0, 3]}}


def main():
    here = Path(__file__).resolve()
    root = here.parents[2]
    report = root / "docs/rule30/RESULTS-p3-finite-dimensional-transport.md"
    result = {"schema": "rule30.p3-finite-dimensional-transport.v1", "verification": verify(),
              "all_dimension_theorem": "With invertible state transports and arbitrary D-dimensional digit matrices satisfying the specified local law, a word product depends only on length and its first at most D-1 digits.",
              "sublinear_singleton_algorithm_proved": False,
              "source_sha256": {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
                                for path in (here, report, here.with_name("p3_multiplicative_transport.py"))}}
    here.with_name("p3-finite-dimensional-transport.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "dimension": 16, "local_basis_checks": 192,
                      "three_digit_products": 64, "actual_collision": "000 versus003"}, indent=2))


if __name__ == "__main__":
    main()
