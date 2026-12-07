"""Exact finite controls for the written all-order Markov theorem."""
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def gate(rule, a, b, c):
    return (rule >> (4 * a + 2 * b + c)) & 1


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def measure_control(p, maximum=8):
    pairs = list(product((0, 1), repeat=2))
    r = {s: p if s != (1, 1) else 1 - p for s in pairs}
    pi = {s: r[s] / (1 + 2 * p) for s in pairs}
    q1 = {s: p if s == (0, 0) else 1 - p for s in pairs}
    q = {(a, b, c): q1[a, b] if c else 1 - q1[a, b]
         for a, b, c in product((0, 1), repeat=3)}
    assert sum(pi.values()) == 1
    for a, b, c in product((0, 1), repeat=3):
        y = gate(30, a, b, c)
        assert y == (a ^ (b | c))
        assert q[a, b, c] == (p if y else 1 - p) * r[b, c] / r[a, b]
    for b, c in pairs:
        assert sum(pi[a, b] * q[a, b, c] for a in (0, 1)) == pi[b, c]
    checked = 0
    for n in range(1, maximum + 1):
        output = {y: Fraction(0) for y in product((0, 1), repeat=n)}
        preimage_ends = {y: set() for y in output}
        for x in product((0, 1), repeat=n + 2):
            probability = pi[x[:2]]
            for i in range(n):
                probability *= q[x[i:i + 3]]
            y = tuple(gate(30, *x[i:i + 3]) for i in range(n))
            expected_product = p ** sum(y) * (1 - p) ** (n - sum(y))
            assert probability == r[x[-2:]] / (1 + 2 * p) * expected_product
            output[y] += probability
            assert x[-2:] not in preimage_ends[y]
            preimage_ends[y].add(x[-2:])
        for y, probability in output.items():
            assert probability == p ** sum(y) * (1 - p) ** (n - sum(y))
            assert preimage_ends[y] == set(pairs)
            checked += 1
        assert sum(output.values()) == 1
    if p != Fraction(1, 2):
        assert q1[0, 0] != q1[1, 0]  # rejects order <= 1
    else:
        assert set(q1.values()) == {Fraction(1, 2)}
        assert set(pi.values()) == {Fraction(1, 4)}
    minimal_input_order = (0 if len(set(q1.values())) == 1 else
                           1 if all(q1[0, b] == q1[1, b] for b in (0, 1)) else 2)
    return dict(parameter=str(p), exact_image_cylinders=checked,
                maximum_output_length=maximum,
                minimal_input_order=minimal_input_order,
                independent_output_order=0,
                input_pair_probabilities={''.join(map(str, s)): str(pi[s]) for s in pairs},
                next_one_probabilities={''.join(map(str, s)): str(q1[s]) for s in pairs},
                input_one_density=str(pi[0, 1] + pi[1, 1]),
                output_one_density=str(p))


def main():
    parameters = [Fraction(1, 3), Fraction(2, 5), Fraction(3, 4), Fraction(1, 2)]
    images = [measure_control(p) for p in parameters]
    theta = Fraction(2, 3)
    conditionals = [theta * Fraction(1, 2) ** (k + 1)
                    / (1 - theta + theta * Fraction(1, 2) ** k)
                    for k in range(1, 10)]
    assert all(a > b > 0 for a, b in zip(conditionals, conditionals[1:]))
    assert theta / 2 == Fraction(1, 3)
    for phase in (0, 1):
        row = [(i + phase) % 2 for i in range(9)]
        assert [gate(30, *row[i:i + 3]) for i in range(7)] == row[1:-1]
    assert gate(30, 0, 0, 0) == 0
    assert all(gate(204, a, b, c) == b for a, b, c in product((0, 1), repeat=3))
    p = Fraction(1, 3)
    assert Fraction(1, 5) != (1 - Fraction(3, 5)) ** 2
    for case in images[:-1]:
        assert case['minimal_input_order'] == case['independent_output_order'] + 2
        assert case['independent_output_order'] != case['minimal_input_order'] + 2
    sources = [HERE / 'RESULTS.md', Path(__file__).resolve(),
               ROOT / 'experiments/rule30/additive-width-growth/RESULTS.md',
               ROOT / 'experiments/rule30/additive-width-growth/CONTROL-210.md']
    result = dict(status='pass', evidence='exact finite controls; arbitrary-order theorem is written',
                  image_controls=images,
                  mixture=dict(theta=str(theta), one_density=str(theta / 2),
                               zero_run_conditionals=list(map(str, conditionals))),
                  negative_controls=['wrong input independence rejected by pair probability',
                                     'wrong order direction rejected by explicit 2-to-0 image',
                                     'full-support biased invariant mixture has decreasing conditionals',
                                     'checkerboard invariant has no full support',
                                     'identity CA preserves biased independent measures'],
                  source_sha256={str(p.relative_to(ROOT)): digest(p) for p in sources},
                  imported_primary_source='https://doi.org/10.1007/s10955-015-1281-2',
                  imported_results=['Corollary 7', 'Proposition 8', 'Corollary 10 (alternative invariant proof)'])
    target = HERE / 'verification.json'
    target.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(dict(status=result['status'],
                          checked_image_cylinders=sum(r['exact_image_cylinders'] for r in images),
                          report_sha256=digest(HERE / 'RESULTS.md'))))


if __name__ == '__main__':
    main()
