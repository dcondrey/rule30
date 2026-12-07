"""Exact period-bound test for binary, zero-padded LSD DFAO sequences.

The all-length implication is proved in RESULTS-r1-automatic-period-bound.md.
This program checks the finite product automaton and supplies small-machine
regressions; no finite simulation establishes the implication.
"""
from __future__ import annotations
from collections import deque
import itertools
import json
import math
import hashlib
from pathlib import Path
import sys

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent


def value(delta, output, n, start=0):
    q = start
    while n:
        q = delta[q][n & 1]
        n >>= 1
    return output[q]


def mismatch(delta, output, start=0):
    """Return an exact n>=2^N with u(n)!=u(n+P), or prove none exists.

    Reading n and n+P synchronously needs only the addition carry and the
    current digit position until the fixed shift P has been exhausted.
    After that point the product is stationary. A Boolean records whether
    a 1 at bit position >=N has been read. High-zero padding is permitted.
    """
    N = len(delta)
    assert all(output[delta[q][0]] == output[q] for q in range(N))
    H = 1 << N
    P = H * math.lcm(*range(1, N+1))
    cap = max(N+1, P.bit_length())
    initial = (start, start, 0, 0, False)
    queue = deque([initial])
    paths = {initial: (0, 0)}
    while queue:
        q, r, carry, position, large = state = queue.popleft()
        n, digits = paths[state]
        if position == cap and carry == 0 and large and output[q] != output[r]:
            assert n >= H and value(delta, output, n, start) != value(delta, output, n+P, start)
            return dict(eventually_periodic=False, H=H, P=P, witness=n,
                        product_states=len(paths), witness_digits=digits)
        fixed_bit = (P >> position) & 1 if position < cap else 0
        for bit in (0, 1):
            total = bit+fixed_bit+carry
            following = (delta[q][bit], delta[r][total & 1], total >> 1,
                         min(position+1, cap), large or (bit == 1 and position >= N))
            if following not in paths:
                paths[following] = (n+(bit << digits), digits+1)
                queue.append(following)
    return dict(eventually_periodic=True, H=H, P=P, witness=None,
                product_states=len(paths))


def reachable(delta):
    seen, queue = {0}, [0]
    for q in queue:
        for r in delta[q]:
            if r not in seen:
                seen.add(r)
                queue.append(r)
    return len(seen) == len(delta)


def regression():
    results = []
    for N in (1, 2, 3):
        counts = dict(states=N, labelled_reachable_padded_machines=0,
                      eventually_periodic=0, aperiodic=0, product_states=0,
                      forward_value_checks=0, largest_witness=0)
        for flat in itertools.product(range(N), repeat=2*N):
            delta = tuple(tuple(flat[2*q:2*q+2]) for q in range(N))
            if not reachable(delta):
                continue
            for output in itertools.product((0, 1), repeat=N):
                if not all(output[delta[q][0]] == output[q] for q in range(N)):
                    continue
                counts['labelled_reachable_padded_machines'] += 1
                test = mismatch(delta, output)
                counts['product_states'] += test['product_states']
                counts['eventually_periodic' if test['eventually_periodic'] else 'aperiodic'] += 1
                if test['eventually_periodic']:
                    for n in range(test['H'], 256):
                        assert value(delta, output, n) == value(delta, output, n+test['P'])
                        counts['forward_value_checks'] += 1
                else:
                    n = test['witness']
                    counts['largest_witness'] = max(counts['largest_witness'], n)
                    assert value(delta, output, n) != value(delta, output, n+test['P'])
                    counts['forward_value_checks'] += 1
        results.append(counts)
    # Independent named formulas: parity of binary population (Thue-Morse),
    # valuation parity of n+1, and the finite exceptional sequence [n=0].
    examples = [
        ('thue_morse', ((0, 1), (1, 0)), (0, 1), False,
         lambda n: n.bit_count() & 1),
        ('valuation_parity', ((2, 1), (3, 0), (2, 2), (3, 3)), (0, 1, 0, 1), False,
         lambda n: ((n+1) & -(n+1)).bit_length()-1 & 1),
        ('one_exception', ((0, 1), (1, 1)), (1, 0), True, lambda n: int(n == 0)),
        ('rule90_lone_seed_neighbour', ((3, 1), (2, 1), (2, 3), (3, 3)),
         (0, 1, 1, 0), False, lambda n: int(n > 0 and n & (n+1) == 0)),
    ]
    named = []
    for name, delta, output, expected, formula in examples:
        assert all(value(delta, output, n) == formula(n) for n in range(4096))
        test = mismatch(delta, output)
        assert test['eventually_periodic'] is expected
        named.append(dict(name=name, formula_checks=4096, **test))
    ladder_path = HERE.parent / 'ladder' / 'ladder.py'
    assert hashlib.sha256(ladder_path.read_bytes()).hexdigest() == '589ab8443e8e61a604561823335d1066eeac5d6b093800a70e8d4a1f943ff96e'
    sys.path[:0] = [str(ladder_path.parent), str(HERE.parent / 'ladder-rung2')]
    from ladder import FWD
    from controls import rule90_control
    row = [int(x == 0) for x in range(-257, 258)]
    rule90_cells = 0
    for t in range(256):
        assert row[258-t] == int(t > 0 and t & (t+1) == 0)
        following = [FWD[90](*row[i:i+3]) for i in range(len(row)-2)]
        rule90_cells += len(following)
        row = following
    report = dict(evidence='U lemma plus C finite products and M scalar regressions',
                  exhaustive_labelled_machines=results, named_examples=named,
                  rule90_frozen_forward_cells=rule90_cells,
                  rule90_neighbour_samples=256,
                  unchanged_rule90_control=rule90_control(6),
                  rule30_claim='None: this is an automaticity test, used to certify a candidate observable.')
    path = HERE / 'automatic-period-bound.json'
    if path.exists():
        assert json.loads(path.read_text()) == report
    else:
        path.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    regression()
