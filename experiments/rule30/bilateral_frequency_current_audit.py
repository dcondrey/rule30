#!/usr/bin/env python3
"""Exact finite controls and labelled numerical calibration for bilateral currents."""
from __future__ import annotations

import argparse
import cmath
import hashlib
import json
import math
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

ZERO = (Q(0), Q(0))
ONE = (Q(1), Q(0))


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def neg(a):
    return (-a[0], -a[1])


def sub(a, b):
    return add(a, neg(b))


def mul(a, b):
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def scale(a, value):
    return (a[0] * value, a[1] * value)


def inv(a):
    norm2 = a[0] ** 2 + a[1] ** 2
    return (a[0] / norm2, -a[1] / norm2)


def power(a, exponent):
    if exponent < 0:
        return power(inv(a), -exponent)
    out = ONE
    for _ in range(exponent):
        out = mul(out, a)
    return out


def total(values):
    result = ZERO
    for value in values:
        result = add(result, value)
    return result


def encoded(a):
    return [str(a[0]), str(a[1])]


def scalar_step(cells):
    if not cells:
        return set()
    return {j for j in range(min(cells) - 1, max(cells) + 2)
            if int(j - 1 in cells) ^ (int(j in cells) | int(j + 1 in cells))}


def defect(cells, j):
    a, b, c = (int(j + d in cells) for d in (-1, 0, 1))
    return b * c + 2 * a * b + 2 * a * (1 - b) * c


def exact_checks():
    for a, b, c in product((0, 1), repeat=3):
        d = b * c + 2 * a * b + 2 * a * (1 - b) * c
        assert 0 <= d <= 3
        assert d == a + b + c - ((30 >> (4 * a + 2 * b + c)) & 1)
        assert d == 2 * a * (b | c) + b * c
    roots = [(Q(1, 2), Q(0)), (Q(-1, 2), Q(0)),
             (Q(0), Q(1, 2)), (Q(0), Q(-1, 2))]
    roots += [(Q(a, 2), Q(b, 2)) for a, b in product((-1, 1), repeat=2)]
    source_checks = row_checks = telescope_checks = 0
    mode_records = []
    for root in roots:
        assert root[0] ** 2 + root[1] ** 2 < 1
        lam = add(ONE, add(root, inv(root)))
        constant = inv(sub(root, inv(root)))
        weights = [mul(constant, power(root, j)) for j in range(40)]
        w = lambda j: weights[abs(j)]
        for j in range(-12, 13):
            lhs = sub(total((w(j - 1), w(j), w(j + 1))), mul(lam, w(j)))
            assert lhs == (ONE if j == 0 else ZERO)
            source_checks += 1

        def potential(cells):
            return total(w(j) for j in cells)

        def current(cells):
            if not cells:
                return ZERO
            return total(scale(w(j), defect(cells, j))
                         for j in range(min(cells) - 1, max(cells) + 2))

        for bits in product((0, 1), repeat=7):
            cells = {j for j, bit in zip(range(-3, 4), bits) if bit}
            lhs = sub(potential(scalar_step(cells)), mul(lam, potential(cells)))
            assert lhs == sub((Q(int(0 in cells)), Q(0)), current(cells))
            row_checks += 1

        for initial in (set(), {0}, {-2, 0, 3}):
            cells = initial.copy()
            p0 = potential(cells)
            lhs = ZERO
            steps = 8
            for t in range(steps):
                term = sub((Q(int(0 in cells)), Q(0)), current(cells))
                lhs = add(lhs, mul(power(lam, -t), term))
                cells = scalar_step(cells)
            rhs = sub(mul(power(lam, 1 - steps), potential(cells)), mul(lam, p0))
            assert lhs == rhs
            telescope_checks += 1
        mode_records.append({"r_real_imag": encoded(root),
                             "lambda_real_imag": encoded(lam),
                             "C_real_imag": encoded(constant),
                             "lambda_unit_modulus_claimed": False})

    def dc_weight(j):
        return Q((0, 1, 0, -1)[abs(j) % 4], 2)

    def minus_one_weight(j):
        return -Q(abs(j), 2) * (-1 if j % 2 else 1)

    endpoint_checks = 0
    for lam, weight in ((1, dc_weight), (-1, minus_one_weight)):
        for j in range(-16, 17):
            assert weight(j - 1) + (1 - lam) * weight(j) + weight(j + 1) == int(j == 0)
            endpoint_checks += 1
    return {"arithmetic": "exact pairs of rational real and imaginary parts",
            "local_defect_assignments": 8, "source_checks": source_checks,
            "seven_bit_row_current_checks": row_checks,
            "eight_step_telescope_checks": telescope_checks,
            "endpoint_source_checks": endpoint_checks,
            "modes": mode_records}


