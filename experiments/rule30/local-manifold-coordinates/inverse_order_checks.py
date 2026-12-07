"""Independent numbered-rule checks for cyclic inverse order and integer lifts."""
from __future__ import annotations

import argparse
import hashlib
import json
from itertools import permutations, product
from pathlib import Path


HERE = Path(__file__).resolve().parent
REPORT = HERE / "RESULTS-PROJECTION-AUDIT.md"


def rule_bit(rule: int, a: int, b: int, c: int) -> int:
    return (rule >> (4 * a + 2 * b + c)) & 1


def inverse_pair_maps(rule: int) -> list[list[int]]:
    maps = []
    for output in (0, 1):
        row = []
        for b, c in product((0, 1), repeat=2):
            roots = [a for a in (0, 1) if rule_bit(rule, a, b, c) == output]
            assert len(roots) == 1
            row.append(2 * roots[0] + b)
        maps.append(row)
    return maps


def admits_order(mapping: list[int], order: tuple[int, ...]) -> bool:
    size = len(order)
    rank = {state: i for i, state in enumerate(order)}
    first = previous = rank[mapping[order[0]]]
    for state in order[1:]:
        value = rank[mapping[state]]
        previous = value + size * ((previous - value + size - 1) // size)
    return previous <= first + size


def squared_inverse_maps() -> list[list[int]]:
    maps = []
    for output in (0, 1):
        row = []
        for b, c, d, e in product((0, 1), repeat=4):
            roots = []
            for a in (0, 1):
                word = (a, b, c, d, e)
                once = [rule_bit(30, *word[i:i + 3]) for i in range(3)]
                if rule_bit(30, *once) == output:
                    roots.append(a)
            assert len(roots) == 1
            formula = output ^ (b | c) ^ ((b ^ (c | d)) | (c ^ (d | e)))
            assert roots[0] == formula
            row.append(8 * roots[0] + 4 * b + 2 * c + d)
        maps.append(row)
    return maps


def lift(symbol: int, state: int) -> int:
    return state + int(state % 4 in (1, 2)) + 2 * symbol


def h_pair(current: int, future: int) -> int:
    return lift(0, current) + 2 * (future // 2)


def phase_step(values: tuple[int, int]) -> tuple[int, int]:
    return h_pair(values[0], values[1]), h_pair(values[1], values[0])


def check() -> dict:
    rule_class = [
        rule for rule in range(256)
        if rule_bit(rule, 0, 0, 0) == 0
        and rule_bit(rule, 0, 0, 1) == 1
        and all(rule_bit(rule, 0, b, c) != rule_bit(rule, 1, b, c)
                for b, c in product((0, 1), repeat=2))
    ]
    assert rule_class == [30, 90, 150, 210]
    expected_zero = {
        30: [0, 2, 3, 3],
        90: [0, 2, 1, 3],
        150: [0, 2, 3, 1],
        210: [0, 2, 1, 1],
    }
    inverse_maps = {}
    common_orders = {}
    for rule in rule_class:
        maps = inverse_pair_maps(rule)
        assert maps[0] == expected_zero[rule]
        assert rule_bit(rule, 1, 0, 0) == 1
        inverse_maps[str(rule)] = maps
        orders = [
            (0,) + tail for tail in permutations((1, 2, 3))
            if all(admits_order(mapping, (0,) + tail) for mapping in maps)
        ]
        common_orders[str(rule)] = [list(order) for order in orders]
        assert orders == ([(0, 1, 2, 3), (0, 3, 2, 1)] if rule == 30 else [])
    assert inverse_maps["30"][1] == [2, 0, 1, 1]
    for rule, cycle in ((90, (1, 2)), (150, (1, 2, 3)), (210, (1, 2))):
        mapping = inverse_maps[str(rule)][0]
        assert mapping[0] == 0
        assert all(mapping[cycle[i]] == cycle[(i + 1) % len(cycle)]
                   for i in range(len(cycle)))

    squared = squared_inverse_maps()
    assert squared[0][0] == 0 and squared[0][15] == 15
    assert [squared[0][i] for i in (9, 4, 2)] == [4, 2, 9]
    for word in ((0,), (1,), (1, 0, 0), (0, 1, 0), (0, 0, 1)):
        current = word
        for _ in range(2):
            current = tuple(rule_bit(30, current[i], current[(i + 1) % len(word)],
                                     current[(i + 2) % len(word)])
                            for i in range(len(word)))
        assert not any(current)

    increments = [lift(0, state + 1) - lift(0, state) for state in range(4)]
    assert increments == [2, 1, 0, 1]
    for output, state in product(range(2), range(4)):
        assert lift(output, state) % 4 == inverse_maps["30"][output][state]
        assert lift(output, state + 4) == lift(output, state) + 4
    for current, future in product(range(4), repeat=2):
        assert h_pair(current, future) % 4 == inverse_maps["30"][future // 2][current]
        for k, ell in product(range(-2, 3), repeat=2):
            assert h_pair(current + 4 * k, future + 4 * ell) == (
                h_pair(current, future) + 4 * (k + ell))

    constant = 1
    constant_values = []
    for depth in range(17):
        assert constant == (1 << (depth + 2)) // 3
        assert constant % 4 == (1 if depth % 2 == 0 else 2)
        constant_values.append(constant)
        constant = h_pair(constant, constant)
    for bit in (0, 1):
        assert rule_bit(30, 1 - bit, bit, 1 - bit) == bit

    lower, upper = (0, 2), (1, 3)
    expected = [
        ((0, 2), (1, 3)), ((2, 3), (4, 3)), ((5, 5), (6, 7)),
        ((10, 10), (13, 13)), ((21, 21), (26, 26)),
    ]
    endpoints = []
    for depth, pair in enumerate(expected):
        assert (lower, upper) == pair
        endpoints.append({"depth": depth, "lower": list(lower), "upper": list(upper)})
        if depth == 4:
            assert all(b >= a + 4 for a, b in zip(lower, upper))
            assert all(a <= 24 <= b for a, b in zip(lower, upper))
        lower, upper = phase_step(lower), phase_step(upper)

    return {
        "status": "passed",
        "four_rule_class": rule_class,
        "inverse_pair_maps": inverse_maps,
        "common_cyclic_orders": common_orders,
        "cyclic_orders_checked_per_rule": 6,
        "squared_inverse_maps": squared,
        "squared_inverse_states_checked": 32,
        "squared_zero_fixed_states": [0, 15],
        "squared_zero_cycle": [9, 4, 2],
        "periodic_zero_preimages_checked": 5,
        "lift_increments": increments,
        "column_lift_residue_cases": 16,
        "column_lift_translation_checks": 400,
        "checkerboard_lift_values_depth_0_through_16": constant_values,
        "alternating_envelope_endpoints": endpoints,
        "proof_scope": {
            "cyclic_order": "The finite tables are complete. The fixed-point cut lemma is the written reason that no alternative circle order rescues the squared zero map.",
            "constant_lift": "Seventeen finite values check the implementation; the all-depth formula is proved by the two-residue induction in the report.",
            "envelope": "The finite endpoint table reaches a width of at least four. Monotonicity and the exact translation law supply the written all-depth induction.",
            "limits": "No inverse-tree growth rate, compatible-history existence, singleton ancestry theorem, mortality bound, or P1 conclusion is established.",
        },
    }


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--report-sha")
    args = parser.parse_args()
    if args.write and not args.report_sha:
        parser.error("--write requires the frozen --report-sha")
    if args.report_sha and digest(REPORT) != args.report_sha:
        parser.error("report differs from --report-sha")
    receipt = check()
    receipt["artifacts"] = {
        REPORT.name: digest(REPORT),
        Path(__file__).name: digest(Path(__file__)),
    }
    if args.write:
        (HERE / "inverse_order_checks.json").write_text(
            json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "status": receipt["status"],
        "rules": len(receipt["four_rule_class"]),
        "squared_inverse_states": receipt["squared_inverse_states_checked"],
        "column_lift_translation_checks": receipt["column_lift_translation_checks"],
        "receipt_written": args.write,
    }))


if __name__ == "__main__":
    main()
