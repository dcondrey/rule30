"""One-upstream-period evaluation of a complete four-period central carry.

This is a full-period reduction, not a general marked-diagonal algorithm.
The independent control uses the arithmetic A/B/C permutations on digits.
No longer actual orbit is generated: the actual driver is a saved period8.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path


def driver(digit):
    if digit not in range(4):
        raise ValueError("Expected a base-four digit")
    return int(digit != 0), 1 ^ (digit >> 1)


def summary_step(state, digit, even):
    """Nine-bit affine update at a specified chronological time parity."""
    u, v, w, ce, de, we, ga, f0, trace = state
    c, d = driver(digit)
    u, v, w = u ^ c, v ^ d, w ^ (c & v)
    if even:
        ga ^= c & (v ^ 1 ^ d)
        f0 ^= c ^ (d & u)
        trace ^= 1 ^ c
        ce, de, we = ce ^ c, de ^ d, we ^ (c & de)
    return u, v, w, ce, de, we, ga, f0, trace


def summarize(digits):
    if not digits or len(digits) % 2:
        raise ValueError("Expected a nonempty even-length supplied period")
    state = (0,) * 9
    for t, digit in enumerate(digits, 1):
        state = summary_step(state, digit, t % 2 == 0)
    u, v, w, gb, fa, we, ga, f0, trace = state
    four_cycle = (u, v) == (1, 1)
    hab = trace ^ we
    central = hab ^ (fa & ga) ^ (w & fa & gb) ^ (f0 & gb)
    return {"period": len(digits), "state": state,
            "quarter_rotation": four_cycle,
            "first_monodromy": {"low_translation": u, "shear": v,
                                  "high_translation": w ^ u ^ (u & v)},
            "g_a": ga, "g_b": gb, "f_0": f0, "f_a": fa,
            "H_ab": hab, "E_four_period_trace": trace,
            "central_four_period_increment": central if four_cycle else None,
            "costs": {"upstream_digit_visits": len(digits),
                      "fine_prefix_updates": len(digits),
                      "decimated_updates": len(digits) // 2,
                      "running_boolean_bits": 9}}


IDENTITY_MATRIX = tuple(1 << j for j in range(10))
IDENTITY_BLOCK = ((IDENTITY_MATRIX, IDENTITY_MATRIX), 0)


def affine_apply(matrix, vector):
    """A fixed ten-bit homogeneous linear map; no large-word arithmetic."""
    result = 0
    for j, column in enumerate(matrix):
        if (vector >> j) & 1:
            result ^= column
    return result


def affine_compose(first, second):
    """Chronological first, then second."""
    return tuple(affine_apply(second, column) for column in first)


def digit_block(digit):
    maps = []
    for even in (False, True):
        offset = summary_step((0,) * 9, digit, even)
        offset_word = sum(bit << j for j, bit in enumerate(offset))
        columns = []
        for j in range(9):
            basis = tuple(int(i == j) for i in range(9))
            image = summary_step(basis, digit, even)
            columns.append(sum(bit << k for k, bit in enumerate(image)) ^ offset_word)
        maps.append(tuple(columns) + (offset_word | (1 << 9),))
    return tuple(maps), 1


def concatenate_blocks(first, second):
    first_maps, first_parity = first
    second_maps, second_parity = second
    return (tuple(affine_compose(first_maps[phase], second_maps[phase ^ first_parity])
                  for phase in range(2)), first_parity ^ second_parity)


def word_block(digits):
    result = IDENTITY_BLOCK
    for digit in digits:
        result = concatenate_blocks(result, digit_block(digit))
    return result


def binary_repeat(block, exponent):
    if not isinstance(exponent, int) or exponent < 0:
        raise ValueError("Expected a nonnegative integer repeat exponent")
    result = IDENTITY_BLOCK
    current = block
    remaining = exponent
    compositions = rounds = 0
    while remaining:
        if remaining & 1:
            result = concatenate_blocks(result, current)
            compositions += 1
        remaining >>= 1
        rounds += 1
        if remaining:
            current = concatenate_blocks(current, current)
            compositions += 1
    return result, {"exponent_bits": exponent.bit_length(),
                    "binary_rounds": rounds, "block_compositions": compositions,
                    "homogeneous_matrix_compositions": 2 * compositions}


def counter_block_form(block):
    """Check X'=X+r, Y'=Y+L*X+s in both starting phases."""
    base = (0, 1, 3, 4, 8)
    upper = (2, 5, 6, 7)
    maps, parity = block
    if parity not in (0, 1) or len(maps) != 2:
        return False
    for matrix in maps:
        if len(matrix) != 10:
            return False
        for j, column in enumerate(matrix):
            if column < 0 or column >= 1024 or ((column >> 9) & 1) != (j == 9):
                return False
            for i in base:
                if j != 9 and ((column >> i) & 1) != (i == j):
                    return False
            if j in upper:
                for i in upper:
                    if ((column >> i) & 1) != (i == j):
                        return False
    return True


def repeat_block(block, exponent):
    if not isinstance(exponent, int) or exponent < 0:
        raise ValueError("Expected a nonnegative integer repeat exponent")
    if not counter_block_form(block):
        raise ValueError("Expected a phase-indexed counter action")
    modulus = 8 if block[1] else 4
    reduced = exponent % modulus
    result, stats = binary_repeat(block, reduced)
    stats.update({"exponent_bits": exponent.bit_length(),
                  "exponent_reduction_modulus": modulus,
                  "reduced_exponent": reduced,
                  "constant_size_counter_form_verified": True})
    return result, stats


def apply_block(block, state=(0,) * 9, even_start=False):
    vector = (1 << 9) | sum(bit << j for j, bit in enumerate(state))
    output = affine_apply(block[0][int(even_start)], vector)
    assert output & (1 << 9)
    return tuple((output >> j) & 1 for j in range(9))


def verify_blocks(actual):
    cases = 0
    starts = [(0,) * 9] + [tuple(int(i == j) for i in range(9)) for j in range(9)]
    for word in ([0], [0, 1, 2], [2, 1, 0, 3, 0], actual):
        block = word_block(word)
        assert counter_block_form(block)
        assert binary_repeat(block, 8 if block[1] else 4)[0] == IDENTITY_BLOCK
        assert block == concatenate_blocks(word_block(word[:3]), word_block(word[3:]))
        for repetitions in (0, 1, 2, 3, 5):
            repeated, _ = repeat_block(block, repetitions)
            for initial, starting_phase in itertools.product(starts, (False, True)):
                direct = initial
                phase = starting_phase
                for digit in word * repetitions:
                    direct = summary_step(direct, digit, phase)
                    phase = not phase
                assert apply_block(repeated, initial, starting_phase) == direct
                assert repeated[1] == (len(word) * repetitions) % 2
                cases += 1
    # The all-word exponent theorem is proved from the counter form. Check
    # its complete matrix identity here, without expanding the huge word.
    supplied_word = [0, 1, 2]
    block = word_block(supplied_word)
    order_bound = 8
    assert binary_repeat(block, order_bound)[0] == IDENTITY_BLOCK
    exponent = (1 << 80) + 123
    powered, stats = repeat_block(block, exponent)
    assert powered == binary_repeat(block, exponent % order_bound)[0]
    actual_four = repeat_block(word_block(actual), 4)[0]
    assert actual_four == IDENTITY_BLOCK
    assert apply_block(actual_four) == (0,) * 9
    assert direct_four_periods(actual)[1] == (0, 0, 1)
    sharp_even, sharp_odd = word_block([0, 2]), word_block([1])
    assert binary_repeat(sharp_even, 4)[0] == IDENTITY_BLOCK
    assert binary_repeat(sharp_even, 2)[0] != IDENTITY_BLOCK
    assert binary_repeat(sharp_odd, 8)[0] == IDENTITY_BLOCK
    assert binary_repeat(sharp_odd, 4)[0] != IDENTITY_BLOCK
    return {"direct_start_phase_basis_controls": cases,
            "saved_period8_split": [3, 5],
            "huge_supplied_repeat": {"word": supplied_word, "exponent": exponent,
                "represented_fine_positions": len(supplied_word) * exponent,
                "universal_affine_order_bound": order_bound, "powering_costs": stats,
                "zero_initial_summary": apply_block(powered),
                "expanded_driver_constructed": False,
                "actual_zero_ancestry_asserted": False},
            "actual_guard_scope_control": {"driver_period": 8, "repeat_count": 4,
                "summary_action_is_identity": True, "zero_initial_summary": [0] * 9,
                "direct_second_final_carry": [0, 0, 1],
                "quarter_rotation_premise_after_32_positions": False},
            "sharp_universal_order_controls": [
                {"word": [0, 2], "exact_counter_order": 4},
                {"word": [1], "exact_counter_order": 8}]}


def controlled_digit(previous, current):
    """Independent arithmetic form of the forward output-driven action."""
    if previous == 0:
        return (-current) % 4
    if previous == 1:
        return (current + 1) % 4
    return 3 - current


def direct_four_periods(digits, first=0, second=(0, 0, 0)):
    """Independent chronological cascade, retaining the requested controls."""
    p, v, q = second
    energies = []
    odd_driver = None
    first_trace = []
    for t, upstream in enumerate(digits * 4, 1):
        first = controlled_digit(upstream, first)
        c, d = driver(first)
        p, v, q = p ^ c, v ^ d, q ^ (c & v)
        if t % 2:
            odd_driver = c, d
        else:
            # Definition E=C_even*D_odd, independent of its poststate formula.
            energies.append(c & odd_driver[1])
        first_trace.append(first)
    return first, (p, v, q), energies, first_trace


def affine_eval(coefficients, a, b):
    zero, ca, cb = coefficients
    return zero ^ (ca & a) ^ (cb & b)


def verify_formal_four_cycle():
    cases = 0
    for values in itertools.product(range(2), repeat=10):
        e, g0, ga, gb, f0, fa, h0, ha, hb, hab = values
        central = hab ^ (fa & ga) ^ (e & fa & gb) ^ (f0 & gb)
        for initial in itertools.product(range(2), repeat=5):
            a, b, p, v, q = initial
            for _ in range(4):
                g = affine_eval((g0, ga, gb), a, b)
                f = f0 ^ (fa & a)
                h = h0 ^ (ha & a) ^ (hb & b) ^ (hab & a & b)
                p, v, q = p ^ g, v ^ f, q ^ (g & v) ^ h
                a, b = a ^ 1, b ^ a ^ e
            expected = (*initial[:4], initial[4] ^ central)
            assert (a, b, p, v, q) == expected
            cases += 1
    assert cases == 32768
    return cases


def verify_affine_updates():
    cases = 0
    zero = (0,) * 9
    for digit, even in itertools.product(range(4), (False, True)):
        offset = summary_step(zero, digit, even)
        columns = []
        for j in range(9):
            basis = tuple(int(i == j) for i in range(9))
            columns.append(tuple(a ^ b for a, b in zip(
                summary_step(basis, digit, even), offset)))
        for state in itertools.product(range(2), repeat=9):
            reconstructed = list(offset)
            for j, bit in enumerate(state):
                if bit:
                    reconstructed = [a ^ b for a, b in zip(reconstructed, columns[j])]
            assert tuple(reconstructed) == summary_step(state, digit, even)
            cases += 1
    return cases


def verify_local_coefficients():
    cases = 0
    for (u, v, w), upstream in itertools.product(itertools.product(range(2), repeat=3), range(4)):
        c, d = driver(upstream)
        values = {}
        for a, b in itertools.product(range(2), repeat=2):
            current = (a ^ u) + 2 * (b ^ (v & a) ^ w ^ u ^ (u & v))
            # Invert only the just-applied arithmetic digit permutation.
            previous = ((-current) % 4 if upstream == 0 else (current - 1) % 4
                        if upstream == 1 else 3 - current)
            ce, de = driver(current)
            co, do = driver(previous)
            values[a, b] = ce ^ co, de ^ do, ce & do
        coefficients = []
        for component in range(3):
            zero = values[0, 0][component]
            coefficients.append((zero, values[1, 0][component] ^ zero,
                                 values[0, 1][component] ^ zero,
                                 values[0, 0][component] ^ values[1, 0][component]
                                 ^ values[0, 1][component] ^ values[1, 1][component]))
        g, f, e = coefficients
        assert g[1:] == (c & (v ^ (upstream >> 1)), c, 0)
        assert f == (c ^ (d & u), d, 0, 0)
        assert e[3] == 1 ^ c
        cases += 1
    return cases


def verify_actual_column_annotation(rows):
    """Test column-action closure using only the saved 32-by-3 orbit.

    Equal complete input annotations, length, phase, and entering digit
    do not determine the output annotation, even on these actual words.
    """
    words = [[rows[t % 32][j] for t in range(1, 33)] for j in range(3)]
    assert words[0] == [1, 2, 3, 0] * 8
    assert words[1] == [1, 2, 1, 3, 0, 3, 0, 0] * 4
    for j in (0, 1):
        current, output = 0, []
        for upstream in words[j]:
            current = controlled_digit(upstream, current)
            output.append(current)
        assert output == words[j + 1]
    blocks = [word_block(word) for word in words]
    assert blocks[0] == blocks[1] == IDENTITY_BLOCK
    assert blocks[2] != IDENTITY_BLOCK
    zero_images = [apply_block(block) for block in blocks]
    assert zero_images == [(0,) * 9, (0,) * 9, (0, 0, 1, 0, 0, 0, 0, 0, 0)]
    return {"fine_times": [1, 32], "words_by_actual_column": words,
            "common_input_length": 32, "common_entering_physical_digit": 0,
            "common_input_complete_action": IDENTITY_BLOCK,
            "output_complete_actions": blocks[1:],
            "output_zero_images": zero_images[1:],
            "actual_zero_ancestry": True,
            "homogeneous_annotation_update_refuted": True,
            "column_dependent_or_richer_profiles_refuted": False}


def verify():
    here = Path(__file__).resolve()
    rows = json.loads(here.with_name("p3-autonomous-profile-bound.json").read_text())[
        "verification"]["known_three_digit_zero_orbit"]
    actual = [rows[t][1] for t in range(1, 9)]
    assert actual == [1, 2, 1, 3, 0, 3, 0, 0]
    assert all(rows[t % 32][1] == actual[(t - 1) % 8] for t in range(1, 33))
    periods = [[0, 2], [2, 0], [0, 0, 0, 2], [0, 1, 1, 2], actual]
    records = []
    probe_cases = 0
    for word in periods:
        result = summarize(word)
        assert result["quarter_rotation"]
        central = result["central_four_period_increment"]
        for first in range(4):
            for second in itertools.product(range(2), repeat=3):
                ending, carry, energies, _ = direct_four_periods(word, first, second)
                assert ending == first
                assert carry == (*second[:2], second[2] ^ central)
                assert sum(energies) % 2 == result["E_four_period_trace"]
                probe_cases += 1
        records.append({"digits": word, "summary": result,
                        "actual_zero_ancestry": word == actual})
    actual_result = records[-1]["summary"]
    assert {key: actual_result[key] for key in
            ("g_a", "g_b", "f_0", "f_a", "H_ab", "E_four_period_trace",
             "central_four_period_increment")} == {
        "g_a": 1, "g_b": 1, "f_0": 0, "f_a": 1, "H_ab": 1,
        "E_four_period_trace": 1, "central_four_period_increment": 1}
    _, actual_carry, energies, actual_trace = direct_four_periods(actual)
    assert actual_trace == [rows[t % 32][2] for t in range(1, 33)]
    assert actual_carry == (0, 0, 1)
    fourth = json.loads(here.with_name("p3-b-two-channel-block.json").read_text())[
        "verification"]["actual_same_phase_causal_Q_slaving_failure"]
    assert fourth["itinerary_B_zero_first4_digits"] == [0, 0, 0, 2]
    assert actual_carry[2] * 2 == fourth["itinerary_B_zero_first4_digits"][3]
    # A generic driver control, not an actual seed-period claim.
    independent_parities = records[3]["summary"]
    assert independent_parities["g_b"] == 0 and independent_parities["f_a"] == 1
    for invalid in ([], [0], [0, 4]):
        try:
            summarize(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid supplied period accepted")
    return {"formal_four_cycle_cases": verify_formal_four_cycle(),
            "complete_local_coefficient_contexts": verify_local_coefficients(),
            "affine_update_cases": verify_affine_updates(),
            "affine_block_contract": verify_blocks(actual),
            "actual_column_annotation_nonclosure": verify_actual_column_annotation(rows),
            "supplied_period_initial_state_controls": probe_cases,
            "supplied_periods": records,
            "actual_period8_to_32": {"even_upstream_digits": actual[1::2],
                "zero_count_parity": 1, "second_final_carry": actual_carry,
                "E_even_from_independent_definition": energies,
                "one_period_upstream_visits": 8,
                "direct_control_fine_positions": 32,
                "saved_fourth_digit": fourth},
            "generic_equal_parities_not_forced": {
                "driver": [0, 1, 1, 2], "g_b": 0, "f_a": 1,
                "actual_zero_ancestry_asserted": False}}


def main():
    here = Path(__file__).resolve()
    root = here.parents[2]
    sources = [here, root / "docs/rule30/RESULTS-p3-four-period-central-carry.md",
               here.with_name("p3-autonomous-profile-bound.json"),
               here.with_name("p3-b-two-channel-block.json")]
    result = {"schema": "rule30.p3-four-period-central-carry.v1",
              "verification": verify(),
              "all_length_scope": "An even supplied upstream period with a four-cycle next-digit monodromy; its full four-period central carry is computed from one upstream period.",
              "actual_diagonal_algorithm_proved": False,
              "source_sha256": {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in sources}}
    here.with_name("p3-four-period-central-carry.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "formal_cases": 32768,
                      "affine_update_cases": 4096, "supplied_period_controls": 160,
                      "actual_central_increment": 1}))


if __name__ == "__main__":
    main()
