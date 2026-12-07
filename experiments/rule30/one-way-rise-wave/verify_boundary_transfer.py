#!/usr/bin/env python3
"""Exact rational checks for the boundary telescope; no trajectory scan."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from verify_directed_response import add, compose, mul, power, rat


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    q, r, inv_t = rat(4, 3), rat(3, 2), rat(1, 2)
    assert add(r, inv_t) == rat(1)
    assert mul(r, inv_t) == rat(q[1], q[0])

    # All-time functions obtained analytically from the first recurrences:
    # v0=1; v1 is one from time 1; v2 is one only at time 1;
    # v3 alternates from time 2, starting zero; v4 is one from time 2.
    v = [rat(1, 3), rat(2, 3), rat(2), rat(8, 5), rat(4, 3)]
    b = []
    for d in range(4):
        left = v[d - 1] if d else rat(0)
        b.append(add(add(mul(v[d + 1], inv_t), left), v[d]))
    assert b == [rat(0), rat(0), rat(8, 5), rat(4, 5)]

    def h(d: int):
        return mul(power(r, d), add(compose(v[d], q), mul(inv_t, compose(v[d + 1], q))))

    base = rat(1, 7)
    assert h(0) == add(base, mul(rat(r[1], r[0]), compose(b[0], q)))
    assert h(0) == base
    assert h(1) == base
    c2 = add(base, rat(1 << 5, 21))  # Q^2 = 1+T^2+T^4
    assert h(2) == c2
    c3 = add(c2, rat(1 << 6, 21))
    assert add(h(3), rat(1 << 2)) == c3

    # Omitting the actual early positive-position source at (s,j)=(2,1)
    # leaves a false correction-free identity; it is rejected exactly.
    assert h(3) != c3

    here = Path(__file__)
    output = {
        'scope': 'Exact rational telescope coefficients, base case, analytically derived depth-two and depth-three examples, and a necessary polynomial correction. No old directed-response checks or Rule 30 trajectory scans run.',
        'script_sha256': hashlib.sha256(here.read_bytes()).hexdigest(),
        'rational_arithmetic_dependency_sha256': hashlib.sha256(here.with_name('verify_directed_response.py').read_bytes()).hexdigest(),
        'general_telescope_coefficient_identities': True,
        'base_identity': True,
        'depth_two': {'numerator': c2[0], 'denominator': c2[1]},
        'depth_three': {'numerator': c3[0], 'denominator': c3[1], 'polynomial_correction': 4},
        'missing_correction_control_rejected': True,
        'passed': True,
    }
    args.output.write_text(json.dumps(output, indent=2) + '\n')
    print(json.dumps(output))


if __name__ == '__main__':
    main()
