"""Literal finite controls for continuous characteristic invariants."""

import hashlib
import json
import math
from collections import deque
from pathlib import Path


HERE = Path(__file__).resolve().parent
SECTIONS = {"A": ("A", "C"), "B": ("A", "C"), "C": ("B", "C")}
PAIR_STATE = {(0, 0): "A", (0, 1): "B", (1, 0): "C", (1, 1): "C"}
CASES = (((1,), 1, 3), ((1, 1), 2, 2),
         ((1, 0, 1), 3, 1), ((0, 1, 1), 4, 2))
ITERATES = (1, 2, 3, 4, 5, 8)
MAX_WIDTH = 3


def numbered_step(row):
    padded = row + (0, 0)
    return tuple((30 >> (4 * padded[i] + 2 * padded[i + 1]
                         + padded[i + 2])) & 1 for i in range(len(row)))


def advance(row, steps):
    for _ in range(steps):
        row = numbered_step(row)
    return row


def return_cycle(tail, p):
    row, history = tail, []
    for _ in range(1 << len(tail)):
        for _ in range(p):
            history.append(row)
            row = numbered_step(row)
        if row == tail:
            return tuple(history)
    raise AssertionError("The triangular finite permutation did not return")


def mealy(state, word):
    output = []
    for bit in word:
        output.append(bit ^ (state != "A"))
        state = SECTIONS[state][bit]
    return tuple(output)


def return_action(history, prefix):
    word = tuple(reversed(prefix))
    for tail in history:
        pair = (tail + (0, 0))[:2]
        word = mealy(PAIR_STATE[pair], word)
    return tuple(reversed(word))


def integer_action(history, value):
    for tail in history:
        value ^= (value << 1) | (value << 2)
        state = PAIR_STATE[(tail + (0, 0))[:2]]
        if state == "B":
            value ^= 1
        elif state == "C":
            value = (value & ~3) | ((value - 1) & 3)
    return value


def valuation(value):
    assert value > 0
    return (value & -value).bit_length() - 1


def word(value, width):
    return tuple((value >> j) & 1 for j in reversed(range(width)))


def packed(bits):
    value = 0
    for bit in bits:
        value = 2 * value + bit
    return value


def orbit_distances(generators, width):
    distances, queue = {0: 0}, deque([0])
    while queue:
        value = queue.popleft()
        for generator in generators:
            image = generator[value]
            if image not in distances:
                distances[image] = distances[value] + 1
                queue.append(image)
    assert len(distances) == 1 << width
    assert max(distances.values()) <= (1 << width) - 1
    return max(distances.values())


def check_island(island, p, cutoff):
    base_history = return_cycle(island, p)
    q = len(base_history) // p
    witnesses = []
    paddings = set()
    for depth in range(MAX_WIDTH):
        for k in range(9):
            image = 0
            for _ in range(1 << k):
                image = integer_action(base_history, image)
            d = valuation(image)
            assert d >= k
            if d >= depth + cutoff:
                break
        else:
            raise AssertionError("Selected finite control exceeded its bound")
        n = d - depth
        tail = (0,) * n + island
        history = return_cycle(tail, p)
        assert len(base_history) * (1 << k) % len(history) == 0
        exponent = len(base_history) * (1 << k) // len(history)
        for bit in (0, 1):
            prefix = (bit,) + (0,) * depth
            actual = advance(prefix + tail, len(history) * exponent)
            assert actual == (bit ^ 1,) + (0,) * depth + tail
        paddings.add(n)
        witnesses.append({"depth": depth, "k": k, "valuation": d,
                          "padding": n, "tail_H_period": len(history) // p,
                          "return_power": exponent})

    level_controls = []
    literal_evaluations = 0
    for width in range(1, MAX_WIDTH + 1):
        permutations = []
        for n in sorted(paddings):
            tail = (0,) * n + island
            history = return_cycle(tail, p)
            permutation = []
            for value in range(1 << width):
                prefix = word(value, width)
                actual = advance(prefix + tail, len(history))
                predicted = return_action(history, prefix)
                assert actual == predicted + tail
                permutation.append(packed(predicted))
                literal_evaluations += 1
            assert sorted(permutation) == list(range(1 << width))
            permutations.append(permutation)
        diameter_from_zero = orbit_distances(permutations, width)
        level_controls.append({"width": width, "orbit_size": 1 << width,
                               "max_directed_distance_from_zero": diameter_from_zero})
    return {"island": "".join(map(str, island)), "p": p, "cutoff": cutoff,
            "base_H_period": q, "paddings": sorted(paddings),
            "child_flip_witnesses": witnesses, "levels": level_controls,
            "literal_prefix_evaluations": literal_evaluations}


