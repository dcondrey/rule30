"""Exact root and seam obstructions for K digit-pair renormalization.

Only the complete 16-value root table, its eight injective candidate
codebooks, four exactly periodic seed rays, and a two-cycle are examined. No orbit
census or growing center prefix is constructed.
"""
from __future__ import annotations

from collections import deque
import hashlib
import json
from pathlib import Path

from p3_itinerary_conjugacy import PERM, FOLLOW, k_section_word, k_word_prefix
from p3_itinerary_inverse import inverse_prefix, phi_prefix, g


def pair_action(word, pair):
    output = 0
    for position in range(2):
        word, digit = k_section_word(word, (pair >> (2*position)) & 3)
        output |= digit << (2*position)
    return output, word


def encode_prefix(code, value, digits):
    return sum(code[(value >> (2*i)) & 3] << (4*i) for i in range(digits))


def first_failure(code):
    """Compare K_CC E with E K_C, retaining both evolving state words."""
    pending = deque([('CC', 'C', ())])
    seen = {('CC', 'C')}
    edges = 0
    while pending:
        fine, coarse, path = pending.popleft()
        for digit in range(4):
            edges += 1
            actual, following_fine = pair_action(fine, code[digit])
            emitted = PERM[coarse][digit]
            following_coarse = FOLLOW[emitted]
            expected = code[emitted]
            if actual != expected:
                path += (digit,)
                source = sum(d << (2*i) for i, d in enumerate(path))
                size = len(path)
                lhs = k_word_prefix('CC', encode_prefix(code, source, size), 2*size)
                rhs = encode_prefix(code, k_word_prefix('C', source, size), size)
                assert lhs != rhs
                return {'codebook_decimal_pairs': code,
                        'source_digits_low_first': path,
                        'failing_fine_state_word': fine,
                        'failing_coarse_state': coarse,
                        'actual_pair': actual, 'required_pair': expected,
                        'full_lhs_prefix': lhs, 'full_rhs_prefix': rhs,
                        'source_prefix_digits': size,
                        'visited_state_pairs': len(seen),
                        'tested_comparison_edges': edges}
            state = following_fine, following_coarse
            if state not in seen:
                seen.add(state)
                pending.append((*state, path+(digit,)))
    return None


def periodic_action_check(incoming, expected):
    """Finite phase-state proof of a K action on an entire periodic ray."""
    state, phase = 'C', 0
    seen, transitions = set(), []
    while (state, phase) not in seen:
        seen.add((state, phase))
        digit = incoming[phase % len(incoming)]
        # Independent arithmetic realization of the three root permutations.
        output = (-digit if state == 'A' else digit+1 if state == 'B' else 3-digit) % 4
        assert output == expected[phase % len(expected)]
        following = 'A' if output == 0 else 'B' if output == 1 else 'C'
        transitions.append({'state': state, 'phase': phase,
                            'input': digit, 'output': output, 'next_state': following})
        state = following
        # All supplied periods divide two; both phases must be retained.
        phase = (phase+1) % 2
    return {'input_period': incoming, 'output_period': expected,
            'transitions': transitions, 'repeated_state_phase': [state, phase]}


def verify():
    table = [pair_action('CC', value)[0] for value in range(16)]
    for value in range(16):
        source, _ = inverse_prefix(value, 2)
        independent = phi_prefix(g(g(source, 'C'), 'C'), 2)
        assert table[value] == independent
    fixed = [v for v in range(16) if table[v] == v]
    cycles = sorted({tuple(sorted((v, table[v]))) for v in range(16)
                     if table[v] != v and table[table[v]] == v})
    assert fixed == [1, 6, 9, 14]
    assert cycles == [(2, 10), (5, 13)]
    choices = [v for cycle in cycles for v in cycle]
    codebooks = []
    for first in choices:
        for second in choices:
            code = first, second, table[second], table[first]
            if len(set(code)) == 4:
                assert all(table[code[d]] == code[3-d] for d in range(4))
                codebooks.append(code)
    assert len(codebooks) == len(set(codebooks)) == 8
    failures = [first_failure(code) for code in codebooks]
    assert all(failure is not None and failure['source_prefix_digits'] == 2 for failure in failures)
    assert table[0] == 4 and table[table[0]] == 8
    # A first output digit of a total block decoder would have to solve
    # f(Tv)=3-f(v). At each fixed root pair this has no base-four solution.
    for fixed_pair in fixed:
        assert all(digit != PERM['C'][digit] for digit in range(4))
    rays = [periodic_action_check(a, b) for a, b in
            (([0], [3]), ([3], [0, 1]), ([0, 1], [3, 2]), ([3, 2], [0, 2]))]
    exact_two_cycle = [periodic_action_check(a, b) for a, b in
                       (([1, 2], [2, 1]), ([2, 1], [1, 2]))]
    return {'complete_K_squared_root_pair_map': table,
            'independent_conjugacy_root_controls': 16,
            'root_fixed_pairs': fixed,
            'root_two_cycles': cycles,
            'all_eight_injective_codebook_failures': failures,
            'zero_seed_first_pair_K0_K2_K4': [0, table[0], table[table[0]]],
            'exact_periodic_seed_ray_actions': rays,
            'exact_K_two_cycle': exact_two_cycle,
            'periodic_ray_local_transitions': sum(len(ray['transitions']) for ray in rays),
            'two_cycle_local_transitions': sum(len(ray['transitions']) for ray in exact_two_cycle)}


def main():
    here = Path(__file__).resolve()
    result = {'schema': 'rule30.p3-digit-pair-renormalization.v1',
              'verification': verify(),
              'proved': [
                  'No injective uniform digit-to-pair code E satisfies K^2 E=E K on all inputs.',
                  'No fixed-initial-state causal encoder with its first two outputs determined by the first input digit can both intertwine and map zero to zero.',
                  'No total map D, even noncausal, satisfies D K^2=K D: K^2 has fixed rays and K has no fixed point.',
                  'No stateless pair decoder maps every actual even-time seed orbit ray K^(2L)(0) to K^L(0).'],
              'scope': 'These are specified local coding obstructions. They do not refute a stateful decoder restricted to the actual seed orbit, bounded-lookahead codes, or general index-halving algorithms.',
              'source_sha256': {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                                for path in (here, here.with_name('p3_itinerary_conjugacy.py'),
                                             here.with_name('p3_itinerary_inverse.py'))}}
    here.with_name('p3-digit-pair-renormalization.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({'status': 'PASS', 'root_pairs': 16,
                      'exhaustive_injective_codebooks': 8,
                      'maximum_source_witness_digits': max(f['source_prefix_digits'] for f in result['verification']['all_eight_injective_codebook_failures']),
                      'periodic_ray_local_transitions': result['verification']['periodic_ray_local_transitions'],
                      'two_cycle_local_transitions': result['verification']['two_cycle_local_transitions']}, indent=2))


if __name__ == '__main__':
    main()
