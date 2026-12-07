#!/usr/bin/env python3
"""Exact rational checks for pole transfer; no Rule 30 evolution is run."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from verify_directed_response import (
    add, compose, denominator_factors, mul, pdivmod, pmul, power, rat, series,
)


def multiplicity(poly: int, factor: int) -> int:
    assert poly
    result = 0
    while True:
        quotient, remainder = pdivmod(poly, factor)
        if remainder:
            return result
        result += 1
        poly = quotient


def gf4mul(a: int, b: int) -> int:
    return pdivmod(pmul(a, b), 7)[1]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    t, inv_t = rat(2), rat(1, 2)
    iota, q, r = rat(2, 3), rat(4, 3), rat(3, 2)
    assert compose(iota, iota) == t
    assert compose(q, iota) == q
    assert compose(inv_t, iota) == add(rat(1), inv_t)
    assert compose(r, iota) == inv_t
    assert add(rat(1), q) == rat(7, 3)

    # Coefficients of A^2, AB, B^2 in the norm, valid for formal A,B.
    z, z_conjugate = inv_t, compose(inv_t, iota)
    norm_coefficients = [rat(1), add(z, z_conjugate), mul(z, z_conjugate)]
    assert norm_coefficients == [rat(1), rat(1), rat(q[1], q[0])]
    assert mul(r, compose(r, iota)) == rat(q[1], q[0])

    zeta, inv_zeta = 2, 3
    assert gf4mul(zeta, inv_zeta) == 1
    leading = []
    for a, b in ((1, 0), (0, 1), (1, 1)):
        coefficient = a ^ gf4mul(b, inv_zeta)
        norm = a ^ (a & b) ^ b  # a^2+ab+b^2 over F_2
        assert coefficient != 0 and norm == 1
        leading.append({'a': a, 'b': b, 'coefficient_in_GF4': coefficient, 'norm': norm})

    # Synthetic rational histories test unequal and equal leading poles,
    # and polynomial transients. Their initial zeros ensure H is a series.
    parameters = [(0, 1, 1), (1, 2, 1), (2, 1, 3), (3, 7, 7),
                  (4, 0, 4), (5, 5, 0), (6, 9, 8), (7, 2, 6)]
    cases = []
    for depth, ea, eb in parameters:
        def history(e: int, shift: int):
            tail = power(rat(1, 3), e) if e else rat(0)
            transient = rat((1 << (depth + 4)) ^ (1 << (depth + 1)))
            return mul(rat(1 << shift), add(tail, transient))

        va = history(ea, (depth + 1) // 2)
        vb = history(eb, (depth + 2) // 2)
        assert multiplicity(va[1], 3) == ea
        assert multiplicity(vb[1], 3) == eb
        h = mul(power(r, depth), add(compose(va, q), mul(inv_t, compose(vb, q))))
        assert h[1] & 1
        at_one, at_q, remainder = denominator_factors(h[1])
        assert remainder == 1 and at_q == max(ea, eb)

        period_power = 1
        while period_power < max(at_one, at_q):
            period_power <<= 1
        period = 3 * period_power
        assert pdivmod(1 | (1 << period), h[1])[1] == 0
        assert pdivmod(1 | (1 << (period // 3)), h[1])[1] != 0
        if period_power > 1:
            assert pdivmod(1 | (1 << (period // 2)), h[1])[1] != 0
        cases.append({'depth': depth, 'input_poles': [ea, eb],
                      'output_poles_at_one_and_Q': [at_one, at_q],
                      'least_eventual_period': period})

    equal = compose(power(rat(1, 3), 3), q)
    altered = add(equal, equal)
    correct = add(equal, mul(inv_t, equal))
    assert altered == rat(0)
    assert multiplicity(correct[1], 7) == 3

    # Only the rational expression after the proved diagonal-periodicity
    # reduction is checked here. No right or left diagonal is simulated.
    congruences = []
    for k in range(1, 11):
        half = 1 << (k - 1)
        reduced_h = mul(power(rat(3), half - 1), rat(3, 7))
        assert series(reduced_h, k) == series(rat(1, 7), k)
        congruences.append({'k': k, 'modulus_power': k, 'checked': True})
    assert series(rat(3, 7), 2) != series(rat(1, 7), 2)

    here = Path(__file__)
    output = {
        'scope': 'Exact involution and norm coefficients, all three nonzero F_2 leading pairs in F_4, synthetic rational pole/period controls, and reduced rational dyadic congruences. General all-width and all-k Rule 30 statements use the written proofs; no Rule 30 trajectories or previous verifiers run.',
        'script_sha256': hashlib.sha256(here.read_bytes()).hexdigest(),
        'rational_arithmetic_dependency_sha256': hashlib.sha256(here.with_name('verify_directed_response.py').read_bytes()).hexdigest(),
        'involution_and_norm_identities': True,
        'leading_coefficients': leading,
        'synthetic_rational_cases': cases,
        'reduced_dyadic_congruences': congruences,
        'negative_controls_rejected': ['coefficient_one_replaces_inverse_T', 'missing_dyadic_prefactor'],
        'passed': True,
    }
    args.output.write_text(json.dumps(output, indent=2) + '\n')
    print(json.dumps({'passed': True, 'leading_pairs': len(leading),
                      'synthetic_rational_cases': len(cases),
                      'reduced_dyadic_congruences': len(congruences),
                      'script_sha256': output['script_sha256']}))


if __name__ == '__main__':
    main()
