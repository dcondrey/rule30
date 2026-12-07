#!/usr/bin/env python3
"""Independent finite controls for the written simultaneous-cube theorem.

No optimizer, random sample, repository import, or image-depth census is run.
The finite controls do not prove the all-h existence theorem.
"""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def bit(rule, a, b, c):
    return (rule >> (4 * a + 2 * b + c)) & 1


def physical_step(row, rule=30):
    if not row:
        return frozenset()
    return frozenset(i for i in range(min(row) - 1, max(row) + 2)
                     if bit(rule, int(i-1 in row), int(i in row), int(i+1 in row)))


def packed_step(x):
    return (x << 2) ^ ((x << 1) | x)


def unpack(x, offset=0):
    return frozenset(i + offset for i in range(x.bit_length()) if (x >> i) & 1)


def inverse_table(rule):
    table = []
    for y in (0, 1):
        row = []
        for state in range(4):
            b, c = divmod(state, 2)
            choices = [a for a in (0, 1) if bit(rule, a, b, c) == y]
            assert len(choices) == 1
            row.append(2 * choices[0] + b)
        table.append(row)
    return table


def action(table, word, state):
    for y in reversed(word):
        state = table[y][state]
    return state


def inverse_finite(row):
    """Literal truth-table inverse; nonzero zero-tail state cannot close."""
    if not row:
        return frozenset()
    lo, hi = min(row), max(row)
    out = set()
    b = c = 0
    for i in range(hi, lo - 1, -1):
        y = int(i in row)
        choices = [a for a in (0, 1) if bit(30, a, b, c) == y]
        assert len(choices) == 1
        a = choices[0]
        if a:
            out.add(i - 1)
        b, c = a, b
    if b or c:
        return None
    return frozenset(out)


def irreducible(row):
    r = max(row)
    return int(r - 2 in row) == int(r - 1 in row)


def reverse_word(word, state):
    """Output at i reconstructs input at i-1, keeping physical indices."""
    n = len(word)
    b, c = divmod(state, 2)
    inp = {n - 1: b, n: c}
    for i in range(n - 1, -1, -1):
        choices = [a for a in (0, 1) if bit(30, a, b, c) == word[i]]
        assert len(choices) == 1
        a = choices[0]
        inp[i - 1] = a
        b, c = a, b
    return inp


def reset_controls():
    table = inverse_table(30)
    assert table == [[0, 2, 3, 3], [2, 0, 1, 1]]
    reset_actions = {}
    for word, target in (((0, 0, 1, 0), 3), ((1, 0, 1, 0), 1)):
        outputs = [action(table, word, q) for q in range(4)]
        assert outputs == [target] * 4
        reset_actions[''.join(map(str, word))] = outputs
    wrong = [action(table, (0, 1, 0, 0), q) for q in range(4)]
    assert len(set(wrong)) > 1
    # The zero-output inverse transition has no nonzero path back to zero.
    for q in (1, 2, 3):
        seen = set()
        while q not in seen:
            assert q != 0
            seen.add(q)
            q = table[0][q]
    corridor_cases = 0
    base = (0, 0, 1, 0) + (1, 0, 1, 1, 0, 0, 1, 0) * 2 + (0, 0, 1, 0)
    assert len(base) == 24
    for mask in range(4):
        changed = list(base)
        D = {j for k, j in enumerate((7, 9)) if (mask >> k) & 1}
        for j in D:
            changed[j] ^= 1
        for p, q in product(range(4), repeat=2):
            a = reverse_word(base, p)
            b = reverse_word(changed, q)
            diff = {i for i in range(-1, 21) if a[i] != b[i]}
            assert diff <= (set(range(1, max(D))) if D else set())
            corridor_cases += 1
    return {'inverse_gates': 8, 'reset_actions': reset_actions,
            'wrong_orientation_action': wrong, 'corridor_pairs': corridor_cases}


