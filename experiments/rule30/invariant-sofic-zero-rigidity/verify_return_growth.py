"""Independent controls for return-orbit growth; the general proofs are written."""

import argparse
import hashlib
import itertools
import json
from collections import deque
from pathlib import Path


HERE = Path(__file__).resolve().parent
SECTIONS = {"A": ("A", "C"), "B": ("A", "C"), "C": ("B", "C")}
BOUNDARIES = {"A": (0, 0), "B": (0, 1), "C": (1, 0)}


def mealy(state, value, width):
    result = 0
    for j in range(width):
        bit = (value >> j) & 1
        result |= (bit ^ (state != "A")) << j
        state = SECTIONS[state][bit]
    return result


def numbered_rule(value, width, boundary):
    near, far = boundary
    result = 0
    for j in range(width):
        bit = (value >> j) & 1
        result |= ((30 >> (4 * bit + 2 * near + far)) & 1) << j
        near, far = bit, near
    return result


def compose(left, right):
    return [left[right[x]] for x in range(len(left))]


def inverse(permutation):
    result = [0] * len(permutation)
    for x, y in enumerate(permutation):
        result[y] = x
    assert compose(result, permutation) == list(range(len(permutation)))
    return result


def power(permutation, exponent):
    result = list(range(len(permutation)))
    while exponent:
        if exponent & 1:
            result = compose(permutation, result)
        permutation = compose(permutation, permutation)
        exponent >>= 1
    return result


def order(permutation):
    identity = list(range(len(permutation)))
    current, exponent = permutation, 1
    while current != identity:
        current = compose(current, current)
        exponent *= 2
        assert exponent <= len(permutation)
    return exponent


def orbit(generators, initial=0):
    seen, pending = {initial}, deque([initial])
    while pending:
        x = pending.popleft()
        for permutation in generators:
            y = permutation[x]
            if y not in seen:
                seen.add(y)
                pending.append(y)
    return seen


