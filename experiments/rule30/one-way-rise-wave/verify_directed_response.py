#!/usr/bin/env python3
"""Check directed-source identities, without running a Rule 30 trajectory.

Polynomials over F_2 are integers whose bits are their coefficients.
All rational operations are exact. Finite coefficients are independently
checked by propagating sets of occupied sites under Rule 60 and injecting
prescribed sources. The general theorems remain the written arguments.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def pmul(a: int, b: int) -> int:
    out = 0
    while b:
        if b & 1:
            out ^= a
        a <<= 1
        b >>= 1
    return out


def pdivmod(a: int, b: int) -> tuple[int, int]:
    assert b
    q = 0
    while a and a.bit_length() >= b.bit_length():
        k = a.bit_length() - b.bit_length()
        q ^= 1 << k
        a ^= b << k
    return q, a


def pgcd(a: int, b: int) -> int:
    while b:
        a, b = b, pdivmod(a, b)[1]
    return a


def rat(n: int, d: int = 1) -> tuple[int, int]:
    assert d
    g = pgcd(n, d)
    return pdivmod(n, g)[0], pdivmod(d, g)[0]


def add(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int]:
    return rat(pmul(a[0], b[1]) ^ pmul(b[0], a[1]), pmul(a[1], b[1]))


def mul(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int]:
    return rat(pmul(a[0], b[0]), pmul(a[1], b[1]))


def power(a: tuple[int, int], n: int) -> tuple[int, int]:
    out = rat(1)
    while n:
        if n & 1:
            out = mul(out, a)
        a = mul(a, a)
        n >>= 1
    return out


def peval(poly: int, x: tuple[int, int]) -> tuple[int, int]:
    out = rat(0)
    for k in reversed(range(poly.bit_length())):
        out = add(mul(out, x), rat((poly >> k) & 1))
    return out


def compose(a: tuple[int, int], x: tuple[int, int]) -> tuple[int, int]:
    n, d = peval(a[0], x), peval(a[1], x)
    assert d[0]
    return mul(n, rat(d[1], d[0]))


def series(a: tuple[int, int], count: int) -> list[int]:
    n, d = a
    assert d & 1
    out: list[int] = []
    for t in range(count):
        bit = (n >> t) & 1
        for k in range(1, min(t + 1, d.bit_length())):
            bit ^= ((d >> k) & 1) & out[t - k]
        out.append(bit)
    return out


def poly(bits: tuple[int, ...] | list[int]) -> int:
    return sum(b << i for i, b in enumerate(bits))


def value(prefix: tuple[int, ...], cycle: tuple[int, ...], t: int) -> int:
    return prefix[t] if t < len(prefix) else cycle[(t - len(prefix)) % len(cycle)]


def source_fraction(prefix: tuple[int, ...], cycle: tuple[int, ...]) -> tuple[int, int]:
    return add(rat(poly(prefix)), rat(poly(cycle) << len(prefix), 1 | (1 << len(cycle))))


def shift_source(prefix: tuple[int, ...], cycle: tuple[int, ...], start: int):
    if start < len(prefix):
        return prefix[start:], cycle
    phase = (start - len(prefix)) % len(cycle)
    return (), cycle[phase:] + cycle[:phase]


def ray_fraction(d: int, prefix: tuple[int, ...], cycle: tuple[int, ...]):
    start = max(0, d)
    p, c = shift_source(prefix, cycle, start)
    a = source_fraction(p, c)
    q = rat(4, 3)  # T^2 / (1+T)
    prefactor = mul(rat(1 << (2 * start - d + 1)), power(rat(1, 3), start - d + 1))
    return mul(prefactor, compose(a, q))


def direct_response(d: int, prefix: tuple[int, ...], cycle: tuple[int, ...], count: int,
                    spatial_error: int = 0) -> list[int]:
    # Independent wave evolution; no binomial coefficients or rational series.
    occupied: set[int] = set()
    out = []
    for s in range(count):
        out.append(int(0 in occupied))
        occupied ^= {i + 1 for i in occupied}
        if value(prefix, cycle, s):
            occupied.symmetric_difference_update({-s + d + spatial_error})
    return out


def denominator_factors(d: int) -> tuple[int, int, int]:
    counts = []
    for f in (3, 7):
        count = 0
        while d != 1:
            q, r = pdivmod(d, f)
            if r:
                break
            d = q
            count += 1
        counts.append(count)
    return counts[0], counts[1], d


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    count = 160
    sources = [
        ('zero', (), (0,)),
        ('constant', (), (1,)),
        ('period_two', (), (1, 0)),
        ('period_four', (), (1, 0, 0, 1)),
        ('transient_period_four', (1, 0, 1, 1, 0), (0, 1, 1, 1)),
        ('single_pulse', (1,), (0,)),
        ('odd_period_control', (0, 1), (0, 0, 1)),
    ]
    cases = []
    for label, prefix, cycle in sources:
        for d in (0, 1, 4, 9):
            r = ray_fraction(d, prefix, cycle)
            expected = direct_response(d, prefix, cycle, count)
            assert series(r, count) == expected, (label, d)
            factors = denominator_factors(r[1])
            if len(cycle) & (len(cycle) - 1) == 0:
                assert factors[2] == 1, (label, d, factors)
                m = 1
                while m < max(factors[:2]):
                    m <<= 1
                assert pdivmod(1 | (1 << (3 * m)), r[1])[1] == 0
            cases.append({'source': label, 'depth': d, 'numerator': r[0],
                          'denominator': r[1], 'denominator_factor_counts_and_remainder': factors,
                          'coefficients_checked': count})

    edge = ray_fraction(-1, (), (1,))
    assert edge == rat(4, pmul(3, 7))
    assert series(edge, count) == direct_response(-1, (), (1,), count)
    combined = add(rat(1, 3), edge)
    assert combined == rat(1, 7)
    assert series(combined, count) == [int(t % 3 != 2) for t in range(count)]

    # Reject a one-time-step-late injection and a one-site-right displacement.
    shifted_time = mul(edge, rat(2))
    assert series(shifted_time, count) != direct_response(-1, (), (1,), count)
    assert series(edge, count) != direct_response(-1, (), (1,), count, spatial_error=1)

    # Arbitrary prescribed targets are produced by pulses at s=d, j=0.
    targets = [
        [1] + [0] * (count - 1),
        [int(t % 5 in (0, 1)) for t in range(count)],
        [1] + [int(t > 0 and t & (t - 1) == 0) for t in range(1, count)],
    ]
    background = series(rat(1, 7), count)
    for target in targets:
        assert target[0] == 1
        difference = [a ^ b for a, b in zip(target, background)]
        pulses = [difference[t] ^ difference[t - 1] for t in range(1, count)]
        correction = series(rat(poly([0] + pulses), 3), count)
        assert [a ^ b for a, b in zip(background, correction)] == target

    output = {
        'scope': 'Exact rational identities plus finite independent prescribed-source wave checks; no Rule 30 orbit is simulated. General periodic-strip and infinite-expansion theorems are written proofs, not formally verified here.',
        'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'ray_cases': cases,
        'mandatory_edge_identity': {'numerator': edge[0], 'denominator': edge[1], 'checked': True},
        'unforced_plus_edge': {'numerator': combined[0], 'denominator': combined[1], 'checked': True},
        'negative_controls_rejected': ['one_time_step_late', 'one_site_right'],
        'arbitrary_target_prefixes_checked': len(targets),
        'passed': True,
    }
    args.output.write_text(json.dumps(output, indent=2) + '\n')
    print(json.dumps({'passed': True, 'ray_cases': len(cases),
                      'coefficients_per_case': count, 'negative_controls': 2,
                      'arbitrary_target_controls': len(targets), 'script_sha256': output['script_sha256']}))


if __name__ == '__main__':
    main()
