"""Direct MSB period-bound test, without reversing the observable DFAO.

The symbolic implication is in RESULTS-r1-msb-automatic-period-bound.md.
The exact finite product reads addition from high digits by retaining the
carry into the already-read higher part and guessing the next lower carry.
"""
from __future__ import annotations

from collections import deque
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent


def value(delta, output, n, start=0):
    q = start
    for bit in bin(n)[2:] if n else '':
        q = delta[q][int(bit)]
    return output[q]


def mismatch(delta, output, start=0):
    """Exact equality test for every n>=2^N against shift P=2^N*lcm(1..N)."""
    N = len(delta)
    assert delta[start][0] == start, 'leading-zero self-loop required'
    H = 1 << N
    P = H*math.lcm(*range(1, N+1))
    fixed = tuple(map(int, bin(P)[2:]))
    d = len(fixed)
    # phase=-1 reads an arbitrary leading-zero prefix of the constant P.
    # Once its first 1 is read, phase is the number of fixed digits consumed.
    # length counts n's significant digits, capped at N+1.
    initial = (start, start, 0, -1, 0)
    queue = deque([initial])
    paths = {initial: (0, 0, 0)}
    while queue:
        q, r, carry_out, phase, length = state = queue.popleft()
        n, m, digits = paths[state]
        if phase == d:
            if carry_out == 0 and length == N+1 and output[q] != output[r]:
                assert m == n+P and n >= H
                assert value(delta, output, n, start) != value(delta, output, m, start)
                return dict(eventually_periodic=False, H=H, P=P, witness=n,
                            shifted_witness=m, product_states=len(paths), witness_digits=digits)
            continue
        positions = [(0, -1), (fixed[0], 1)] if phase == -1 else [(fixed[phase], phase+1)]
        for constant_bit, next_phase in positions:
            for bit, carry_in in itertools.product((0, 1), repeat=2):
                other = bit+constant_bit+carry_in-2*carry_out
                if other not in (0, 1):
                    continue
                next_length = min(N+1, length+1) if length or bit else 0
                following = (delta[q][bit], delta[r][other], carry_in, next_phase, next_length)
                if following not in paths:
                    paths[following] = (2*n+bit, 2*m+other, digits+1)
                    queue.append(following)
    return dict(eventually_periodic=True, H=H, P=P, witness=None, product_states=len(paths))


def reverse_for_regression(delta, output):
    """Independent existing-LSD comparison only; not used by mismatch()."""
    functions = [tuple(output)]
    ids = {functions[0]: 0}
    result = []
    for function in functions:
        row = []
        for bit in (0, 1):
            following = tuple(function[delta[q][bit]] for q in range(len(delta)))
            if following not in ids:
                ids[following] = len(functions)
                functions.append(following)
            row.append(ids[following])
        result.append(tuple(row))
    return tuple(result), tuple(f[0] for f in functions)


def regression():
    from automatic_period_bound import mismatch as lsd_mismatch, reachable
    counts = []
    for N in (1, 2, 3):
        row = dict(states=N, labelled_reachable_machines=0, eventually_periodic=0,
                   aperiodic=0, direct_product_states=0, largest_direct_witness=0,
                   independent_lsd_classifications_agree=True, scalar_checks=0)
        for remaining in itertools.product(range(N), repeat=2*N-1):
            flat = (0,)+remaining
            delta = tuple(tuple(flat[2*q:2*q+2]) for q in range(N))
            if not reachable(delta):
                continue
            for output in itertools.product((0, 1), repeat=N):
                direct = mismatch(delta, output)
                reverse_delta, reverse_output = reverse_for_regression(delta, output)
                independent = lsd_mismatch(reverse_delta, reverse_output)
                assert direct['eventually_periodic'] == independent['eventually_periodic']
                row['labelled_reachable_machines'] += 1
                row['eventually_periodic' if direct['eventually_periodic'] else 'aperiodic'] += 1
                row['direct_product_states'] += direct['product_states']
                if direct['eventually_periodic']:
                    for n in range(direct['H'], direct['H']+64):
                        assert value(delta, output, n) == value(delta, output, n+direct['P'])
                        row['scalar_checks'] += 1
                else:
                    n = direct['witness']
                    assert value(delta, output, n) != value(delta, output, n+direct['P'])
                    row['largest_direct_witness'] = max(row['largest_direct_witness'], n)
                    row['scalar_checks'] += 1
        counts.append(row)
    examples = [
        ('thue_morse', ((0, 1), (1, 0)), (0, 1), False, lambda n: n.bit_count() & 1),
        ('rule90_lone_seed_neighbour', ((0, 1), (2, 1), (2, 2)), (0, 1, 0), False,
         lambda n: int(n > 0 and n & (n+1) == 0)),
        ('one_exception', ((0, 1), (1, 1)), (1, 0), True, lambda n: int(n == 0)),
        ('trailing_two_zero_period4', ((0, 2), (0, 2), (1, 2)), (1, 0, 0), True,
         lambda n: int(n % 4 == 0)),
    ]
    named = []
    for name, delta, output, expected, formula in examples:
        assert all(value(delta, output, n) == formula(n) for n in range(4096))
        test = mismatch(delta, output)
        assert test['eventually_periodic'] is expected
        named.append(dict(name=name, formula_checks=4096, **test))
    ladder = HERE.parent/'ladder'/'ladder.py'
    controls = HERE.parent/'ladder-rung2'/'controls.py'
    assert hashlib.sha256(ladder.read_bytes()).hexdigest() == '589ab8443e8e61a604561823335d1066eeac5d6b093800a70e8d4a1f943ff96e'
    assert hashlib.sha256(controls.read_bytes()).hexdigest() == '3e5da3ab9db71aaccc44cefda80cb5f08f780b3ae3fb11bff78f98d5efd3301a'
    sys.path[:0] = [str(ladder.parent), str(controls.parent)]
    from ladder import FWD
    from controls import rule90_control
    row = [int(x == 0) for x in range(-257, 258)]
    checked_cells = 0
    for t in range(256):
        assert row[258-t] == value(examples[1][1], examples[1][2], t)
        row = [FWD[90](*row[i:i+3]) for i in range(len(row)-2)]
        checked_cells += len(row)
    return dict(evidence='U symbolic bound, C finite products, M scalar regressions',
                exhaustive_regressions=counts, named_examples=named,
                rule90_forward_samples=256, rule90_forward_cells=checked_cells,
                unchanged_rule90_control=rule90_control(6),
                scope='Aperiodicity checker for an independently certified DFAO; no Rule 30 realization claim.')


def main():
    result = regression()
    path = HERE/'msb-automatic-period-bound.json'
    if path.exists():
        assert result == json.loads(path.read_text())
    else:
        path.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