def ray_identity(word, source, target, source_prefix=(), target_prefix=()):
    """Read a composition in application order until its product state repeats."""
    def symbol(prefix, cycle, cursor):
        return prefix[cursor] if cursor < len(prefix) else cycle[cursor - len(prefix)]

    def advance(prefix, cycle, cursor):
        cursor += 1
        return cursor if cursor < len(prefix) + len(cycle) else len(prefix)

    states = tuple(word)
    source_phase = target_phase = 0
    visited = {}
    position = 0
    while (states, source_phase, target_phase) not in visited:
        key = states, source_phase, target_phase
        visited[key] = position
        bit = symbol(source_prefix, source, source_phase)
        successors = []
        for state in states:
            successors.append(SECTIONS[state][bit])
            bit ^= state != "A"
        if bit != symbol(target_prefix, target, target_phase):
            return {"equal": False, "first_mismatch": position}
        states = tuple(successors)
        source_phase = advance(source_prefix, source, source_phase)
        target_phase = advance(target_prefix, target, target_phase)
        position += 1
    onset = visited[states, source_phase, target_phase]
    return {"equal": True, "preperiod": onset, "cycle_length": position - onset,
            "reachable_product_states": len(visited)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--report-sha")
    args = parser.parse_args()
    report_sha = hashlib.sha256((HERE / "RESULTS.md").read_bytes()).hexdigest()
    if args.write and not args.report_sha:
        parser.error("--write requires --report-sha")
    if args.report_sha and args.report_sha != report_sha:
        parser.error("RESULTS.md does not match --report-sha")

    levels = []
    gate_comparisons = 0
    for width in range(1, 10):
        maps = {}
        for state, boundary in BOUNDARIES.items():
            maps[state] = [mealy(state, x, width) for x in range(1 << width)]
            assert len(set(maps[state])) == 1 << width
            for x, result in enumerate(maps[state]):
                assert result == numbered_rule(x, width, boundary)
                gate_comparisons += 1
                if state == "C":
                    assert result == numbered_rule(x, width, (1, 1))
                    gate_comparisons += 1
        a, c = maps["A"], maps["C"]
        ca = compose(c, a)
        stabilizer = [a, compose(c, c), compose(c, compose(a, inverse(c)))]
        assert all((permutation[x] & 1) == (x & 1)
                   for permutation in stabilizer for x in range(1 << width))
        full_orbit = orbit([a, c])
        zero_orbit = orbit(stabilizer)
        assert full_orbit == set(range(1 << width))
        assert zero_orbit == set(range(0, 1 << width, 2))
        odd_controls = []
        for exponent in (3, 5):
            powered = [power(c, exponent), power(ca, exponent)]
            for original, raised in zip((c, ca), powered):
                original_order = order(original)
                inverse_exponent = pow(exponent, -1, original_order)
                assert power(raised, inverse_exponent) == original
            assert orbit(powered) == full_orbit
            odd_controls.append(exponent)
        levels.append({"width": width, "full_K_zero_orbit": len(full_orbit),
                       "root_stabilizer_zero_orbit": len(zero_orbit),
                       "stabilizer_generators": ["A", "C^2", "C A C^-1"],
                       "odd_return_power_controls": odd_controls})

    root_maps = [[0, 1], [1, 0]]
    for left, right in itertools.product(range(2), repeat=2):
        assert compose(root_maps[left], root_maps[right]) == root_maps[left ^ right]
    words_checked = 0
    for length in range(5):
        for word in itertools.product("ABC", repeat=length):
            permutation = [0, 1]
            for state in word:
                permutation = compose([mealy(state, x, 1) for x in range(2)],
                                      permutation)
            root_parity = sum(state != "A" for state in word) % 2
            assert permutation == root_maps[root_parity]
            assert inverse(permutation) == root_maps[root_parity]
            for exponent in (2, 4, 6):
                assert power(permutation, exponent) == root_maps[0]
            words_checked += 1

    rays = {}
    for source, target in (((0, 1), (1, 0)), ((1, 0), (0, 1))):
        label = "".join(map(str, source))
        fixed = ray_identity(("A", "A"), source, source)
        swapped = ray_identity(("C",), source, target)
        assert fixed["equal"] and swapped["equal"]
        rays[label] = {"A^2_fixes": fixed, "C_swaps": swapped}
    wrong_state = [ray_identity(("B",), (0, 1), target)
                   for target in ((0, 1), (1, 0))]
    assert all(not result["equal"] for result in wrong_state)
    partial_transport = {
        "B_r1_is_r0": ray_identity(("B",), (1, 0), (0, 1)),
        "B_r0_is_111_r0": ray_identity(("B",), (0, 1), (0, 1),
                                       target_prefix=(1, 1, 1)),
    }
    assert all(result["equal"] for result in partial_transport.values())

    receipt = {
        "status": "passed",
        "numbered_rule_mealy_comparisons": gate_comparisons,
        "finite_level_controls": levels,
        "root_parity": {
            "composition_table_checks": 4, "signed_inverse_root_checks": words_checked,
            "positive_words_checked": words_checked, "even_exponents_checked": [2, 4, 6],
            "identity": "The root permutation is a homomorphism to C2; every even power fixes the root.",
        },
        "exact_infinite_ray_controls": rays,
        "exact_partial_transport_controls": partial_transport,
        "negative_controls": {
            "root_stabilizer_is_not_level_transitive": True,
            "A_squared_C_preserves_alternating_two_ray_set": True,
            "B_does_not_preserve_the_two_ray_set": wrong_state,
        },
        "proof_scope": {
            "ray_controls": "Finite product-state closure proves the stated entire infinite-ray identities.",
            "finite_levels": "Controls through level nine, not a certificate for all-level growth.",
            "root_stabilizer_growth": "Written proof uses its index two and the retained all-level transitivity of K.",
            "normal_subgroup_and_power_subgroup": "Written locally-finite-by-cyclic argument, not inferred from finite groups.",
            "open": "Realization of sufficient return-orbit growth in one hidden vertex of an arbitrary invariant sofic support; actual singleton hypotheses; P1, P2, P3.",
        },
        "artifacts": {"RESULTS.md": report_sha,
                      "verify_return_growth.py": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},
    }
    if args.write:
        (HERE / "return_growth_verification.json").write_text(
            json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": "passed", "finite_levels": len(levels),
                      "numbered_rule_comparisons": gate_comparisons,
                      "exact_infinite_ray_identities": 6,
                      "receipt_written": args.write}))


if __name__ == "__main__":
    main()
