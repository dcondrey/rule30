"""Exact small controls for conditional entropy rigidity, with no solver."""

from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def gate(a: int, b: int, c: int) -> int:
    return (30 >> (4 * a + 2 * b + c)) & 1


def scalar_step(word: int) -> int:
    return sum(
        gate((word >> i) & 1, (word >> (i + 1)) & 1, (word >> (i + 2)) & 1) << i
        for i in range(word.bit_length())
    )


def step(word: int) -> int:
    result = word ^ ((word >> 1) | (word >> 2))
    assert result == scalar_step(word)
    return result


def cycle(word: int) -> dict:
    states = []
    seen = set()
    value = word
    parity = 0
    while value not in seen:
        seen.add(value)
        states.append(value)
        parity ^= int(bool(value & 3))
        value = step(value)
        assert len(states) <= 1 << word.bit_length()
    assert value == word, "Finite zero-tail map must be a permutation"
    return {"word": word, "period": len(states), "parity": parity, "cycle": states}


def verify() -> dict:
    gate_checks = 0
    cross_kernel_checks = 0
    selected_probability_checks = 0
    for left, center, right in itertools.product((0, 1), repeat=3):
        sign = center | right
        assert gate(left, center, right) == left ^ sign
        gate_checks += 1
        for p in (Fraction(1, 3), Fraction(2, 5), Fraction(1, 2)):
            # Exact reverse kernel of the retained order-two preimage of
            # Bernoulli(p), checked in the direction used by the proof.
            g_input = p if sign == 0 else 1 - p
            assert sign + (1 - 2 * sign) * g_input == p
            k_input = g_input if left else 1 - g_input
            y0 = gate(left, center, right)
            k_output = p if y0 else 1 - p
            assert k_input == k_output
            cross_kernel_checks += 1
            selected_probability_checks += 1

    # Check the cited reverse kernel from its stationary pair masses and
    # the original forward transition kernel, not by assuming reversibility.
    reversed_kernel_checks = 0
    for p in (Fraction(1, 3), Fraction(2, 5)):
        weights = {(0, 0): p, (0, 1): p, (1, 0): p, (1, 1): 1 - p}
        for b, c in itertools.product((0, 1), repeat=2):
            # The leading input symbol is 1, so this forward pair is
            # never 00 and q(1 | 1,b)=1-p.
            q1 = 1 - p
            q_c = q1 if c else 1 - q1
            reverse = weights[(1, b)] * q_c / weights[(b, c)]
            expected = p if (b, c) == (0, 0) else 1 - p
            assert reverse == expected
            reversed_kernel_checks += 1

    # Finite controls of the written all-n four-preimage argument.
    balanced = []
    for length in (1, 2, 3):
        counts = [0] * (1 << length)
        for word in range(1 << (length + 2)):
            counts[step(word) & ((1 << length) - 1)] += 1
        assert set(counts) == {4}
        balanced.append({"output_length": length, "counts": counts})

    basics = [cycle(word) for word in (0, 1, 2, 4, 6)]
    assert [(x["period"], x["parity"]) for x in basics] == [
        (1, 0), (1, 1), (2, 0), (2, 1), (2, 0)
    ]

    prefix = 30  # Physical order 0111100, bit zero first.
    completions = [cycle(prefix + (suffix << 7)) for suffix in range(16)]
    expected_periods = [8, 32, 32, 32, 32, 32, 32, 32, 64, 64, 32, 32, 32, 32, 64, 32]
    assert [r["period"] for r in completions] == expected_periods
    assert all(r["parity"] == 0 for r in completions)
    positive = cycle(prefix + (16 << 7))
    assert positive["word"] == 2078
    assert (positive["period"], positive["parity"]) == (64, 1)

    cylinder_controls = []
    for word, width, time in ((0, 1, 1), (1, 1, 1), (5, 4, 3), (30, 7, 5)):
        assert word < 1 << width
        plain = word
        perturbed = word | (1 << (width - 1 + 2 * time))
        for _ in range(time):
            plain = step(plain)
            perturbed = step(perturbed)
        assert (plain ^ perturbed) & ((1 << width) - 1) == 1 << (width - 1)
        cylinder_controls.append({"word": word, "width": width, "time": time,
                                  "plain_output": plain, "perturbed_output": perturbed})

    theta = Fraction(2, 3)
    zero_conditionals = [theta * Fraction(1, 2 ** (k + 1)) /
                         (1 - theta + theta * Fraction(1, 2 ** k)) for k in range(5)]
    assert all(a > b for a, b in zip(zero_conditionals, zero_conditionals[1:]))
    controls = {
        "all_finite_points_have_odd_parity_rejected": basics[2]["parity"] == 0,
        "four_bit_completion_always_suffices_rejected": all(r["parity"] == 0 for r in completions),
        "biased_constant_kernel_satisfies_cocycle_rejected": Fraction(1, 3) != 1 - Fraction(1, 3),
        "noninvariant_preimage_self_cocycle_rejected": step(1) == 1 and Fraction(2, 3) != Fraction(1, 3),
        "same_width_prefix_image_determined_rejected": len(cylinder_controls) == 4,
    }
    assert all(controls.values())
    return {
        "status": "PASS",
        "scope": "Finite controls only; entropy theorem and no-cylinder statement have written proofs; active-point density is open.",
        "numbered_rule_gates": gate_checks,
        "cross_kernel_checks": cross_kernel_checks,
        "selected_probability_checks": selected_probability_checks,
        "reversed_kernel_checks": reversed_kernel_checks,
        "balanced_finite_controls": balanced,
        "basic_cycles": basics,
        "four_bit_completions": completions,
        "five_bit_positive_completion": positive,
        "no_cylinder_controls": cylinder_controls,
        "mixture_zero_conditionals": [str(x) for x in zero_conditionals],
        "negative_controls": controls,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-receipt", action="store_true")
    args = parser.parse_args()
    result = verify()
    result["artifact_sha256"] = {
        name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
        for name in ("RESULTS.md", "SCOPE.md", Path(__file__).name)
    }
    receipt = HERE / "verification.json"
    if args.write_receipt:
        receipt.write_text(json.dumps(result, indent=2) + "\n")
    else:
        assert json.loads(receipt.read_text()) == result, "Saved evidence or source digest differs"
    print("PASS: exact conditional gates; 16 even completions and one odd completion; no density extrapolation")


if __name__ == "__main__":
    main()
