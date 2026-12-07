"""Finite controls for the written periodic-exterior return theorem."""

import argparse
import hashlib
import json
from collections import deque
from pathlib import Path


HERE = Path(__file__).resolve().parent
REPORT = "RESULTS-PERIODIC-TAIL-RETURNS.md"
SECTIONS = {"A": ("A", "C"), "B": ("A", "C"), "C": ("B", "C")}
PAIR = {(0, 0): "A", (0, 1): "B", (1, 0): "C", (1, 1): "C"}


def gate(a, b, c):
    return (30 >> (4 * a + 2 * b + c)) & 1


def periodic_step(period):
    size = len(period)
    return tuple(gate(period[i], period[(i + 1) % size], period[(i + 2) % size])
                 for i in range(size))


def tail_step(prefix, period):
    exterior = prefix + tuple(period[i % len(period)] for i in range(2))
    prefix = tuple(gate(*exterior[i:i + 3]) for i in range(len(prefix)))
    return prefix, periodic_step(period)


def least_period(period, iterate):
    initial, current, count = period, period, 0
    while True:
        for _ in range(iterate):
            current = periodic_step(current)
        count += 1
        if current == initial:
            return count
        assert count <= 1 << len(period)


def boundary_word(period, steps):
    current, word = period, []
    for _ in range(steps):
        word.append(PAIR[current[0], current[1 % len(current)]])
        current = periodic_step(current)
    assert current == period
    return tuple(word)


def mealy(state, value, width):
    result = 0
    for index in range(width):
        bit = (value >> index) & 1
        result |= (bit ^ (state != "A")) << index
        state = SECTIONS[state][bit]
    return result


def word_action(word, value, width):
    for state in word:
        value = mealy(state, value, width)
    return value


def integer_action(word, value):
    for state in word:
        old_bit = value & 1
        value ^= (value << 1) | (value << 2)
        if state != "A":
            value ^= 1
        if state == "C":
            value ^= 2 * (1 - old_bit)
    return value


def section(word, prefix, length):
    result = 0
    for index in range(length):
        bit = (prefix >> index) & 1
        states = []
        for state in word:
            states.append(SECTIONS[state][bit])
            bit ^= state != "A"
        result |= bit << index
        word = tuple(states)
    return result, word


def literal_action(period, extension, steps, width, value):
    past = tuple((value >> j) & 1 for j in reversed(range(width)))
    tail = tuple(period[j % len(period)] for j in range(2 * steps + len(period)))
    row = past + extension + tail
    for _ in range(steps):
        row = tuple(gate(*row[j:j + 3]) for j in range(len(row) - 2))
    assert row[width:] == extension + period
    return sum(row[width - j - 1] << j for j in range(width))


def orbit(permutations):
    seen, pending = {0}, deque([0])
    while pending:
        value = pending.popleft()
        for permutation in permutations:
            image = permutation[value]
            if image not in seen:
                seen.add(image)
                pending.append(image)
    return seen


def finite_orbit_period(word, prefix, length, bound):
    image = prefix
    for count in range(1, bound + 1):
        image = word_action(word, image, length)
        if image == prefix:
            return count
    raise AssertionError("Expected divisor of the proved return bound")