def fair_block_controls():
    counts = []
    total_inputs = total_fibers = 0
    for rule in (30, 90):
        for n in range(1, 6):
            fibers = Counter()
            for x in product((0, 1), repeat=n + 2):
                y = tuple(bit(rule, *x[i:i+3]) for i in range(n))
                fibers[y] += 1
            assert len(fibers) == 2**n and set(fibers.values()) == {4}
            total_inputs += 2**(n + 2)
            total_fibers += len(fibers)
            counts.append({'rule': rule, 'length': n, 'fiber_size': 4})
    return {'inputs': total_inputs, 'fibers': total_fibers, 'cases': counts}


# Fixed complete cubes, packed with the low input bit at coordinate zero.
# offset translates their output variation sites to the displayed S.
CUBES = (
    {'h': 1, 'offset': -6, 'S': (0, 1),
     'inputs': (525, 565, 629, 597),
     'outputs': (3627, 3755, 3883, 4011)},
    {'h': 2, 'offset': -6, 'S': (0, 2),
     'inputs': (1101, 1109, 1029, 1045),
     'outputs': (18515, 18771, 19539, 19795)},
    {'h': 2, 'offset': -10, 'S': (0, 1, 2),
     'inputs': (9429, 9557, 9781, 10125, 8757, 9045, 8277, 8533),
     'outputs': (132435, 136531, 140627, 144723, 148819, 152915, 157011, 161107)},
)


def cube_controls():
    receipt = []
    precursor_count = ancestry_links = 0
    for case in CUBES:
        h, offset, S = case['h'], case['offset'], case['S']
        images = []
        endpoints = set()
        output_endpoints = set()
        for x, expected in zip(case['inputs'], case['outputs']):
            inp = unpack(x, offset)
            row, packed = inp, x
            lo, hi = min(inp), max(inp)
            assert lo + 1 not in inp
            assert hi - 1 not in inp and hi - 2 not in inp
            assert inverse_finite(inp) is None and irreducible(inp)
            endpoints.add((lo, hi))
            for t in range(h):
                new = physical_step(row)
                packed = packed_step(packed)
                assert new == unpack(packed, offset - t - 1)
                assert inverse_finite(new) == row
                assert irreducible(new)
                row = new
                ancestry_links += 1
            assert packed == expected
            images.append(row)
            output_endpoints.add((min(row), max(row)))
            precursor_count += 1
        assert len(endpoints) == len(output_endpoints) == 1
        lo, hi = next(iter(endpoints))
        assert output_endpoints == {(lo - h, hi + h)}
        base = images[0]
        assert len(images) == 2**len(S)
        for mask, row in enumerate(images):
            D = {j for k, j in enumerate(S) if (mask >> k) & 1}
            assert row ^ base == D
        # Corrupting a common exterior bit is detected as such.
        bad = images[-1] ^ {hi + h + 1}
        assert not (bad ^ base) <= set(S)
        receipt.append({'h': h, 'S': list(S), 'precursors': list(case['inputs']),
                        'packed_outputs': list(case['outputs']), 'offset': offset,
                        'input_endpoints': [lo, hi], 'exact_depth': h,
                        'common_J': hi - lo, 'cube_size': len(images)})
    # h=0 and S=empty are separate, exact edge cases.
    S = (-1, 1)
    P, R = min(S) - 2, max(S) + 3
    for mask in range(4):
        row = frozenset({P, R} | {i for j, i in enumerate(S) if mask >> j & 1})
        assert inverse_finite(row) is None and irreducible(row)
    singleton = frozenset({0})
    assert inverse_finite(singleton) is None and irreducible(singleton)
    return {'complete_cubes': receipt, 'precursors': precursor_count,
            'ancestry_links': ancestry_links, 'zero_depth_corners': 4,
            'empty_S_singleton_control': True, 'corrupted_exterior_rejected': True}


