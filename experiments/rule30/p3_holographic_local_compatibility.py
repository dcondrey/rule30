"""Exact local checks for the independent-edge COPY4/matchgate route.

No spacetime enumeration is used. Cyclotomic arithmetic covers all eight
canonical homogeneous complex bases admitted by COPY4 parity. Separate
rational controls use four genuinely different edge bases. The arbitrary
independent-basis reduction is a flattening proof in the report.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from fractions import Fraction
from pathlib import Path


class Cyclotomic:
    def __init__(self, modulus):
        self.modulus = tuple(modulus)  # low coefficient first, monic
        self.degree = len(modulus) - 1
        self.zero = (0,) * self.degree
        self.one = self.reduce([1])
        self.root = self.reduce([0, 1])

    def reduce(self, coefficients):
        p = list(coefficients)
        while len(p) > self.degree:
            top = p.pop()
            offset = len(p) - self.degree
            for j in range(self.degree):
                p[offset + j] -= top * self.modulus[j]
        return tuple(p + [0] * (self.degree - len(p)))

    def add(self, a, b):
        return tuple(x + y for x, y in zip(a, b))

    def neg(self, a):
        return tuple(-x for x in a)

    def mul(self, a, b):
        p = [0] * (2 * self.degree - 1)
        for j, x in enumerate(a):
            for k, y in enumerate(b):
                p[j + k] += x * y
        return self.reduce(p)

    def power(self, a, n):
        result = self.one
        for _ in range(n):
            result = self.mul(result, a)
        return result


WORDS = tuple(itertools.product((0, 1), repeat=4))


def transform_legwise(ring, matrices, tensor):
    result = {}
    for output in WORDS:
        total = ring.zero
        for source, value in tensor.items():
            term = ring.one if value == 1 else ring.zero
            for matrix, o, s in zip(matrices, output, source):
                term = ring.mul(term, matrix[o][s])
            total = ring.add(total, term)
        result[output] = total
    return result


def transform(ring, matrix, tensor):
    return transform_legwise(ring, [matrix] * 4, tensor)


class Rationals:
    zero, one = Fraction(0), Fraction(1)
    add = staticmethod(lambda a, b: a + b)
    neg = staticmethod(lambda a: -a)
    mul = staticmethod(lambda a, b: a * b)


def independent_basis_controls(gate, copy):
    ring = Rationals()
    records = []
    for parity in (0, 1):
        phases = tuple(map(Fraction, (2, 3, 5))) + (Fraction((-1) ** parity, 30),)
        scales = ((2, 7), (3, 11), (5, 13), (17, 19))
        bases, duals = [], []
        for alpha, (first, second) in zip(phases, scales):
            bases.append(((first * alpha, Fraction(first)),
                          (second * alpha, Fraction(-second))))
            duals.append(((1 / (first * alpha), Fraction(1, first)),
                          (1 / (second * alpha), Fraction(-1, second))))
        eq = transform_legwise(ring, bases, copy)
        out = transform_legwise(ring, duals, gate)
        assert all((value != 0) == (sum(word) % 2 == parity) for word, value in eq.items())
        pairs = (('0000', '1111'), ('1100', '0011'),
                 ('1010', '0101'), ('1001', '0110')) if parity == 0 else (
                 ('1000', '0111'), ('0100', '1011'),
                 ('0010', '1101'), ('0001', '1110'))
        assert sum((-1) ** k * eq[tuple(map(int, a))] * eq[tuple(map(int, b))]
                   for k, (a, b) in enumerate(pairs)) == 0
        witnesses = []
        for desired in (0, 1):
            word = next(w for w in WORDS if sum(w) % 2 == desired and out[w] != 0)
            witnesses.append({'word': ''.join(map(str, word)), 'coefficient': str(out[word])})
        records.append({'copy_parity': parity, 'independent_phases': list(map(str, phases)),
                        'row_scales': scales, 'gate_mixed_parity_witnesses': witnesses})
    # A deliberately easy linear rule also fails this particular route.
    rule90 = {(a, b, c, a ^ c) for a, b, c in itertools.product((0, 1), repeat=3)}
    assert (0, 0, 0, 0) in rule90 and (1, 1, 1, 1) not in rule90
    return records


def all_arity_sparse_witnesses():
    records = []
    for arity in (3, 4, 6):
        mask = (1 << arity) - 1
        for source in (0, sum(1 << j for j in range(0, arity, 2))):
            complement = source ^ mask
            values = {source: 2, complement: 3}
            first, second = source ^ 1, complement ^ 1
            assert first ^ second == mask
            terms = []
            for position in range(arity):
                flip = 1 << position
                terms.append((-1) ** (position + 1) *
                             values.get(first ^ flip, 0) * values.get(second ^ flip, 0))
            assert terms == [-6] + [0] * (arity - 1)
            records.append({'arity': arity, 'source': source, 'complement': complement,
                            'identity_terms': terms, 'nonzero_identity_value': sum(terms)})
    # Exact two-entry induction data: every constant background maps to0,
    # and0 remains0. No temporal block truth table is generated.
    background = [(30 >> (7 * bit)) & 1 for bit in (0, 1)]
    assert background == [0, 0]
    return {'sparse_matchgate_witnesses': records,
            'uniform_background_one_step_outputs': background,
            'all_positive_time_depths_proved_by_zero_absorption': True}


def verify():
    # An independent Wolfram-code lookup checks the stipulated Boolean gate.
    gate = {}
    for a, b, c in itertools.product((0, 1), repeat=3):
        y = (30 >> (4 * a + 2 * b + c)) & 1
        assert y == (a ^ (b | c))
        gate[a, b, c, y] = 1
    assert (0, 0, 0, 0) in gate and (1, 1, 1, 1) not in gate
    copy = {(0, 0, 0, 0): 1, (1, 1, 1, 1): 1}
    records = []
    for order, modulus in ((1, (-1, 1)), (2, (1, 1)),
                           (4, (1, 0, 1)), (8, (1, 0, 0, 0, 1))):
        ring = Cyclotomic(modulus)
        alpha, one = ring.root, ring.one
        assert ring.power(alpha, 8) == one
        inverse = ring.power(alpha, 7)
        minus_one = ring.neg(one)
        basis = ((alpha, one), (alpha, minus_one))
        # Twice B^{-T}; the omitted scalar cannot change support or parity.
        dual = ((inverse, one), (inverse, minus_one))
        for i, j in itertools.product(range(2), repeat=2):
            value = ring.add(ring.mul(basis[0][i], dual[0][j]),
                             ring.mul(basis[1][i], dual[1][j]))
            assert value == (ring.add(one, one) if i == j else ring.zero)
        transformed_copy = transform(ring, basis, copy)
        copy_parity = 1 if order == 8 else 0
        for word, value in transformed_copy.items():
            expected = ring.add(ring.power(alpha, 4),
                                one if sum(word) % 2 == 0 else minus_one)
            assert value == expected
            assert (value != ring.zero) == (sum(word) % 2 == copy_parity)
        # The single four-leg quadratic relation in the surviving parity.
        pairs = (('0000', '1111'), ('1100', '0011'),
                 ('1010', '0101'), ('1001', '0110')) if copy_parity == 0 else (
                 ('1000', '0111'), ('0100', '1011'),
                 ('0010', '1101'), ('0001', '1110'))
        relation = ring.zero
        for index, (left, right) in enumerate(pairs):
            term = ring.mul(transformed_copy[tuple(map(int, left))],
                            transformed_copy[tuple(map(int, right))])
            relation = ring.add(relation, ring.neg(term) if index % 2 else term)
        assert relation == ring.zero
        transformed_gate = transform(ring, dual, gate)
        witnesses = []
        for parity in (0, 1):
            word = next(w for w in WORDS
                        if sum(w) % 2 == parity and transformed_gate[w] != ring.zero)
            witnesses.append({'word': ''.join(map(str, word)),
                              'coefficient': transformed_gate[word]})
        # Check the Fourier/complement identity separately using weighted T.
        weighted = {s: ring.power(inverse, 4 - sum(s)) for s in gate}
        for k in WORDS:
            direct = ring.zero
            for s, value in weighted.items():
                sign = sum(a * b for a, b in zip(k, s)) % 2
                direct = ring.add(direct, ring.neg(value) if sign else value)
            assert direct == transformed_gate[k]
        records.append({'primitive_root_order': order, 'cyclotomic_modulus': modulus,
                        'copy_parity': copy_parity,
                        'gate_even_and_odd_witnesses': witnesses})
    return {'gate_truth_table_cases': 8, 'canonical_basis_classes': records,
            'independent_edge_basis_controls': independent_basis_controls(gate, copy),
            'all_arity_and_temporal_block_checks': all_arity_sparse_witnesses(),
            'complement_support_witness': {'present': '0000', 'absent': '1111'},
            'rule90_with_retained_dummy_leg_also_has_support_obstruction': True}


def main():
    here = Path(__file__).resolve()
    root = here.parents[2]
    report = root / 'docs/rule30/RESULTS-p3-holographic-local-compatibility.md'
    result = {'schema': 'rule30.p3-holographic-local-compatibility.v1',
              'verification': verify(),
              'sublinear_singleton_algorithm_proved': False,
              'scope': 'Independent invertible complex binary edge bases in the full COPY/Rule30 bulk, including every positive uniform temporal blocking depth; no pinned or contracted boundary claim.',
              'source_sha256': {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in (here, report)}}
    here.with_name('p3-holographic-local-compatibility.json').write_text(
        json.dumps(result, indent=2) + '\n')
    print(json.dumps({'status': 'PASS', 'cyclotomic_classes': 4,
                      'homogeneous_complex_bases_covered': 8,
                      'independent_rational_basis_controls': 2,
                      'rule30_gate_has_both_parities_in_every_class': True}, indent=2))


if __name__ == '__main__':
    main()
