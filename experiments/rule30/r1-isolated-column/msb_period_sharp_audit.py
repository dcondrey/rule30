"""Independent small-machine audit of the direct MSB period-bound theorem.

Classify through predicate reversal and the separately proved LSD theorem;
then check the sharper MSB bound with a separate exact addition product.
These finite checks calibrate, and do not prove, the new uniform MSB lemma.
"""
from collections import deque
import itertools
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from automatic_period_bound import mismatch, reachable

HERE = Path(__file__).resolve().parent


def reverse(delta, output):
    functions = [output]
    index = {output: 0}
    transitions = []
    for function in functions:
        row = []
        for bit in (0, 1):
            following = tuple(function[delta[q][bit]] for q in range(len(delta)))
            if following not in index:
                index[following] = len(functions)
                functions.append(following)
            row.append(index[following])
        transitions.append(tuple(row))
    return tuple(transitions), tuple(function[0] for function in functions)


def differs(delta, output, onset, period):
    assert onset > 0 and onset & (onset-1) == 0
    exponent = onset.bit_length()-1
    cap = max(exponent+1, period.bit_length())
    initial = (0, 0, 0, 0, False)
    seen, queue = {initial}, deque([initial])
    while queue:
        a, b, carry, position, large = queue.popleft()
        if position == cap and not carry and large and output[a] != output[b]:
            return True, len(seen)
        fixed_bit = (period >> position) & 1 if position < cap else 0
        for bit in (0, 1):
            total = bit+fixed_bit+carry
            following = (delta[a][bit], delta[b][total & 1], total >> 1,
                         min(cap, position+1), large or (bit == 1 and position >= exponent))
            if following not in seen:
                seen.add(following)
                queue.append(following)
    return False, len(seen)


def main():
    rows = []
    for size in (1, 2, 3):
        onset = 2**max(0, size-2)
        period = 2**(size-1)*math.lcm(*range(1, size+1, 2))
        counts = dict(states=size, machines=0, eventually_periodic=0, aperiodic=0,
                      max_reversed_states=0, sharp_product_states=0,
                      sharp_onset=onset, sharp_period=period)
        for tail in itertools.product(range(size), repeat=2*size-1):
            flat = (0,)+tail  # Leading-zero self-loop at the MSB root.
            delta = tuple(tuple(flat[2*q:2*q+2]) for q in range(size))
            if not reachable(delta):
                continue
            for output in itertools.product((0, 1), repeat=size):
                rd, ro = reverse(delta, output)
                result = mismatch(rd, ro)
                counts['machines'] += 1
                counts['max_reversed_states'] = max(counts['max_reversed_states'], len(rd))
                if result['eventually_periodic']:
                    counts['eventually_periodic'] += 1
                    bad, visited = differs(rd, ro, onset, period)
                    assert not bad
                    counts['sharp_product_states'] += visited
                else:
                    counts['aperiodic'] += 1
        rows.append(counts)
    report = dict(evidence='C independent finite regression, not a proof of the MSB theorem',
                  classification='Predicate reversal, followed by the established LSD bound',
                  test='Separate exact addition product at the sharper MSB onset and period',
                  rows=rows)
    path = HERE / 'msb-period-sharp-audit.json'
    if path.exists():
        assert json.loads(path.read_text()) == report
    else:
        path.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
