"""Independent finite controls for common-vertex return-group transport."""

import hashlib
import json
from collections import deque
from fractions import Fraction
from pathlib import Path


HERE = Path(__file__).resolve().parent
SECTIONS = {"A": ("A", "C"), "B": ("A", "C"), "C": ("B", "C")}


def mealy(state, value, width):
    out = 0
    for j in range(width):
        bit = (value >> j) & 1
        out |= (bit ^ (state != "A")) << j
        state = SECTIONS[state][bit]
    return out


def step(row, rule, left):
    right = max(row, default=0)
    return {
        i for i in range(left, right + 1)
        if (rule >> (4 * int(i in row) + 2 * int(i + 1 in row)
                     + int(i + 2 in row))) & 1
    }


def return_permutation(tail, steps, width, rule=30):
    original = set(tail)
    row = original
    for _ in range(steps):
        row = step(row, rule, 0)
    assert row == original
    out = []
    for value in range(1 << width):
        row = original | {-j - 1 for j in range(width) if (value >> j) & 1}
        for _ in range(steps):
            row = step(row, rule, -width)
        assert {i for i in row if i >= 0} == original
        out.append(sum(int(-j - 1 in row) << j for j in range(width)))
    assert len(set(out)) == len(out)
    return out


def compose(a, b):
    return [a[b[x]] for x in range(len(a))]


def inverse(p):
    out = [0] * len(p)
    for x, y in enumerate(p):
        out[y] = x
    return out


def orbit(generators, initial=0):
    seen = {initial}
    pending = deque([initial])
    while pending:
        x = pending.popleft()
        for p in generators:
            y = p[x]
            if y not in seen:
                seen.add(y)
                pending.append(y)
    return seen


PAIR_EDGES = [("A", 0, "B0"), ("B0", 0, "A"),
              ("A", 1, "B1"), ("B1", 1, "A")]
PAIR_REVERSE = {(v, bit): u for u, bit, v in PAIR_EDGES}


def initial_vertices(word):
    active = {"A", "B0", "B1"}
    for bit in reversed(word):
        active = {PAIR_REVERSE[v, int(bit)] for v in active
                  if (v, int(bit)) in PAIR_REVERSE}
    return active


def past_distribution(vertex, width):
    probabilities = []
    for value in range(1 << width):
        v, probability = vertex, Fraction(1)
        for j in range(width):
            key = v, (value >> j) & 1
            if key not in PAIR_REVERSE:
                probability = Fraction(0)
                break
            probability *= Fraction(1, 2) if v == "A" else 1
            v = PAIR_REVERSE[key]
        probabilities.append(probability)
    assert sum(probabilities) == 1
    return probabilities


def preserves(p, probabilities):
    return all(probabilities[x] == probabilities[p[x]] for x in range(len(p)))


def main():
    assert step({0}, 30, 0) == {0}
    assert step({2}, 30, 0) == {0, 1, 2}
    assert step({0, 1, 2}, 30, 0) == {2}
    levels = []
    for width in range(1, 11):
        a = [mealy("A", x, width) for x in range(1 << width)]
        c = [mealy("C", x, width) for x in range(1 << width)]
        first = return_permutation({0}, 1, width)
        second = return_permutation({2}, 2, width)
        assert first == c
        assert second == compose(c, a)
        sigma = compose(c, inverse(a))
        sigma2 = compose(sigma, sigma)
        assert compose(sigma2, sigma2) == list(range(1 << width))
        assert sigma == [x ^ (1 | (2 if width >= 2 and not (x & 1) else 0))
                         for x in range(1 << width)]
        if width >= 2:
            assert len(orbit([sigma], 0)) == 4
            conjugate = compose(sigma2, compose(a, inverse(sigma2)))
            for suffix in range(1 << (width - 2)):
                assert a[suffix << 2] == mealy("A", suffix, width - 2) << 2
                assert conjugate[suffix << 2] == mealy("C", suffix, width - 2) << 2
        combined = len(orbit([first, second]))
        assert combined == 1 << width
        singles = [len(orbit([p])) for p in (first, second)]
        if width >= 3:
            assert max(singles) < combined
        levels.append({"width": width, "single_orbits": singles,
                       "combined_orbit": combined})

    assert initial_vertices("110") == {"A"}
    assert initial_vertices("0110") == {"B0"}
    assert initial_vertices("00110") == {"A"}
    rule90 = []
    for width in range(1, 9):
        pi = past_distribution("A", width)
        first = return_permutation({0, 1}, 1, width, 90)
        second = return_permutation({2, 3}, 2, width, 90)
        assert preserves(first, pi) and preserves(second, pi)
        joint_orbit = orbit([first, second])
        if width >= 2:
            assert len(joint_orbit) < 1 << width
        rule90.append({"width": width, "support_size": sum(p > 0 for p in pi),
                       "combined_zero_orbit": len(joint_orbit)})
    assert past_distribution("A", 1)[0] == Fraction(1, 2)
    assert past_distribution("B0", 1)[0] == 1
    assert not preserves(return_permutation({0, 1}, 1, 1, 90),
                         past_distribution("B0", 1))

    assert return_permutation({0}, 4, 1) == [0, 1]
    assert return_permutation({2}, 4, 1) == [0, 1]
    assert return_permutation({2}, 2, 1) == [1, 0]
    receipt = {
        "status": "passed",
        "rule30_tails": {"10^infinity": {"least_period": 1, "return": "C"},
                         "0010^infinity": {"least_period": 2, "return": "CA"}},
        "rule30_level_controls": levels,
        "rule90_same_vertex_controls": rule90,
        "negative_controls": {
            "different_vertex_pooling_fails": True,
            "one_return_not_transitive_at_width_at_least_three": True,
            "two_chosen_returns_fix_root_for_p_four": True,
            "second_return_still_flips_root_for_p_two": True,
        },
        "proof_scope": {
            "common_vertex_transport": "Written proof for every positive iterate and block length.",
            "unrestricted_two_tail_transitivity": "Written all-level proof for G itself, not every G^p.",
            "finite_checks": "Independent numbered-rule gates and exact finite probability controls only.",
            "open": "Transitivity within a common hidden vertex of an arbitrary invariant sofic support; P1, P2, P3.",
        },
        "artifacts": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                      for name in ("RESULTS.md", "verify_return_groups.py")},
    }
    (HERE / "return_groups_verification.json").write_text(
        json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": "passed", "rule30_levels": len(levels),
                      "rule90_levels": len(rule90), "negative_controls": 4}))


if __name__ == "__main__":
    main()
