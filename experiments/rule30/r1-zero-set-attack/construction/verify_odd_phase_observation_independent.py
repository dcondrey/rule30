"""Exact independent endpoint replay for the odd-phase lifted catalog.

Uses an unbounded coarse-prefix difference graph followed by a finite
low-digit dynamic program. It never enumerates the exponentially many
low words for the augmented automata.
"""
from collections import deque
import itertools
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def independent(delta):
    size = len(delta)
    onset, period = 1 << size, (1 << size)*math.lcm(*range(1, size+1))
    width = period.bit_length()
    initial = (0, 0, 0, False)
    seen, queue = {initial}, deque([initial])
    while queue:
        a, b, difference, positive = queue.popleft()
        for bit, shifted in itertools.product((0, 1), repeat=2):
            next_difference = 2*difference+shifted-bit
            if next_difference not in (0, 1):
                continue
            following = delta[a][bit], delta[b][shifted], next_difference, positive or bool(bit)
            if following not in seen:
                seen.add(following)
                queue.append(following)
    # n=2^width*m+r. The coarse difference m'−m is exactly the
    # carry out of the low-word addition. Positive m clears the threshold.
    states = seen
    low_states = 0
    for position in range(width-1, -1, -1):
        constant = (period >> position) & 1
        following = set()
        for a, b, carry_out, large in states:
            for bit, carry_in in itertools.product((0, 1), repeat=2):
                shifted = bit+constant+carry_in-2*carry_out
                if shifted in (0, 1):
                    following.add((delta[a][bit], delta[b][shifted], carry_in,
                                   large or bool(bit and position >= size)))
        states = following
        low_states += len(states)
    return {(a, b) for a, b, carry, large in states if not carry and large}, len(seen), low_states


def run_state(axis, n):
    q = 0
    for digit in bin(n)[2:]:
        q = axis[q][int(digit)]
    return q


def main():
    source = HERE/'direct-dfa-odd-phase-N3-T40-q8.json'
    data = json.loads(source.read_text())
    pairs = witnesses = coarse_states = low_states = folded = 0
    for record in data['records']:
        axis, odd, low = record['axis'], record['odd_modulus'], record['low_bits']
        assert odd == 5 and low == 3 and record['period'] == 40
        augmented = tuple(tuple(odd*axis[q][bit]+(2*s+bit) % odd for bit in (0, 1))
                          for q in range(len(axis)) for s in range(odd))
        assert augmented == tuple(tuple(row) for row in record['augmented_axis'])
        exact, a, b = independent(augmented)
        saved = record['exact']
        assert exact == {tuple(item['states']) for item in saved['pairs']}
        assert saved['P'] % odd == 0
        expected = set()
        for item in saved['pairs']:
            qa, s = divmod(item['states'][0], odd)
            qb, ss = divmod(item['states'][1], odd)
            n, p = item['witness'], saved['P']
            assert n >= saved['H'] and s == ss == n % odd == (n+p) % odd
            assert (run_state(axis, n), run_state(axis, n+p)) == (qa, qb)
            witnesses += 1
            for r in range(8):
                a1, b1 = qa, qb
                for digit in (r//4, (r//2) % 2):
                    a1, b1 = axis[a1][digit], axis[b1][digit]
                if a1 != b1:
                    expected.add((8*s+r, min(a1, b1), max(a1, b1)))
        assert sorted(expected) == [tuple(row) for row in record['pre_final_pairs']]
        pairs += len(exact)
        coarse_states += a
        low_states += b
        folded += len(expected)
    report = dict(evidence='C exact independent lifted-endpoint and phase-fold replay',
                  axes=len(data['records']), endpoint_pairs=pairs, exact_witnesses=witnesses,
                  independent_coarse_states=coarse_states, independent_low_digit_states=low_states,
                  pre_final_pairs=folded, all_augmented_relations_equal=True,
                  scope='Audits the T40 observation predicate; no new Rule30 construction or refutation')
    output = HERE/'direct-dfa-odd-phase-independent.json'
    if output.exists():
        assert json.loads(output.read_text()) == report
    else:
        output.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