def check_construction(period, iterate, level, island=None, cutoff=0):
    q = least_period(period, iterate)
    word = boundary_word(period, iterate * q)
    if island is None:
        value, exponent = 1, level - 1
    else:
        value = sum(bit << j for j, bit in enumerate(reversed(island)))
        assert value > 0
        exponent = level + cutoff + len(island) - 1
    multiplier = 1 << exponent
    power_word = word * multiplier
    image = integer_action(power_word, value)
    highest = value.bit_length() - 1 + 2 * len(power_word)
    assert image.bit_length() - 1 == highest
    assert image == literal_action(period, (), len(power_word), highest + 1, value)
    difference = image ^ value
    depth = (difference & -difference).bit_length() - 1
    assert exponent <= depth <= highest
    permutations, witnesses, comparisons = [], [], 0
    for j in range(level):
        length = depth - j
        prefix = value & ((1 << length) - 1)
        p = finite_orbit_period(word, prefix, length, multiplier)
        assert multiplier % p == 0
        output, generator = section(word * p, prefix, length)
        assert output == prefix
        parent = (value >> length) & ((1 << j) - 1)
        for child in (0, 1):
            assert word_action(generator * (multiplier // p),
                               parent | (child << j), j + 1) == (
                                   parent | ((child ^ 1) << j))
        extension = tuple((prefix >> k) & 1 for k in reversed(range(length)))
        if island is not None:
            padding = length - len(island)
            assert padding >= cutoff
            assert extension == (0,) * padding + island
        current_extension, current_period = extension, period
        for count in range(1, q * p + 1):
            for _ in range(iterate):
                current_extension, current_period = tail_step(current_extension, current_period)
            returned = (current_extension, current_period) == (extension, period)
            assert returned == (count == q * p)
        permutation = []
        for item in range(1 << level):
            expected = literal_action(period, extension, iterate * q * p, level, item)
            assert word_action(generator, item, level) == expected
            permutation.append(expected)
            comparisons += 1
        assert len(set(permutation)) == 1 << level
        permutations.append(permutation)
        witnesses.append({"extension": "".join(map(str, extension)),
                          "extension_length": length, "least_Gp_period": q * p,
                          "parent_depth": j, "power_of_return": multiplier // p})
    reached = orbit(permutations)
    assert len(reached) == 1 << level
    return {"periodic_exterior": "".join(map(str, period)), "iterate": iterate,
            "least_boundary_Gp_period": q, "boundary_word_composition": "".join(reversed(word)),
            "target_level": level, "island": island, "padding_cutoff": cutoff,
            "multiplier": multiplier, "first_changed_depth": depth,
            "witnesses": witnesses, "orbit_size": len(reached),
            "literal_return_comparisons": comparisons}


def portrait_action(portrait, value, width):
    result, vertex = 0, 1
    for index in range(width):
        bit = (value >> index) & 1
        flip = (portrait >> (vertex - 1)) & 1 if vertex < 8 else 0
        result |= (bit ^ flip) << index
        vertex = 2 * vertex + bit
    return result


def portrait_power(portrait, value, width, power):
    for _ in range(power):
        value = portrait_action(portrait, value, width)
    return value


def check_generic_lemma():
    hypotheses = 0
    for portrait in range(128):
        for level in range(1, 4):
            multiplier = 1 << (level - 1)
            if all(portrait_power(portrait, value, 3, multiplier) == value
                   for value in range(8)):
                continue
            hypotheses += 1
            permutations = []
            for length in range(4):
                for prefix in range(1 << length):
                    p = 1
                    while portrait_power(portrait, prefix, length, p) != prefix:
                        p += 1
                        assert p <= 1 << length
                    permutation = []
                    for value in range(1 << level):
                        out = portrait_power(portrait, prefix | (value << length),
                                             length + level, p)
                        assert out & ((1 << length) - 1) == prefix
                        permutation.append(out >> length)
                    permutations.append(permutation)
            assert len(orbit(permutations)) == 1 << level
    assert hypotheses == 227
    root_flip = [portrait_action(1, value, 2) for value in range(4)]
    assert len(orbit([root_flip])) == 2
    return {"depth_three_automorphisms": 128, "nonvacuous_hypotheses": hypotheses,
            "target_levels": [1, 2, 3], "root_flip_level_two_orbit": 2,
            "scope": "Finite controls; the report proves the arbitrary-depth lemma."}


def alternating_odometer(value, width, parity):
    carry = 1
    for index in range(parity, width, 2):
        if carry:
            bit = (value >> index) & 1
            value ^= 1 << index
            carry = bit
    return value


def check_parity_control():
    comparisons = 0
    for length in range(7):
        p = 1 << ((length + 1) // 2)
        for prefix in range(1 << length):
            current = prefix
            for count in range(1, p + 1):
                current = alternating_odometer(current, length, 0)
                assert (current == prefix) == (count == p)
            for width in range(1, 6):
                for value in range(1 << width):
                    out = prefix | (value << length)
                    for _ in range(p):
                        out = alternating_odometer(out, length + width, 0)
                    assert out & ((1 << length) - 1) == prefix
                    assert out >> length == alternating_odometer(value, width, length % 2)
                    comparisons += 1
    levels = []
    for width in range(1, 9):
        even = [alternating_odometer(value, width, 0) for value in range(1 << width)]
        odd = [alternating_odometer(value, width, 1) for value in range(1 << width)]
        sizes = [len(orbit([even])), len(orbit([odd])), len(orbit([even, odd]))]
        assert sizes == [1 << ((width + 1) // 2), 1 << (width // 2), 1 << width]
        levels.append({"level": width, "even_return_orbit": sizes[0],
                       "odd_return_orbit": sizes[1], "joint_orbit": sizes[2]})
    return {"return_section_comparisons": comparisons, "levels": levels,
            "scope": "Abstract automorphism countercontrol, not a Rule 30 counterexample."}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for bit in (0, 1):
        for a in (0, 1):
            for b in (0, 1):
                state = PAIR[a, b]
                assert gate(bit, a, b) == bit ^ (state != "A")
                assert SECTIONS[state][bit] == PAIR[bit, a]
    background = (0, 0, 1, 1, 1)
    assert least_period(background, 1) == 5
    assert least_period((0, 1), 1) == 2
    cases = [check_construction(period, iterate, level)
             for period, iterate, maximum in (((0,), 1, 5), ((0,), 4, 4),
                                               ((0, 1), 1, 4), (background, 1, 5),
                                               (background, 2, 4), (background, 5, 4))
             for level in range(1, maximum + 1)]
    islands = [check_construction(period, iterate, level, island, cutoff)
               for period, iterate, island, cutoff, maximum in
               ((background, 1, (1,), 1, 3), ((0, 1), 2, (1, 1), 1, 3),
                ((0,), 3, (0, 1), 0, 3))
               for level in range(1, maximum + 1)]
    generic = check_generic_lemma()
    parity = check_parity_control()
    receipt = {
        "status": "passed",
        "scope": {"proof": "Written all-level return-section and Rule 30 periodic-exterior theorems.",
                  "finite_controls": "Explicit numbered-rule cones, least returns, fixed-parent witnesses and finite orbit closure for the listed backgrounds, iterates, islands and levels; all 128 depth-three binary automorphisms; alternating-bit odometers.",
                  "not_certified": "Admissible extensions or a common conditional law in a prescribed support; a uniform finite family over all levels; a polynomial work bound; P1, P2 or P3."},
        "periodic_tail_cases": cases,
        "island_cutoff_cases": islands,
        "generic_automorphism_controls": generic,
        "parity_restriction_control": parity,
        "sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                   for name in (REPORT, Path(__file__).name)},
    }
    if args.write:
        (HERE / "periodic_tail_returns_verification.json").write_text(
            json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": "passed", "periodic_tail_cases": len(cases),
                      "island_cutoff_cases": len(islands),
                      "numbered_return_comparisons": sum(c["literal_return_comparisons"]
                                                        for c in cases + islands),
                      "generic_hypotheses": generic["nonvacuous_hypotheses"],
                      "parity_return_comparisons": parity["return_section_comparisons"]}))


if __name__ == "__main__":
    main()
