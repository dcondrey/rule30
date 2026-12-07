"""Uniform low-prefix H synchronization from a supplied alternating guard.

The query certificate reads only the supplied guard and one marked driver.
Finite controls validate the all-length local induction in the report;
they do not enumerate the2^w possible prefixes as an evaluation algorithm.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path


def H(value: int) -> int:
    return (value >> 2) ^ ((value >> 1) | value)


def scalar_H(value: int) -> int:
    answer = 0
    for bit in range(value.bit_length()):
        a, b, c = ((value >> (bit + offset)) & 1 for offset in range(3))
        answer |= (c ^ (a | b)) << bit
    return answer


ROOT_FLIP = (0, 1, 1)
NEXT_STATE = ((0, 2), (0, 2), (1, 2))


def raw_generator(state: int, value: int, precision: int) -> int:
    """Original binary A,B,C, independent of the integer H formula."""
    output = 0
    for bit in range(precision):
        digit = (value >> bit) & 1
        output |= (digit ^ ROOT_FLIP[state]) << bit
        state = NEXT_STATE[state][digit]
    return output


def compile_tail_action(bits, first_tail_bit: int) -> tuple[dict, dict]:
    """Return a power descriptor; evaluating that power is NOT done for free."""
    stats = certify_guard(bits)
    if first_tail_bit not in (0, 1):
        raise ValueError("the first supplied tail bit must be Boolean")
    width = stats["width"]
    generator = "B" if first_tail_bit == (width & 1) else "C"
    stats["extra_tail_bits_read"] = 1
    return {"original_binary_generator": generator, "exponent": width,
            "input_tail_starts_at_bit": 2 * width,
            "power_evaluation_cost_retained": True}, stats


def certify_guard(bits) -> dict:
    """bits are supplied in increasing order: original positions w..2w-1."""
    width = len(bits)
    if width < 1:
        raise ValueError("a positive uncertain-prefix width is required")
    for offset, bit in enumerate(bits):
        if bit not in (0, 1) or bit != (1 ^ (offset & 1)):
            raise ValueError("the complete alternating1 guard does not hold")
    return {"width": width, "erasure_steps": width,
            "guard_bits_read": width, "lower_prefixes_enumerated": 0}


def marked_after_erasure(bits, last_driver: int) -> tuple[int, dict]:
    """One extra supplied bit at original position2w determines final bit0."""
    stats = certify_guard(bits)
    if last_driver not in (0, 1):
        raise ValueError("the extra supplied driver must be Boolean")
    stats["extra_marked_driver_bits"] = 1
    return last_driver ^ (stats["width"] & 1), stats


def marked_low_digit(bits, first_tail_bit: int, second_tail_bit: int) -> tuple[tuple[int, int], dict]:
    """Both marked output bits, with no remaining generator-power evaluation."""
    stats = certify_guard(bits)
    if first_tail_bit not in (0, 1) or second_tail_bit not in (0, 1):
        raise ValueError("the two supplied tail bits must be Boolean")
    parity = stats["width"] & 1
    next_bit = (stats["width"] >> 1) & 1
    low = first_tail_bit ^ parity
    high = second_tail_bit ^ parity ^ (next_bit & (1 ^ first_tail_bit ^ parity))
    stats["extra_marked_driver_bits"] = 2
    stats["generator_power_steps"] = 0
    return (low, high), stats


def verify() -> dict:
    # Complete local controls behind the moving one barrier and its reference.
    local = 0
    for old_lower, common_next in itertools.product((0, 1), repeat=2):
        assert common_next ^ (1 | old_lower) == 1 ^ common_next
        local += 1
    for phase in (0, 1):
        assert phase ^ ((1 ^ phase) | phase) == 1 ^ phase
        local += 1
    for low, middle in itertools.product((0, 1), repeat=2):
        assert ((0 ^ (middle | low)) ^ (1 ^ (middle | low))) == 1
        local += 1
    reset_table = []
    for initial in range(3):
        for digit in range(4):
            state = initial
            for offset in range(2):
                state = NEXT_STATE[state][(digit >> offset) & 1]
            assert state == (0, 1, 2, 2)[digit]
            reset_table.append({"initial_state": initial, "two_bit_digit": digit,
                                "section_state": state})
    assert ROOT_FLIP[1] == ROOT_FLIP[2] and NEXT_STATE[1][1] == NEXT_STATE[2][1]

    low_digit_checks = 0
    for residue in range(4):
        for digit in range(4):
            assert raw_generator(1, digit, 2) == (digit + 1) % 4
            assert raw_generator(2, digit, 2) == 3 - digit
            a, b = digit & 1, (digit >> 1) & 1
            parity, next_bit = residue & 1, (residue >> 1) & 1
            expected = (a ^ parity) | ((b ^ parity ^ (next_bit & (1 ^ a ^ parity))) << 1)
            state = 1 if a == parity else 2
            actual = digit
            for _ in range(residue):
                actual = raw_generator(state, actual, 2)
            assert actual == expected
            low_digit_checks += 1

    controls = []
    whole_outputs = 0
    for width in (1, 2, 3, 5, 8):
        guard = [1 ^ (offset & 1) for offset in range(width)]
        guard_word = sum(bit << (width + offset) for offset, bit in enumerate(guard))
        lower_inputs = sorted({0, 1, (1 << width) - 1, 1 << (width - 1),
                               sum(1 << j for j in range(0, width, 2))})
        for last_driver, tail in itertools.product((0, 1), (0, 5)):
            upper = guard_word | (last_driver << (2 * width)) | (tail << (2 * width + 1))
            baseline = upper
            for _ in range(width):
                assert H(baseline) == scalar_H(baseline)
                baseline = H(baseline)
            predicted, stats = marked_after_erasure(guard, last_driver)
            assert baseline & 1 == predicted
            q = last_driver | (tail << 1)
            precision = max(1, q.bit_length()) + 2 * width + 3
            alternating = q
            for step in range(width):
                state = 1 if ((step + width) & 1) == 0 else 2
                alternating = raw_generator(state, alternating, precision)
            descriptor, _ = compile_tail_action(guard, last_driver)
            state = 1 if descriptor["original_binary_generator"] == "B" else 2
            homogeneous = q
            for _ in range(width):
                homogeneous = raw_generator(state, homogeneous, precision)
            assert alternating == homogeneous == baseline
            digit, digit_stats = marked_low_digit(guard, q & 1, (q >> 1) & 1)
            assert digit == (baseline & 1, (baseline >> 1) & 1)
            assert digit_stats["generator_power_steps"] == 0
            for lower in lower_inputs:
                value = upper | lower
                for time in range(width):
                    # All chronological barrier bits are checked on the true
                    # trajectory of this directed input, without a completion.
                    assert (value >> (width - time)) & 1 == 1
                    assert H(value) == scalar_H(value)
                    value = H(value)
                assert value == baseline
                whole_outputs += 1
            controls.append({"width": width, "last_driver": last_driver,
                             "common_high_tail": tail, "directed_lower_inputs": lower_inputs,
                             "common_complete_output": baseline,
                             "tail_action_descriptor": descriptor,
                             "closed_low_digit": list(digit),
                             "marked_bit": predicted, **stats})

    # A joint reset can synchronize two bits at once; the serial one-bit clock
    # is not an exact minimum-time algorithm for arbitrary supplied contexts.
    joint = []
    for tail in (0, 1, 5):
        upper = 8 | (tail << 5)  # common positions2,3,4 are0,1,0.
        outputs = []
        for lower in range(4):
            outputs.append(H(H(upper | lower)))
        assert len(set(outputs)) == 1
        assert outputs[0] & 3 == 2 * (tail & 1)
        joint.append({"common_tail_above4": tail, "four_low_prefix_outputs": outputs})
    assert joint[0]["four_low_prefix_outputs"] == [12] * 4
    # Complete algebraic local reset: after one step the two uncertain bits
    # have values(1+a,a ORb); their OR is1 for every independent(a,b).
    for a, b in itertools.product((0, 1), repeat=2):
        assert ((1 ^ a) | (a | b)) == 1

    negative = 0
    for bits in ([0], [1, 1], [1, 0, 0], [1, 0, 2]):
        try:
            certify_guard(bits)
        except ValueError:
            negative += 1
        else:
            raise AssertionError("corrupted guard was accepted")
    assert negative == 4
    root = Path(__file__).resolve().parents[2]
    paths = [Path(__file__).resolve(),
             root / "docs/rule30/RESULTS-p3-actual-norm-block-pruning.md"]
    return {"status": "PASS",
            "scope": "All-length sufficient uniform-prefix erasure and marked-readout certificate; no general minimum-time or P3 algorithm",
            "local_induction_controls": local,
            "complete_two_bit_section_controls": reset_table,
            "complete_low_digit_power_residue_cases": low_digit_checks,
            "directed_complete_output_controls": whole_outputs,
            "guarded_prefix_controls": controls,
            "joint_reset_controls": joint,
            "corrupted_guards_rejected": negative,
            "source_sha256": {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
                               for path in paths}}


if __name__ == "__main__":
    result = verify()
    output = Path(__file__).with_name("p3-prefix-synchronization.json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "output": str(output),
                      "directed_complete_output_controls": result["directed_complete_output_controls"],
                      "corrupted_guards_rejected": result["corrupted_guards_rejected"]}))
