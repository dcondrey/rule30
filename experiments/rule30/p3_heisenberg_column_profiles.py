"""Compact incoming-digit profiles and their exact finite-group limitation.

Only a fixed one-column profile is constructed. No growing profile tree or
new actual orbit is enumerated. Actual words come from the saved32x3 orbit.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path

from p3_four_period_central_carry import (
    IDENTITY_BLOCK, apply_block, controlled_digit, summary_step, word_block,
)


ZERO = (0,) * 8
IDENTITY_ANNOTATION = (ZERO, 0)
IDENTITY_PROFILE = (ZERO, (ZERO,) * 4, 0)


def heisenberg(first, second):
    """Chronological product; coordinates p0,p1,q0,q1,Z00,Z01,Z10,Z11."""
    p, c, q, d, w, fbar, a, h = first
    P, C, Q, D, W, Fbar, A, H = second
    return (p ^ P, c ^ C, q ^ Q, d ^ D,
            w ^ W ^ (P & q), fbar ^ Fbar ^ (P & d),
            a ^ A ^ (C & q), h ^ H ^ (C & d))


def reverse_phase(value):
    p, c, q, d, w, fbar, a, h = value
    return (p, p ^ c, q, q ^ d, w,
            w ^ fbar ^ p, w ^ a ^ p, w ^ fbar ^ a ^ h)


def concatenate(first, second):
    left, n = first
    right, m = second
    return heisenberg(left, reverse_phase(right) if n % 2 else right), (n + m) % 4


def letter(digit):
    if digit not in range(4):
        raise ValueError("Expected a base-four digit")
    c, d = int(digit != 0), 1 ^ (digit >> 1)
    return (c, 0, d, 0, 0, 0, 0, 0), 1


def annotate(word):
    result = IDENTITY_ANNOTATION
    for digit in word:
        result = concatenate(result, letter(digit))
    return result


def raw_zero_state(annotation, even_start=False):
    value, n = annotation
    if even_start:
        value = reverse_phase(value)
    u, c, v, d, w, fbar, a, h = value
    selected_count_parity = ((n + int(even_start)) // 2) % 2
    return u, v, w, c, d, h, a, fbar ^ (u & d), selected_count_parity ^ c


def apply_annotation(annotation, initial=(0,) * 9, even_start=False):
    delta = raw_zero_state(annotation, even_start)
    u, v, w, c, d, h, a, f, k = delta
    result = [x ^ y for x, y in zip(initial, delta)]
    result[2] ^= u & initial[1]
    result[5] ^= c & initial[4]
    result[6] ^= c & initial[1]
    result[7] ^= d & initial[0]
    return tuple(result)


def endpoint(annotation, incoming):
    value, _ = annotation
    u, _, v, _, w, _, _, _ = value
    a, b = incoming & 1, incoming >> 1
    return (a ^ u) + 2 * (b ^ (v & a) ^ w ^ u ^ (u & v))


def concatenate_profiles(first, second):
    left, left_outputs, n = first
    right, right_outputs, m = second
    new_input, length = concatenate((left, n), (right, m))
    outputs = []
    for incoming in range(4):
        middle = endpoint((left, n), incoming)
        outputs.append(concatenate((left_outputs[incoming], n),
                                   (right_outputs[middle], m))[0])
    return new_input, tuple(outputs), length


def letter_profile(digit):
    incoming = letter(digit)[0]
    outputs = tuple(letter(controlled_digit(digit, state))[0] for state in range(4))
    return incoming, outputs, 1


def profile(word):
    result = IDENTITY_PROFILE
    for digit in word:
        result = concatenate_profiles(result, letter_profile(digit))
    return result


def repeat_profile(value, exponent):
    """The fixed one-column profile group has exponent dividing16."""
    if not isinstance(exponent, int) or exponent < 0:
        raise ValueError("Expected a nonnegative repeat exponent")
    remainder = exponent % 16
    result = IDENTITY_PROFILE
    current = value
    operations = 0
    while remainder:
        if remainder & 1:
            result = concatenate_profiles(result, current)
            operations += 1
        remainder >>= 1
        if remainder:
            current = concatenate_profiles(current, current)
            operations += 1
    return result, {"input_exponent_bits": exponent.bit_length(),
                    "reduced_modulus": 16, "reduced_exponent": exponent % 16,
                    "profile_compositions": operations}


def transduce(word, incoming=0):
    result = []
    for digit in word:
        incoming = controlled_digit(digit, incoming)
        result.append(incoming)
    return result


def verify():
    values = list(itertools.product(range(2), repeat=8))
    basis = [ZERO] + [tuple(int(i == j) for i in range(8)) for j in range(8)]
    for value in values:
        assert reverse_phase(reverse_phase(value)) == value
        square = heisenberg(value, value)
        assert heisenberg(square, square) == ZERO
    automorphism_cases = 0
    for first, second in itertools.product(basis, repeat=2):
        assert reverse_phase(heisenberg(first, second)) == heisenberg(
            reverse_phase(first), reverse_phase(second))
        automorphism_cases += 1
    associative_cases = 0
    for a, b, c in itertools.product(basis, repeat=3):
        assert heisenberg(heisenberg(a, b), c) == heisenberg(a, heisenberg(b, c))
        associative_cases += 1
    append_cases = 0
    for value, n, digit in itertools.product(values, range(4), range(4)):
        current = value, n
        updated = concatenate(current, letter(digit))
        raw = raw_zero_state(current)
        assert raw_zero_state(updated) == summary_step(raw, digit, bool(n % 2))
        append_cases += 1

    here = Path(__file__).resolve()
    rows = json.loads(here.with_name("p3-autonomous-profile-bound.json").read_text())[
        "verification"]["known_three_digit_zero_orbit"]
    z = [[rows[t % 32][j] for t in range(1, 33)] for j in range(3)]
    root = [1] * 32
    assert z[0] == [1, 2, 3, 0] * 8
    assert z[1] == [1, 2, 1, 3, 0, 3, 0, 0] * 4
    assert transduce(root) == z[0]
    assert transduce(z[0]) == z[1]
    assert transduce(z[1]) == z[2]
    words = [[], [0], [1], [2], [3], [0, 1, 2], root, z[0], z[1]]
    starts = [(0,) * 9] + [tuple(int(i == j) for i in range(9)) for j in range(9)]
    action_cases = profile_cases = 0
    for word in words:
        annotation = annotate(word)
        old = word_block(word)
        for initial, phase in itertools.product(starts, (False, True)):
            assert apply_annotation(annotation, initial, phase) == apply_block(old, initial, phase)
            action_cases += 1
        complete = profile(word)
        assert complete == concatenate_profiles(profile(word[:3]), profile(word[3:]))
        for incoming in range(4):
            output = transduce(word, incoming)
            old_output = word_block(output)
            assert endpoint(annotation, incoming) == (output[-1] if output else incoming)
            assert complete[1][incoming] == annotate(output)[0]
            for initial, phase in itertools.product(starts, (False, True)):
                assert apply_annotation((complete[1][incoming], complete[2]), initial, phase) == apply_block(
                    old_output, initial, phase)
                profile_cases += 1
        for repetitions in ((0, 1, 2, 3) if len(word) <= 3 else (0, 1)):
            assert repeat_profile(complete, repetitions)[0] == profile(word * repetitions)
        # Verify the exponent bound without using modular reduction itself.
        full = IDENTITY_PROFILE
        for _ in range(16):
            full = concatenate_profiles(full, complete)
        assert full == IDENTITY_PROFILE
    root_generator = profile([1])
    eighth = IDENTITY_PROFILE
    for _ in range(8):
        eighth = concatenate_profiles(eighth, root_generator)
    assert eighth != IDENTITY_PROFILE
    assert concatenate_profiles(eighth, eighth) == IDENTITY_PROFILE

    root_profile, first_profile, second_profile = map(profile, (root, z[0], z[1]))
    assert root_profile == first_profile == IDENTITY_PROFILE
    assert second_profile != IDENTITY_PROFILE
    assert second_profile[0] == ZERO
    assert raw_zero_state((second_profile[1][0], 0)) == (0, 0, 1, 0, 0, 0, 0, 0, 0)
    assert word_block(root) == word_block(z[0]) == IDENTITY_BLOCK
    full_input_action_checks = []
    for word in (root, z[0]):
        outputs = [word_block(transduce(word, incoming)) for incoming in range(4)]
        assert outputs == [IDENTITY_BLOCK] * 4
        full_input_action_checks.append(outputs)
    return {"heisenberg_fourth_power_cases": len(values),
            "phase_involution_cases": len(values),
            "phase_automorphism_basis_cases": automorphism_cases,
            "associativity_basis_cases": associative_cases,
            "complete_counter_append_contexts": append_cases,
            "old_full_action_basis_controls": action_cases,
            "all_incoming_profile_basis_controls": profile_cases,
            "fixed_profile_bits": 42,
            "universal_profile_exponent": 16,
            "sharp_profile_order_control": {"word": [1], "order": 16},
            "profile_tree_bits_formula": "8*(4^(k+1)-1)/3+2",
            "actual_virtual_boundary_closure_failure": {
                "common_length": 32, "common_start_phase": "time1 is odd",
                "common_incoming_digit": 0,
                "virtual_word": root, "actual_column_words": z,
                "identical_complete_input_profiles": [root_profile, first_profile],
                "four_old_output_actions_each_identity": full_input_action_checks,
                "unequal_next_profiles": [first_profile, second_profile],
                "distinguishing_output_zero_state": [0, 0, 1, 0, 0, 0, 0, 0, 0],
                "virtual_word_is_boundary_not_interior_column": True},
            "all_length_theorem": {
                "N_choice": "4*exponent(G)",
                "requires_fixed_finite_group_homomorphism": True,
                "column_update_and_endpoint_readout_may_depend_on_N": True,
                "requires_spatially_homogeneous_update_and_readout": True,
                "requires_virtual_boundary_in_contract": True,
                "rules_out_growing_or_position_dependent_profiles": False}}


def main():
    here = Path(__file__).resolve()
    root = here.parents[2]
    report = root / "docs/rule30/RESULTS-p3-heisenberg-column-profiles.md"
    sources = [here, report, here.with_name("p3_four_period_central_carry.py"),
               here.with_name("p3-autonomous-profile-bound.json")]
    result = {"schema": "rule30.p3-heisenberg-column-profiles.v1",
              "verification": verify(), "sublinear_marked_query_proved": False,
              "source_sha256": {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in sources}}
    here.with_name("p3-heisenberg-column-profiles.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "counter_contexts": 4096,
                      "full_incoming_profile_bits": 42,
                      "actual_complete_profile_closure_refuted": True}))


if __name__ == "__main__":
    main()
