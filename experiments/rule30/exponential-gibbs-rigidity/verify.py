#!/usr/bin/env python3
"""Finite exact controls for quantitative peeling; no orbit statistics."""
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TABLE = tuple((30 >> k) & 1 for k in range(8))


def gate(a, b, c):
    return TABLE[4 * a + 2 * b + c]


def forward(x):
    """Physical coordinates increase with bit index; output is shifted by one."""
    bit = lambda i: (x >> i) & 1 if i >= 0 else 0
    return sum(gate(bit(i - 1), bit(i), bit(i + 1)) << (i + 1)
               for i in range(-1, x.bit_length() + 1))


def energy(coefficients, x):
    total = Fraction(0)
    for shape, coefficient in coefficients.items():
        for i in range(max(0, x.bit_length() - max(shape))):
            if all((x >> (i + s)) & 1 for s in shape):
                total += coefficient
    return total


def defect(coefficients, x):
    return energy(coefficients, forward(x)) - energy(coefficients, x)


def delta(coefficients, m):
    return max(abs(defect(coefficients, x)) for x in range(1 << (m + 2)))


def top_value(coefficients, m, word):
    return sum((c for shape, c in coefficients.items()
                if max(shape) == m - 1 and all(word[s] for s in shape)), Fraction(0))


def top_norm(coefficients, m):
    return max(abs(top_value(coefficients, m, word))
               for word in product((0, 1), repeat=m))


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    for x in range(128):
        assert forward(x) == ((x << 2) ^ ((x << 1) | x))
    backsolve_cases = 0
    for m in range(2, 6):
        for v in product((0, 1), repeat=m - 2):
            interior = [0] * m
            for j in range(m - 2, 0, -1):
                interior[j - 1] = v[j - 1] ^ (interior[j] | interior[j + 1])
            sigma = interior[0] | interior[1]
            for a, b in product((0, 1), repeat=2):
                x = (a,) + tuple(interior) + (b,)
                out = tuple(gate(*x[i:i + 3]) for i in range(m))
                assert out == (a ^ sigma,) + v + (b,)
                backsolve_cases += 1

    anchor_rows = 0
    for m in range(2, 6):
        count = lambda x: sum(((x >> i) & 1) * ((x >> (i + m - 1)) & 1)
                              for i in range(max(0, x.bit_length() - m + 1)))
        for x in range(1 << (m + 1)):
            assert count(x) <= 2 and count(forward(x)) <= 4
            anchor_rows += 1

    functionals = []
    for M in range(1, 5):
        shapes = [(0,) + tuple(i + 1 for i, bit in enumerate(bits) if bit)
                  for bits in product((0, 1), repeat=M - 1)]
        for shape in shapes:
            functionals.append((M, {shape: Fraction(1)}))
        functionals.append((M, {s: Fraction((-1) ** len(s) * (1 + sum(s)), M + len(s))
                                 for s in shapes}))
    peel_steps, extraction_cases = 0, 0
    for M, original in functionals:
        current = original.copy()
        d0 = delta(current, M)
        for m in range(M, 1, -1):
            d = delta(current, m)
            qnorm = top_norm(current, m)
            assert qnorm <= 4 * d
            for v in product((0, 1), repeat=m - 2):
                interior = [0] * m
                for j in range(m - 2, 0, -1):
                    interior[j - 1] = v[j - 1] ^ (interior[j] | interior[j + 1])
                values = {}
                for a, b in product((0, 1), repeat=2):
                    bits = (a,) + tuple(interior) + (b,)
                    values[a, b] = defect(current, sum(bit << i for i, bit in enumerate(bits)))
                mixed = values[1, 1] - values[1, 0] - values[0, 1] + values[0, 0]
                D = top_value(current, m, (1,) + v + (1,))
                sigma = interior[0] | interior[1]
                assert mixed == (-D if sigma else D)
                extraction_cases += 1
            reduced = {s: c for s, c in current.items() if max(s) < m - 1}
            assert delta(reduced, m - 1) <= 25 * d
            current = reduced
            peel_steps += 1
        assert abs(current.get((0,), 0)) <= delta(current, 1) / 2
        for x in range(1 << (M + 2)):
            if x:
                span = x.bit_length() - ((x & -x).bit_length() - 1)
                assert abs(energy(original, x)) <= 2 * span * span * 25 ** M * d0

    c = Fraction(3, 7)
    assert defect({(0,): c}, 1) == 2 * c
    # Infinite pair energy is a finite sum on every finite configuration.
    rho = Fraction(1, 100)
    def pair_energy(x):
        sites = [i for i in range(x.bit_length()) if (x >> i) & 1]
        return sum((rho ** (j - i) for i in sites for j in sites if j > i), Fraction(0))
    assert pair_energy(1) == 0
    assert pair_energy(forward(1)) == 2 * rho + rho * rho > 0
    for n in range(1, 6):
        assert pair_energy(1 | (1 << n)) == rho ** n
    # Sum the literal shifted partial densities, independently of collecting coefficients.
    coboundary_cases = 0
    for K in range(1, 6):
        for x in range(32):
            bit = lambda i: (x >> i) & 1 if i >= 0 else 0
            u = lambda i: sum((rho ** k * bit(i + k) for k in range(1, K + 1)), Fraction(0))
            total = sum((u(i) - u(i + 1) for i in range(-K - 1, x.bit_length() + 1)), Fraction(0))
            assert total == 0
            coboundary_cases += 1
    # Without the second endpoint, the two-anchor estimate is false.
    assert sum((7 >> i) & 1 for i in range(3)) == 3 > 2
    assert 25 * rho < 1 and 625 * Fraction(1, 1000) < 1

    result = {
        'status': 'pass',
        'numbered_rule_vs_packed_rows': 128,
        'endpoint_backsolve_cases': backsolve_cases,
        'two_and_four_anchor_rows': anchor_rows,
        'rational_canonical_functionals': len(functionals),
        'peeling_steps': peel_steps,
        'mixed_defect_extraction_cases': extraction_cases,
        'width_one_singleton_defect': str(2 * c),
        'infinite_pair_control_rho': str(rho),
        'infinite_pair_singleton_defect': str(2 * rho + rho * rho),
        'infinite_pair_width_controls': 5,
        'literal_coboundary_controls': coboundary_cases,
        'rejected_weakenings': ['infinite_pair_potential_is_not_conserved',
                               'omitted_endpoint_breaks_two_anchor_bound'],
        'scope': 'Finite controls for a written uniform proof; no inferred optimal decay threshold or singleton Gibbs regularity.',
        'report_sha256': sha(HERE / 'RESULTS.md'),
        'verifier_sha256': sha(Path(__file__)),
        'dependencies': {str(p.relative_to(ROOT)): sha(p) for p in [
            ROOT / 'experiments/rule30/additive-width-growth/RESULTS.md',
            ROOT / 'experiments/rule30/additive-width-growth/CONTROL-210.md',
            ROOT / 'experiments/rule30/markov-gibbs-rigidity/RESULTS.md',
            ROOT / 'docs/rule30/AUDIT/AUDIT-rule22-sparse-sector-and-ensemble.md',
        ]},
        'external_theorem': 'Kari–Taati (2015), Corollary 10, https://link.springer.com/article/10.1007/s10955-015-1281-2',
    }
    (HERE / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