def probability_and_buffer_controls():
    probabilities = []
    for h in range(1, 17):
        q = (2*h - 1).bit_length()
        k, L = 16*q, 64*q
        failure_bound = h * Fraction(15, 16)**k
        assert Fraction(15, 16)**16 < Fraction(1, 2)
        assert 2**q >= 2*h and failure_bound < Fraction(1, 2)
        a, b = -3, 4
        I = (a-h*L-2*h, b+h)
        P, R = I[0]-2, I[1]+3
        assert R-P+1 == (b-a+1)+h*L+3*h+5
        assert (a-h*L-h)-h == I[0]
        assert (b-h+h)+h == I[1]
        probabilities.append({'h': h, 'q': q, 'L': L,
                              'union_failure_upper_bound': str(failure_bound)})
    buffer_cases = 0
    for h in range(4):
        D = {-2, 1}
        common = frozenset(i for i in range(-15, 16) if ((i*i + 3*i + 5) % 7) < 3)
        original = (common, common ^ D)
        a, b = min(D), max(D)
        I = (a-2*h, b+2*h)
        P, R = I[0]-2, I[1]+3
        truncated = tuple(frozenset({P, R} | {i for i in row if I[0] <= i <= I[1]})
                          for row in original)
        full, short = original, truncated
        for _ in range(h):
            full = tuple(physical_step(row) for row in full)
            short = tuple(physical_step(row) for row in short)
        assert full[0] ^ full[1] == short[0] ^ short[1]
        buffer_cases += 1
    # Removing the buffer can change the disagreement pattern.
    a, b = frozenset({-1}), frozenset({-1, 0})
    no_buffer_a, no_buffer_b = frozenset(), frozenset({0})
    assert physical_step(a) ^ physical_step(b) != physical_step(no_buffer_a) ^ physical_step(no_buffer_b)
    return {'probability_cases': probabilities, 'buffer_cases': buffer_cases,
            'zero_buffer_weakening_rejected': True}


def rule90_controls():
    table = inverse_table(90)
    assert all(sorted(row) == list(range(4)) for row in table)
    for word in ((0, 0, 1, 0), (1, 0, 1, 0)):
        assert len({action(table, word, q) for q in range(4)}) == 4
    cases = 0
    for x in range(1, 128):
        row = unpack(x)
        for _ in range(3):
            row = physical_step(row, 90)
            assert len(row) % 2 == 0
            cases += 1
    return {'inverse_gates': table, 'finite_even_parity_cases': cases,
            'all_depth_obstruction': 'Every nonzero-depth finite image has even parity; singleton difference impossible.'}


def controls():
    return {'status': 'PASS', 'reset': reset_controls(),
            'fair_blocks': fair_block_controls(), 'cubes': cube_controls(),
            'probability_and_buffer': probability_and_buffer_controls(),
            'rule90': rule90_controls(),
            'scope': 'Finite independent controls of the written all-h simultaneous existence proof; no bounded search proves the theorem.'}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    result = controls()
    dependencies = [HERE/'RESULTS.md', Path(__file__).resolve(),
                    ROOT/'experiments/rule30/conditional-entropy-rigidity/RESULTS.md',
                    ROOT/'experiments/rule30/p1-period2-invariant/RESULTS-TRACE-LEFT-EDGE.md',
                    ROOT/'experiments/rule30/finite-ancestry-tail/RESULTS.md',
                    ROOT/'experiments/rule30/singleton-splice-ancestry/RESULTS.md']
    result['sha256'] = {str(p.relative_to(ROOT)): digest(p) for p in dependencies}
    (HERE/'verification.json').write_text(json.dumps(result, indent=2, sort_keys=True)+'\n')
    print('PASS: 16 complete cube precursors, 28 ancestry links, 64 reset-corridor pairs, '
          '496 fair-block inputs, 16 exact union bounds; Rule90 and corrupted-buffer controls rejected.')


if __name__ == '__main__':
    main()