def unit_parameters(alpha):
    lam = cmath.exp(2j * math.pi * alpha)
    a = lam - 1
    root_disc = cmath.sqrt(a * a - 4)
    roots = ((a + root_disc) / 2, (a - root_disc) / 2)
    root = min(roots, key=abs)
    rho = abs(root)
    constant = 1 / (root - 1 / root)
    mass = abs(constant) * (1 + rho) / (1 - rho)
    assert 0 < rho < 1
    assert abs(root + 1 / root - a) < 1e-12
    assert mass <= (2 / abs(lam.imag)) * (1 + 1e-10)
    return rho, abs(constant), mass


def optimal_localization_checks():
    # Pairs now represent a+b*i*sqrt(2), not ordinary complex coordinates.
    def qm(a, b):
        return (a[0] * b[0] - 2 * a[1] * b[1],
                a[0] * b[1] + a[1] * b[0])

    def qi(a):
        norm2 = a[0] ** 2 + 2 * a[1] ** 2
        return (a[0] / norm2, -a[1] / norm2)

    root = (Q(-1, 3), Q(-1, 3))
    lam = (Q(-1, 3), Q(2, 3))
    constant = (Q(1, 6), Q(1, 3))
    assert add(ONE, add(root, qi(root))) == lam
    assert qm(constant, sub(root, qi(root))) == ONE
    assert constant[0] ** 2 + 2 * constant[1] ** 2 == Q(1, 4)
    assert qm(lam, (lam[0], -lam[1])) == ONE
    assert add(lam, qi(lam)) == (Q(-2, 3), Q(0))
    norm2 = root[0] ** 2 + 2 * root[1] ** 2
    assert norm2 == Q(1, 3)
    assert 4 * root[0] ** 2 + 2 * (norm2 + 1) * root[0] + (norm2 - 1) ** 2 == 0
    assert -3 * norm2 ** 2 + 10 * norm2 - 3 == 0
    return {"arithmetic": "exact Q(i*sqrt(2))",
            "r": "(-1-i*sqrt(2))/3", "lambda": "(-1+2i*sqrt(2))/3",
            "C": "(1+2i*sqrt(2))/6", "rho_squared": str(norm2),
            "lambda_plus_inverse": "-2/3",
            "claim": "Minimum kernel decay modulus; no centre tone claimed."}


def numerical_calibration():
    zero_limit = []
    for exponent in (3, 5, 8, 12, 16):
        alpha = 2 ** (-exponent)
        rho, constant, mass = unit_parameters(alpha)
        negative = unit_parameters(-alpha)
        assert max(abs(a - b) for a, b in zip((rho, constant, mass), negative)) < 1e-10
        zero_limit.append({"alpha": alpha, "rho": rho, "abs_C": constant,
                           "pi_alpha_W": math.pi * alpha * mass,
                           "one_minus_rho_over_pi_alpha": (1 - rho) / (math.pi * alpha)})
    rho, constant, mass = unit_parameters(1 / 3)
    kappa = -math.log(rho)
    tail30 = 12 * constant * rho ** 31 / (1 - rho)
    assert tail30 < 1e-6
    return {"evidence": "floating calibration only; not a proof of asymptotics",
            "zero_frequency_limit": zero_limit,
            "optimal_frequency_alpha": math.acos(-1 / 3) / (2 * math.pi),
            "one_third": {"rho": rho, "abs_C": constant, "W": mass,
                          "signed_current_tail_at_R30": tail30,
                          "logarithmic_radius_coefficient_for_N4k_scale3k":
                              math.log(4 / 3) / kappa}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).with_name("bilateral-frequency-current-audit.json"))
    args = parser.parse_args()
    result = {"status": "PASS", "exact_checks": exact_checks(),
              "optimal_localization_exact_checks": optimal_localization_checks(),
              "numerical_calibration": numerical_calibration(),
              "scope": "Exact current reformulation; no independence or spectral cancellation theorem.",
              "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"],
                      "exact_counts": {k: v for k, v in result["exact_checks"].items()
                                       if k != "modes"},
                      "one_third": result["numerical_calibration"]["one_third"]}))


if __name__ == "__main__":
    main()
