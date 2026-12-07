"""Independent complete radix endpoint sets via coarse and low digits."""
from collections import deque
import itertools
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from radix_automatic_period_bound import endpoint_pairs, value

HERE = Path(__file__).resolve().parent


def independent(delta):
    size, base = len(delta), len(delta[0])
    onset = base**size
    shift = onset*math.lcm(*range(1, size+1))
    modulus, length = 1, 0
    while modulus <= shift:
        modulus *= base
        length += 1
    initial = (0, 0, 0, False)
    seen, queue = {initial}, deque([initial])
    while queue:
        q, r, difference, positive = queue.popleft()
        for a, b in itertools.product(range(base), repeat=2):
            following_difference = base*difference+b-a
            if following_difference not in (0, 1):
                continue
            following = (delta[q][a], delta[r][b], following_difference, positive or bool(a))
            if following not in seen:
                seen.add(following)
                queue.append(following)
    assert len(seen) <= 4*size*size
    maps = [tuple(range(size))]
    for _ in range(length):
        maps = [tuple(delta[q][digit] for q in row) for row in maps for digit in range(base)]
    result = set()
    for low in range(modulus):
        carry, shifted = divmod(low+shift, modulus)
        left, right = maps[low], maps[shifted]
        for q, r, difference, positive in seen:
            if difference == carry and (positive or low >= onset):
                result.add((left[q], right[r]))
    return result, len(seen)


def main():
    rows = []
    for base, size in ((3, 1), (3, 2), (3, 3), (4, 2)):
        counts = dict(base=base, states=size, tables=0, endpoint_pairs=0,
                      coarse_product_states=0, scalar_witness_checks=0)
        for rest in itertools.product(range(size), repeat=base*size-1):
            flat = (0,)+rest
            delta = tuple(tuple(flat[base*q:base*q+base]) for q in range(size))
            exact, states = independent(delta)
            saved = endpoint_pairs(delta)
            assert exact == {tuple(record['states']) for record in saved['pairs']}
            assert len(exact) == len(saved['pairs'])
            for record in saved['pairs']:
                number = record['witness']
                assert number >= saved['H']
                assert [value(delta, tuple(range(size)), number),
                        value(delta, tuple(range(size)), number+saved['P'])] == record['states']
                counts['scalar_witness_checks'] += 2
            counts['tables'] += 1
            counts['endpoint_pairs'] += len(exact)
            counts['coarse_product_states'] += states
        rows.append(counts)
    report = dict(evidence='C complete independent endpoint relations for every listed padded transition table',
                  method='Coarse digit-difference graph followed by all fixed low words; no production carry or folding helper',
                  regressions=rows, scope='Automatic-sequence certificate audit, not a Rule 30 construction')
    path = HERE/'radix-endpoint-independent.json'
    if path.exists():
        assert json.loads(path.read_text()) == report
    else:
        path.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