def check_anchor(p):
    required_power = p & -p
    for n in range(17):
        tail = (0,) * n + (1,)
        history = return_cycle(tail, 1)
        period = len(history)
        epsilon = sum(row[0] | (row[1] if len(row) > 1 else 0)
                      for row in history) % 2
        next_history = return_cycle((0,) + tail, 1)
        assert len(next_history) == period * (1 + epsilon)
        if period >= required_power and epsilon == 1:
            break
    else:
        raise AssertionError("Selected odd-return anchor exceeded its bound")
    h_history = return_cycle(tail, p)
    h_period = len(h_history) // p
    assert h_period == period // math.gcd(period, p)
    block_signs = []
    for j in range(h_period):
        block = h_history[p * j:p * (j + 1)]
        block_signs.append(sum(row[0] | (row[1] if len(row) > 1 else 0)
                               for row in block) % 2)
    assert sum(block_signs) % 2 == 1
    assert ((p // math.gcd(period, p)) * epsilon) % 2 == 1
    for bit in (0, 1):
        assert advance((bit,) + tail, p * h_period) == (bit ^ 1,) + tail
    return {"p": p, "padding": n, "G_period": period,
            "G_parity": epsilon, "H_period": h_period,
            "H_block_signs": block_signs, "total_sign_parity": 1}


def main():
    for bit in (0, 1):
        for a in (0, 1):
            for b in (0, 1):
                assert numbered_step((bit, a, b))[0] == (
                    bit ^ (PAIR_STATE[a, b] != "A"))
                assert SECTIONS[PAIR_STATE[a, b]][bit] == PAIR_STATE[bit, a]
    islands = [check_island(*case) for case in CASES]
    anchors = [check_anchor(p) for p in ITERATES]
    receipt = {
        "status": "passed",
        "scope": {
            "proved_in_source": "For every p, continuous G^p-invariants are constant and continuous signed iterate cocycles vanish. For every p,q, full-support F^p- and q-step-shift-invariant laws with continuous reverse kernels at their q phases are fair. A spatially stationary F^p-invariant law with a relatively continuous reverse kernel and one nonzero finite row in its support is also fair, without an assumed full support.",
            "finite_controls": "Literal numbered Rule 30 return identities, bit reversal, Mealy actions, finite connected return graphs, and selected odd-return anchors.",
            "not_inferred_from_controls": "Recurrence of permutations, the continuity limit, the infinite-measure classifications, or relative-support block transport.",
            "not_claimed": "G transitivity, basin density, spatial stationarity or kernel regularity of actual singleton limits, P1 or P2.",
        },
        "island_cutoff_cases": islands,
        "odd_return_anchors": anchors,
        "sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                   for name in ("RESULTS-CONTINUOUS-INVARIANTS.md",
                                "verify_continuous_invariants.py")},
    }
    (HERE / "continuous_invariants_verification.json").write_text(
        json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": "passed", "island_cases": len(islands),
                      "max_prefix_width": MAX_WIDTH,
                      "literal_prefix_evaluations": sum(
                          case["literal_prefix_evaluations"] for case in islands),
                      "odd_return_iterates": list(ITERATES)}))


if __name__ == "__main__":
    main()
