"""Exact period test for padded MSB DFAOs in an arbitrary integer radix.

This extends the existing binary certificate, without changing it.  The
uniform lemma is in RESULTS-r1-radix-automatic-period-bound.md.  The second,
LSD implementation below is used only as an independent regression.
"""
from __future__ import annotations

from collections import deque
import itertools
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent


def digits(n, base):
    assert base >= 2 and n >= 0
    result = []
    while n:
        n, bit = divmod(n, base)
        result.append(bit)
    return tuple(reversed(result))


def value(delta, output, n, start=0):
    base = len(delta[0])
    q = start
    for bit in digits(n, base):
        q = delta[q][bit]
    return output[q]


def endpoint_pairs(delta, start=0):
    """All (q(n),q(n+P)) for n>=H, each with one exact representative."""
    N, base = len(delta), len(delta[0])
    assert base >= 2 and all(len(row) == base for row in delta)
    assert all(0 <= target < N for row in delta for target in row)
    assert delta[start][0] == start
    H = base**N
    P = H * math.lcm(*range(1, N+1))
    fixed = digits(P, base)
    initial = (start, start, 0, -1, 0)
    paths = {initial: (0, 0)}
    todo = deque([initial])
    pairs = {}
    while todo:
        q, r, carry_out, phase, length = state = todo.popleft()
        n, m = paths[state]
        if phase == len(fixed):
            if carry_out == 0 and length == N+1:
                assert m == n+P and n >= H
                pairs.setdefault((q, r), n)
            continue
        positions = ((0, -1), (fixed[0], 1)) if phase == -1 else ((fixed[phase], phase+1),)
        for constant, next_phase in positions:
            for digit in range(base):
                for carry_in in (0, 1):
                    other = digit+constant+carry_in-base*carry_out
                    if not 0 <= other < base:
                        continue
                    next_length = min(N+1, length+1) if length or digit else 0
                    following = (delta[q][digit], delta[r][other], carry_in,
                                 next_phase, next_length)
                    if following not in paths:
                        paths[following] = (base*n+digit, base*m+other)
                        todo.append(following)
    bound = 2*N*N*(len(fixed)+2)*(N+2)
    assert len(paths) <= bound
    return dict(base=base, H=H, P=P, product_states=len(paths),
                product_bound=bound,
                pairs=[dict(states=list(pair), witness=n) for pair, n in sorted(pairs.items())])


def mismatch(delta, output, start=0):
    exact = endpoint_pairs(delta, start)
    for record in exact['pairs']:
        q, r = record['states']
        if output[q] != output[r]:
            n = record['witness']
            assert value(delta, output, n, start) != value(delta, output, n+exact['P'], start)
            return dict(eventually_periodic=False, witness=n, **exact)
    return dict(eventually_periodic=True, witness=None, **exact)


def reverse(delta, output):
    """Reversal by output functions, independent of the MSB addition graph."""
    functions = [tuple(output)]
    ids = {functions[0]: 0}
    result = []
    for function in functions:
        row = []
        for bit in range(len(delta[0])):
            following = tuple(function[delta[q][bit]] for q in range(len(delta)))
            if following not in ids:
                ids[following] = len(functions)
                functions.append(following)
            row.append(ids[following])
        result.append(tuple(row))
    return tuple(result), tuple(f[0] for f in functions)


def lsd_classification(delta, output):
    N, base = len(delta), len(delta[0])
    assert all(output[delta[q][0]] == output[q] for q in range(N))
    H = base**N
    P = H*math.lcm(*range(1, N+1))
    fixed = tuple(reversed(digits(P, base)))
    cap = max(N+1, len(fixed))
    initial = (0, 0, 0, 0, False)
    seen, todo = {initial}, deque([initial])
    while todo:
        q, r, carry, position, large = todo.popleft()
        if position == cap and carry == 0 and large and output[q] != output[r]:
            return False
        constant = fixed[position] if position < len(fixed) else 0
        for digit in range(base):
            total = digit+constant+carry
            following = (delta[q][digit], delta[r][total % base], total//base,
                         min(position+1, cap), large or (digit != 0 and position >= N))
            if following not in seen:
                seen.add(following)
                todo.append(following)
    return True


def regression():
    from msb_automatic_period_bound import mismatch as binary_mismatch, regression as binary_regression
    rows = []
    for base, N in ((2, 1), (2, 2), (2, 3), (3, 1), (3, 2), (3, 3),
                    (4, 2), (6, 2)):
        counts = dict(base=base, states=N, exhaustive=True, cores=0,
                      output_labelings=0, eventually_periodic=0, aperiodic=0,
                      endpoint_pairs=0, scalar_checks=0)
        tables = itertools.product(range(N), repeat=base*N-1)
        for rest in tables:
            flat = (0,)+tuple(rest)
            delta = tuple(tuple(flat[base*q:base*q+base]) for q in range(N))
            exact = endpoint_pairs(delta)
            counts['cores'] += 1
            counts['endpoint_pairs'] += len(exact['pairs'])
            for output in itertools.product((0, 1), repeat=N):
                direct = not any(output[a] != output[b] for a, b in
                                 (record['states'] for record in exact['pairs']))
                rev_delta, rev_output = reverse(delta, output)
                assert direct == lsd_classification(rev_delta, rev_output)
                if base == 2:
                    assert direct == binary_mismatch(delta, output)['eventually_periodic']
                counts['output_labelings'] += 1
                counts['eventually_periodic' if direct else 'aperiodic'] += 1
                for record in exact['pairs']:
                    a, b = record['states']
                    n = record['witness']
                    assert value(delta, output, n) == output[a]
                    assert value(delta, output, n+exact['P']) == output[b]
                    counts['scalar_checks'] += 2
        rows.append(counts)
    ternary = ((0, 0, 1), (1, 1, 0))
    test = mismatch(ternary, (0, 1))
    assert not test['eventually_periodic']
    for n in range(4096):
        assert value(ternary, (0, 1), n) == (digits(n, 3).count(2) & 1)
    binary = binary_regression()
    return dict(evidence='U radix lemma; C finite product and exhaustive listed tables; M formula regression',
                regressions=rows, ternary_digit_two_parity=dict(formula_checks=4096, **test),
                unchanged_binary_regression=True,
                rule90_forward_samples=binary['rule90_forward_samples'],
                rule90_forward_cells=binary['rule90_forward_cells'],
                unchanged_rule90_control=binary['unchanged_rule90_control'],
                scope='No Rule 30 diagram constructed. Rule 90 control remains binary; no base-3 encoding is assumed.')


if __name__ == '__main__':
    result = regression()
    target = HERE/'radix-automatic-period-bound.json'
    target.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))
