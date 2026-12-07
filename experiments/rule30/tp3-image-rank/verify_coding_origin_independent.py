"""Independent small controls for exact core duality and signature-image entry.

No constructor or new theorem checker is imported. The all-length proofs are
in RESULTS-CORE-DUALITY.md; these controls check conventions and exceptions.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))
from period3_active_core import quotient_driven_step, quotient_step, normalize_deep
from period3_signature import signature, interior_step
from period3_011_zero_tail_dual import (
    ROOT_XOR, SECTION, word_action, zero_transition, BRANCH_BLOCK, BRANCH_SECTION,
)


def raw_core_step(core, center):
    parity = sum(x != 0 for x in core) % 2
    return interior_step(core) + (2 if parity else center,)


def theta(word, branch):
    digit, section = word_action(word, BRANCH_BLOCK[branch], 3)
    return digit, BRANCH_SECTION[branch] + section


def coding_origin(branches):
    word, prefix = (), 0
    for j, branch in enumerate(branches):
        digit, word = theta(word, branch)
        prefix += digit * 8**j
    return prefix, word


def psi(branches, value, bits):
    mask = (1 << bits) - 1
    for branch in reversed(branches):
        low = value & ((1 << (bits - 3)) - 1)
        output = word_action(BRANCH_SECTION[branch], low, bits - 3)[0]
        value = (BRANCH_BLOCK[branch] + 8 * output) & mask
    return value


def free_integer_step(value, center):
    return (value >> 1) ^ (value | (value << 1)) ^ (center * (1 - (value & 1)))


def main():
    for symbol, bit in itertools.product(range(3), range(2)):
        output = bit ^ int(symbol != 0)
        emitted = 2 if bit else int(symbol == 2)
        assert output ^ ROOT_XOR[symbol] == bit
        assert SECTION[symbol][output] == emitted

    checked = accepted = tail_matches = 0
    wrong_orientation = None
    failures = {1: None, 2: None}
    for length in range(5):
        for word in itertools.product(range(3), repeat=length):
            core = word[::-1]
            value = signature(core)
            assert word_action(word, value, max(1, value.bit_length() + 2))[0] == 0
            for depth in range(1, 5):
                block = value & ((1 << depth) - 1)
                emitted, section = word_action(word, block, depth)
                interior = core
                for _ in range(depth):
                    interior = interior_step(interior)
                assert emitted == 0 and section[::-1] == interior

            result = zero_transition(word)
            current = core
            successful = 0
            for phase, center in enumerate((0, 1, 1)):
                following = quotient_driven_step(current, (0, 1, 1), phase)
                if following is None:
                    break
                current = raw_core_step(current, center)
                assert normalize_deep(current) == following
                successful += 1
            assert (result is not None) == (successful == 3) == ((value & 7) in (0, 7))
            if result:
                accepted += 1
                assert result[1][::-1] == current
            else:
                expected = 1 if (value & 1) != ((value >> 1) & 1) else 2
                assert successful == expected
                if failures[successful] is None:
                    failures[successful] = word
            if wrong_orientation is None and signature(word) != value:
                wrong_orientation = [word, signature(word), value]

            cut = (value.bit_length() + 2) // 3
            current_word, branches = word, []
            for _ in range(cut):
                following = zero_transition(current_word)
                if following is None:
                    break
                branch, current_word = following
                branches.append(branch)
            if len(branches) == cut:
                prefix, origin = coding_origin(branches)
                assert prefix == value
                assert signature(current_word[::-1]) == signature(origin[::-1])
                a, b = zero_transition(current_word), zero_transition(origin)
                assert (a is None) == (b is None)
                if a:
                    assert a[0] == b[0]
                    assert signature(a[1][::-1]) == signature(b[1][::-1])
                tail_matches += 1
            checked += 1

    factorizations = 0
    for length in range(4):
        for branches in itertools.product(range(2), repeat=length):
            prefix, word = coding_origin(branches)
            for value in range(8):
                lhs = psi(branches, value, 3 * (length + 1))
                rhs = prefix + 8**length * word_action(word, value, 3)[0]
                assert lhs == rhs
                factorizations += 1

    entries = future_checks = 0
    for initial in range(16):
        height = initial.bit_length()
        for drive in itertools.product(range(2), repeat=height):
            value, word, prefix = initial, (), 0
            for j, center in enumerate(drive):
                parity = value & 1
                boundary = 2 if parity else center
                digit, section = word_action(word, parity, 1)
                word = (boundary,) + section
                prefix += digit * (1 << j)
                value = free_integer_step(value, center)
            assert prefix == initial and signature(word[::-1]) == value
            if initial:
                assert len(word) == height and word[-1] == 2
                assert value.bit_length() == 2 * height
            for center in (0, 1):
                following = quotient_step(word[::-1], center)
                assert signature(following) == free_integer_step(value, center)
                future_checks += 1
            entries += 1

    # A cut before the initial integer fits in its base-eight prefix is invalid.
    short_word = (1, 0, 1)
    short_result = zero_transition(short_word)
    assert signature(short_word[::-1]) == 24 and short_result is not None
    short_prefix, short_origin = coding_origin((short_result[0],))
    assert short_prefix != 24
    assert signature(short_result[1][::-1]) != signature(short_origin[::-1])
    assert signature((1, 1)) == signature((1, 2)) == 6
    assert wrong_orientation is not None and all(v is not None for v in failures.values())

    # Wrong chronological composition fails on an already included entry case.
    wrong_word, wrong_value = (), 3
    for center in (0, 0):
        parity = wrong_value & 1
        boundary = 2 if parity else center
        _, section = word_action(wrong_word, parity, 1)
        wrong_word = section + (boundary,)  # Deliberately incorrect order.
        wrong_value = free_integer_step(wrong_value, center)
    assert wrong_word == (2, 0) and wrong_value == 13
    assert signature(wrong_word[::-1]) == 3 != wrong_value

    # By the retained exact height theorem, a signature of height <=2 has
    # normalized core length <=1. These are all such normalized cores, so
    # integer 2 is genuinely excluded at time zero; entry must be awaited.
    short_signature_image = {signature(w) for w in ((), (1,), (2,))}
    assert short_signature_image == {0, 1, 3} and 2 not in short_signature_image

    files = [Path(__file__), HERE.parent / 'period3_active_core.py',
             HERE.parent / 'period3_signature.py', HERE.parent / 'period3_survival_automaton.py',
             HERE.parent / 'period3_011_zero_tail_dual.py',
             HERE.parent / 'signature-wall-audit/SignatureWall.lean']
    receipt = {
        'status': 'passed',
        'scope': 'Independent finite controls of written all-length results; no mortality census.',
        'local_inverse_edges': 6, 'words': checked, 'accepted_macros': accepted,
        'section_depths': [1, 4], 'literal_raw_word_reversal': True,
        'coding_factorizations': factorizations, 'exact_tail_signature_matches': tail_matches,
        'arbitrary_drive_image_entries': entries, 'post_entry_future_checks': future_checks,
        'maximum_initial_integer': 15, 'empty_cases_included': True,
        'negative_controls': {'wrong_word_orientation': wrong_orientation,
                              'insufficient_base_eight_cut': {'word': short_word, 'integer': 24, 'cut': 1},
                              'wrong_entry_composition': {'initial': 3, 'drive': '00',
                                                          'true_value': 13, 'wrong_signature': 3},
                              'initial_two_outside_signature_image': 'Exact retained height bound plus complete normalized length<=1 controls'},
        'microstep_failure_controls': failures,
        'sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
    }
    (HERE / 'coding_origin_independent_verification.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({k: v for k, v in receipt.items() if k != 'sha256'}))


if __name__ == '__main__':
    main()
