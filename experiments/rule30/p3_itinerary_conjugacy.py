"""Exact H itinerary coding and its output-driven base-four ABC automaton.

Forward and inverse itinerary prefixes have charged quadratic constructions.
The K automaton and a constant-run compiler are executable; no fast growing-
index power algorithm is asserted. The inverse module is independent.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from p3_dyadic_sections import state_value, word_value
from p3_itinerary_inverse import inverse_prefix, k_inverse_prefix
from p3_query_cone_rewrite import literal_core


PERM = {'A': (0, 3, 2, 1), 'B': (1, 2, 3, 0), 'C': (3, 2, 1, 0)}
FOLLOW = ('A', 'B', 'C', 'C')


def H(x):
    return (x >> 2) ^ ((x >> 1) | x)


def iterate_h(x, steps):
    for _ in range(steps):
        x = H(x)
    return x


def valuation(x):
    assert x > 0
    return (x & -x).bit_length()-1


def prefix_digits(x, digits):
    """Explicit low-first digits with only the requested prefix converted."""
    if not isinstance(digits, int) or digits < 0:
        raise ValueError('Expected a nonnegative base-four prefix length')
    if not isinstance(x, int) or x < 0:
        raise ValueError('The finite prefix implementation expects a nonnegative integer')
    if not digits:
        return []
    x &= (1 << (2*digits))-1
    bits = bin(x)[2:].zfill(2*digits)
    return [int(bits[end-2:end], 2) for end in range(len(bits), 0, -2)]


def integer_from_digits(digits):
    return int(''.join(str(digit) for digit in reversed(digits)), 4) if digits else 0


def phi_prefix(x, digits):
    """Phi(x) mod4^digits, by shrinking scalar-bit rows, with gate counts."""
    incoming = prefix_digits(x, digits)
    row = [bit for digit in incoming for bit in (digit & 1, digit >> 1)]
    output = []
    gates = 0
    for t in range(digits):
        output.append(row[0]+2*row[1])
        if t+1 < digits:
            row = [row[j+2] ^ (row[j+1] | row[j]) for j in range(len(row)-2)]
            gates += len(row)
    assert gates == digits*(digits-1)
    value = integer_from_digits(output)
    return value, {'digits': digits, 'boolean_updates': gates,
                   'input_bits_used': 2*digits, 'output_bits': 2*digits}


def k_digits(digits, state='C'):
    """Explicit digit-word action; one constant-size state transition per digit."""
    if state not in PERM or any(digit not in range(4) for digit in digits):
        raise ValueError('Expected an ABC state and base-four input digits')
    output = []
    for digit in digits:
        emitted = PERM[state][digit]
        output.append(emitted)
        state = FOLLOW[emitted]
    return output, state


def k_prefix(x, digits, state='C'):
    incoming = prefix_digits(x, digits)
    output, _ = k_digits(incoming, state)
    return integer_from_digits(output)


def k_word_prefix(word, x, digits):
    for state in word:
        x = k_prefix(x, digits, state)
    return x


def k_section_word(word, digit):
    """A section in the new automaton, preserving chronological word order."""
    result = []
    for state in word:
        digit = PERM[state][digit]
        result.append(FOLLOW[digit])
    return ''.join(result), digit


def k_run(state, digit, count):
    """Compress one constant input run into a prefix, repeated period, suffix.

    At most three local transitions are examined, even for binary-encoded
    enormous counts. This handles one K action, not an arbitrary K power.
    """
    if state not in PERM or digit not in range(4) or not isinstance(count, int) or count < 0:
        raise ValueError('Expected an ABC state, base-four digit, and nonnegative count')
    initial = state
    seen, states, output = {}, [], []
    while len(output) < count and state not in seen:
        seen[state] = len(output)
        states.append(state)
        emitted = PERM[state][digit]
        output.append(emitted)
        state = FOLLOW[emitted]
    transitions = len(output)
    if len(output) == count:
        prefix, period, repetitions, suffix, final = output, [], 0, [], state
    else:
        start = seen[state]
        prefix, period = output[:start], output[start:]
        repetitions, rest = divmod(count-start, len(period))
        suffix = period[:rest]
        final = states[start+rest]
    assert len(prefix)+len(period)*repetitions+len(suffix) == count
    assert transitions <= 3
    return {'initial_state': initial, 'input_digit': digit, 'input_count': count,
            'output_prefix': prefix, 'output_period': period,
            'period_repetitions': repetitions, 'output_suffix': suffix,
            'final_state': final, 'local_state_transitions': transitions}


def cocycle(x, steps):
    """Two-bit XOR between H^steps(Cx) and C(H^steps x)."""
    e = f = 0
    for _ in range(steps):
        a, b = x & 1, (x >> 1) & 1
        following = H(x)
        next_a = following & 1
        e, f = (a ^ e)*(b ^ f), (1 ^ next_a)*(b ^ f)
        x = following
    return e+2*f


def verify():
    isometry_cases = 0
    images = {}
    for x in range(64):
        value, stats = phi_prefix(x, 3)
        images[x] = value
        reconstructed, inverse_stats = inverse_prefix(value, 3)
        assert reconstructed == x
        assert stats['boolean_updates'] == inverse_stats['boolean_updates'] == 6
        for tail in (1, 5):
            assert phi_prefix(x+64*tail, 3)[0] == value
        for y in range(x):
            assert valuation(x ^ y) == valuation(value ^ images[y])
            if (x ^ y) & 3 == 0:
                assert valuation(H(x) ^ H(y)) == valuation(x ^ y)-2
            isometry_cases += 1
    assert set(images.values()) == set(range(64))
    conjugacy = []
    for digits in (1, 2, 3, 5):
        for x in (0, 1, 2, 3, 12, 55, 200, 891, (1 << 40)+5):
            encoded, _ = phi_prefix(x, digits)
            for state in 'ABC':
                lhs = phi_prefix(state_value(state, x), digits)[0]
                rhs = k_prefix(encoded, digits, state)
                assert lhs == rhs
                assert k_inverse_prefix(rhs, digits, state) == encoded
                conjugacy.append({'digits': digits, 'input': x, 'state': state,
                                   'encoded_input': encoded, 'encoded_output': rhs})
            larger = phi_prefix(x, digits+1)[0]
            assert phi_prefix(H(x), digits)[0] == larger >> 2
    word_sections = []
    for word in ('A', 'B', 'C', 'CA', 'BC', 'ABC', 'CACAB'):
        section, digit = k_section_word(word, 0)
        assert section == literal_core(word, True)
        for x in (0, 1, 17):
            assert phi_prefix(word_value(word, x), 4)[0] == k_word_prefix(word, phi_prefix(x, 4)[0], 4)
        word_sections.append({'word': word, 'zero_digit_section': section,
                              'emitted_digit': digit})
    actual_rays = []
    for length in (1, 2, 3, 5, 8):
        source = word_value('C'*length, 0)
        for position in sorted({0, length//2, length-1}):
            digits = position+1
            encoded = k_word_prefix('C'*length, 0, digits)
            actual = iterate_h(source, position) & 3
            assert (encoded >> (2*position)) & 3 == actual
            actual_rays.append({'C_exponent': length, 'itinerary_position': position,
                                'actual_source': source, 'itinerary_digit': actual,
                                'literal_K_digit_transitions': length*digits})
    run_cases = 0
    for state in 'ABC':
        for digit in range(4):
            for count in range(13):
                result = k_run(state, digit, count)
                expanded = (result['output_prefix']+result['output_period']*result['period_repetitions']
                            +result['output_suffix'])
                expected, final = k_digits([digit]*count, state)
                assert (expanded, result['final_state']) == (expected, final)
                run_cases += 1
    huge_runs = [k_run('C', digit, (1 << 40)+7) for digit in (0, 2, 3)]
    errors = []
    for x in (0, 1, 3, 12, 55, 200, 891):
        for steps in (0, 1, 2, 5):
            actual = iterate_h(state_value('C', x), steps) ^ state_value('C', iterate_h(x, steps))
            assert actual < 4 and actual == cocycle(x, steps)
    for h in (0, 1, 2, 3, 4, 7, 8):
        x = word_value('C'*h, 0)
        value = cocycle(x, h)
        assert value == iterate_h(state_value('C', x), h) ^ state_value('C', iterate_h(x, h))
        errors.append({'h': h, 'source_C_exponent': h, 'commutator_low2': value})
    return {'complete_three_digit_prefix_map': [images[x] for x in range(64)],
            'complete_three_digit_pair_isometry_controls': isometry_cases,
            'generator_conjugacy_controls': conjugacy,
            'word_section_Q_identity_controls': word_sections,
            'actual_C_ray_digit_controls': actual_rays,
            'constant_run_controls': run_cases, 'huge_constant_run_controls': huge_runs,
            'cocycle_controls': 28, 'actual_diagonal_cocycle_controls': errors,
            'largest_actual_C_exponent': 8}


def main():
    here = Path(__file__).resolve()
    result = {'schema': 'rule30.p3-itinerary-conjugacy.v1',
              'verification': verify(),
              'proved': ['Phi is a compatible2-adic isometry and bijection, with Phi(Hx)=Phi(x)>>2.',
                         'Phi conjugates each originalABC generator to the output-driven base4 state with the same root permutation.',
                         'One base4 zero section of a chronological generator word is literallyQ(word).',
                         'The exact two-bit HC cocycle has the displayed four-state recurrence.'],
              'prefix_construction_cost': 'Forward and inverse of an m-digit prefix each use m(m-1) Boolean local updates, with O(m) output/conversion work in explicit bit/digit-array representation.',
              'scope': 'Explicit realization of standard permutative itinerary coding. The one-pass run compiler does not assert a cheap K-power or growing-index singleton query.',
              'source_sha256': {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                                for path in (here, here.with_name('p3_dyadic_sections.py'),
                                             here.with_name('p3_itinerary_inverse.py'),
                                             here.with_name('p3_query_cone_rewrite.py'))}}
    output = here.with_name('p3-itinerary-conjugacy.json')
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({'status': 'PASS', 'artifact': str(output),
                      'isometry_pairs': result['verification']['complete_three_digit_pair_isometry_controls'],
                      'generator_conjugacy_controls': len(result['verification']['generator_conjugacy_controls']),
                      'constant_run_controls': result['verification']['constant_run_controls'],
                      'actual_diagonal_cocycle': result['verification']['actual_diagonal_cocycle_controls']}, indent=2))


if __name__ == '__main__':
    main()
