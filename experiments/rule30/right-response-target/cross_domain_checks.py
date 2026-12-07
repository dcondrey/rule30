"""Verify scoped amalgamation witnesses and exact half-line walk cancellation.

The all-time statements are proved in RIGHT_RESPONSE_TARGET.md, sections 7--10.
No all-seed response theorem or prize solution is asserted.
"""
from __future__ import annotations

import hashlib
import json
from functools import cache
from math import comb
from pathlib import Path

from check_targets import step_packed, step_table


DRIVE = (0, 1, 1, 1)
Tree = tuple


@cache
def trees(internal: int) -> tuple[Tree, ...]:
    if internal == 0:
        return ((),)
    return tuple((left, right) for count in range(internal)
                 for left in trees(count) for right in trees(internal - 1 - count))


@cache
def forests(roots: int, internal: int) -> tuple[tuple[Tree, ...], ...]:
    if roots == 0:
        return ((),) if internal == 0 else ()
    return tuple((tree,) + rest for count in range(internal + 1)
                 for tree in trees(count) for rest in forests(roots - 1, internal - count))


def swap_deepest(forest: tuple[Tree, ...]) -> tuple[Tree, ...]:
    candidates: list[tuple[int, int, tuple[int, ...]]] = []

    def visit(tree: Tree, root: int, address: tuple[int, ...]) -> None:
        if not tree:
            return
        if tree[0] != tree[1]:
            candidates.append((-len(address), root, address))
        visit(tree[0], root, address + (0,))
        visit(tree[1], root, address + (1,))

    for root, tree in enumerate(forest):
        visit(tree, root, ())
    if not candidates:
        return forest
    _, root, address = min(candidates)

    def replace(tree: Tree, path: tuple[int, ...]) -> Tree:
        if not path:
            return (tree[1], tree[0])
        children = list(tree)
        children[path[0]] = replace(tree[path[0]], path[1:])
        return tuple(children)

    result = list(forest)
    result[root] = replace(result[root], address)
    return tuple(result)


def forest_steps(forest: tuple[Tree, ...]) -> tuple[int, ...]:
    def preorder(tree: Tree) -> tuple[int, ...]:
        return (1,) + preorder(tree[0]) + preorder(tree[1]) if tree else (-1,)
    return sum((preorder(tree) for tree in forest), ())


def decode_steps(steps: tuple[int, ...], roots: int) -> tuple[Tree, ...]:
    cursor = 0

    def parse() -> Tree:
        nonlocal cursor
        value = steps[cursor]
        cursor += 1
        if value == -1:
            return ()
        assert value == 1
        left = parse()
        return (left, parse())

    result = tuple(parse() for _ in range(roots))
    assert cursor == len(steps)
    return result


def check_tree_involution() -> dict[str, int]:
    cases, fixed_cases = 0, 0
    for roots in range(1, 6):
        for internal in range(8):
            age = 2 * internal + roots - 1
            fixed = 0
            family = forests(roots, internal)
            for forest in family:
                image = swap_deepest(forest)
                assert swap_deepest(image) == forest
                original_steps, image_steps = forest_steps(forest), forest_steps(image)
                assert len(original_steps) == len(image_steps) == age + 1
                assert decode_steps(original_steps, roots) == forest
                height = roots
                for step in original_steps[:-1]:
                    height += step
                    assert height > 0
                assert height == 1 and original_steps[-1] == -1
                if image == forest:
                    assert all((tree_steps := len(forest_steps((tree,)))) & (tree_steps + 1) == 0
                               for tree in forest)
                    fixed += 1
                cases += 1
            assert len(family) % 2 == fixed % 2 == kernel(age, roots)
            fixed_cases += fixed
    return {"forests_checked": cases, "fixed_forests": fixed_cases,
            "maximum_roots": 5, "maximum_internal_nodes": 7}


def block(y: int, rule: int = 30) -> int:
    for boundary in DRIVE:
        a = step_table(y, boundary, rule)
        assert a == step_packed(y, boundary, rule)
        y = a
    return y


def kernel(age: int, site: int) -> int:
    if age < 0 or site < 1:
        raise ValueError("Invalid age or site")
    numerator = age + 1 - site
    if numerator < 0 or numerator % 2:
        return 0
    lower = numerator // 2
    return int((lower & (age + 1)) == lower)


def path_count(age: int, site: int) -> int:
    numerator = age + 1 - site
    if numerator < 0 or numerator % 2:
        return 0
    lower = numerator // 2
    return comb(age, lower) - (comb(age, lower - 1) if lower else 0)


def interaction(row: int, boundary: int) -> int:
    collision = (((row << 1) | boundary) ^ row) & ((row >> 1) | (row >> 2))
    return collision ^ (boundary * (1 ^ (row & 1)))


def check_advection() -> tuple[int, int]:
    for word in range(16):
        a, b, c, d = [(word >> i) & 1 for i in range(4)]
        first = (30 >> (4 * a + 2 * b + c)) & 1
        second = (30 >> (4 * b + 2 * c + d)) & 1
        assert first * (1 ^ second) == (a * (1 ^ b)) ^ ((a ^ b) * (c | d))
    count = 0
    for site in range(1, 20):
        for time in range(81):
            moving_paths = sum(path_count(time - 1 - age, site + age) for age in range(time))
            assert moving_paths == path_count(time, site + 1)
            count += 1
    bijection_paths = 0
    for site in range(1, 5):
        for time in range(11):
            numerator = time - site
            if numerator < 0 or numerator % 2:
                assert path_count(time, site + 1) == 0
                continue
            grouped = [0] * time
            family = forests(site + 1, numerator // 2)
            assert len(family) == path_count(time, site + 1)
            for forest in family:
                steps = forest_steps(forest)[:-1]
                emission = steps.index(-1)
                suffix = steps[emission + 1:]
                assert steps == (1,) * emission + (-1,) + suffix
                assert len(suffix) == time - 1 - emission
                decoded = decode_steps(suffix + (-1,), site + emission)
                assert forest_steps(decoded) == suffix + (-1,)
                grouped[emission] += 1
                bijection_paths += 1
            for emission, observed in enumerate(grouped):
                assert observed == path_count(time - 1 - emission, site + emission)
    for row in range(1 << 10):
        for boundary in (0, 1):
            following = step_table(row, boundary, 30)
            endpoints = row & ~(row >> 1)
            next_endpoints = following & ~(following >> 1)
            residual = interaction(row, boundary)
            assert next_endpoints == (endpoints << 1) ^ residual
            dilated = row | (row << 1)
            next_dilated = following | (following << 1)
            assert next_dilated == step_packed(dilated, boundary, 90) ^ (residual << 1)
    assert (5 | (5 << 1)) == (7 | (7 << 1)) == 15
    first, second = 5, 7
    for time in range(8):
        first = step_table(first, DRIVE[time % 4], 30)
        second = step_table(second, DRIVE[time % 4], 30)
    assert (first, second) == (1303, 1800)
    assert (first & 1, second & 1) == (1, 0)
    return count, bijection_paths


def check_path_cardinalities() -> list[dict[str, int]]:
    row, sources, counts = 0, [], []
    for time in range(9):
        if time in (4, 8):
            boundary_paths = sum(DRIVE[source_time % 4] * path_count(time - 1 - source_time, 1)
                                 for source_time in range(time))
            source_paths = sum(path_count(time - 1 - source_time, site)
                               for source_time, source in enumerate(sources)
                               for site in range(1, source.bit_length() + 1)
                               if (source >> (site - 1)) & 1)
            counts.append({"time": time, "boundary_paths": boundary_paths, "source_paths": source_paths})
        sources.append(row & ~(row >> 1))
        row = step_table(row, DRIVE[time % 4], 30)
    assert counts == [{"time": 4, "boundary_paths": 2, "source_paths": 0},
                      {"time": 8, "boundary_paths": 9, "source_paths": 1}]
    return counts


def check_block_source_relation() -> int:
    cases = 0
    for seed in range(1 << 9):
        row, rows, residuals = seed, [seed], []
        for time in range(8):
            residuals.append(interaction(row, DRIVE[time % 4]))
            row = step_table(row, DRIVE[time % 4], 30)
            rows.append(row)
        for start in (0, 4):
            dilated = rows[start] | (rows[start] << 1)
            parity = ((dilated >> 2) ^ (dilated >> 4) ^ (residuals[start] >> 2)
                      ^ (residuals[start + 1] >> 1) ^ residuals[start + 2]) & 1
            trigger = int(rows[start] % 32 in (8, 16, 24))
            assert parity == trigger == (rows[start + 4] & 1)
            cases += 1
        assert not ((rows[4] & 1) and (rows[8] & 1))
    return cases


def walk_kernels(horizon: int) -> list[list[int]]:
    values = [[0] * (horizon + 3) for _ in range(horizon + 1)]
    values[0][1] = 1
    for age in range(horizon):
        for site in range(1, horizon + 2):
            values[age + 1][site] = values[age][site - 1] ^ values[age][site + 1]
    return values


def cap() -> set[int]:
    allowed_a, allowed_b = [], []
    for guard in range(32):
        a, b, c, d, e = [(guard >> i) & 1 for i in range(5)]
        if a == 0 and (b == 1 or c == d == 0):
            allowed_a.append(guard)
        if (a == 0 or b == c == e == 1) and (c == 0 or d == 0 or b == 1):
            allowed_b.append(guard)
    assert len(allowed_a) == 10 and len(allowed_b) == 16
    return {106 | (guard << 8) for guard in allowed_a} | {
        164 | (guard << 8) for guard in allowed_b
    }


def check_reflection(horizon: int) -> int:
    checked = 0
    for site in range(1, horizon + 2):
        for age in range(horizon + 1):
            if (age + 1 - site) % 2:
                assert kernel(age, site) == 0
                continue
            lower = (age + 1 - site) // 2
            choose = lambda n, r: comb(n, r) if 0 <= r <= n else 0
            positive_paths = choose(age, lower) - choose(age, lower - 1)
            assert positive_paths >= 0
            assert positive_paths % 2 == kernel(age, site)
            checked += 1
    walks = walk_kernels(horizon)
    for age in range(horizon + 1):
        for site in range(1, horizon + 2):
            assert walks[age][site] == kernel(age, site)
        expected = int(age % 2 == 0 and ((age // 2 + 1) & (age // 2)) == 0)
        assert walks[age][1] == expected
    return checked


def check_lift(seed: int, drive: tuple[int, ...], rule: int, horizon: int) -> None:
    row, initial, boundary_part, source_part = seed, seed, 0, 0
    sources: list[list[int]] = []
    residuals: list[int] = []
    for time in range(horizon + 1):
        phase = time % len(drive)
        assert row == initial ^ boundary_part ^ source_part
        initial_observer = 0
        for site in range(1, seed.bit_length() + 1):
            initial_observer ^= ((seed >> (site - 1)) & 1) * kernel(time, site)
        boundary_observer = 0
        source_observer = 0
        for source_time in range(time):
            age = time - 1 - source_time
            boundary_observer ^= drive[source_time % len(drive)] * kernel(age, 1)
            for site, active in enumerate(sources[source_time], 1):
                source_observer ^= active * kernel(age, site)
        assert initial_observer == (initial & 1)
        assert boundary_observer == (boundary_part & 1)
        assert source_observer == (source_part & 1)
        assert (row & 1) == initial_observer ^ boundary_observer ^ source_observer
        if rule == 30:
            effective_seed = seed | (seed << 1)
            advected_observer = 0
            for site in range(1, effective_seed.bit_length() + 1):
                advected_observer ^= ((effective_seed >> (site - 1)) & 1) * kernel(time, site)
            for source_time, residual in enumerate(residuals):
                for site in range(1, residual.bit_length() + 1):
                    advected_observer ^= ((residual >> (site - 1)) & 1) * kernel(time - 1 - source_time, site + 1)
            assert (row & 1) == advected_observer ^ boundary_observer
        if time == horizon:
            break
        raw = [(row >> i) & 1 for i in range(row.bit_length() + 1)] + [0]
        pulses = [raw[i] * (1 ^ raw[i + 1]) if rule == 30 else 0 for i in range(len(raw) - 1)]
        packed_source = sum(value << i for i, value in enumerate(pulses))
        sources.append(pulses)
        if rule == 30:
            residuals.append(interaction(row, drive[phase]))
        next_row = step_table(row, drive[phase], rule)
        assert next_row == step_packed(row, drive[phase], rule)
        initial = step_packed(initial, 0, 90)
        boundary_part = step_packed(boundary_part, drive[phase], 90)
        source_part = step_packed(source_part, 0, 90) ^ packed_source
        row = next_row


def main() -> None:
    rows, row = [], 8
    for _ in range(6):
        rows.append(row)
        row = block(row)
    assert rows == [8, 141, 2128, 36631, 555562, 9236516]
    assert [rows[k] & 1 for k in (1, 3, 5)] == [1, 1, 0]
    assert [rows[k] % 32 in (8, 16, 24) for k in (0, 2, 4)] == [True, True, False]

    certificate = cap()
    closure_count = 0
    for prefix in certificate:
        assert prefix % 2 == 0
        for exterior in range(16):
            assert block(prefix | (exterior << 13)) & ((1 << 13) - 1) in certificate
            closure_count += 1
    row = 0
    for _ in range(3):
        assert row % 2 == 0
        row = block(row)
    assert row == 1642 and row in certificate

    reflection_count = check_reflection(80)
    involution = check_tree_involution()
    advection_cases, advection_paths = check_advection()
    path_cardinalities = check_path_cardinalities()
    block_source_cases = check_block_source_relation()
    drives = [tuple((word >> phase) & 1 for phase in range(period))
              for period in range(1, 5) for word in range(1 << period)]
    for drive in drives:
        for seed in range(16):
            for rule in (30, 90):
                check_lift(seed, drive, rule, 24)

    row90, row30, boundary_part, source_part = 0, 0, 0, 0
    control_blocks = 4096
    for time in range(4 * control_blocks + 1):
        if time % 4 == 0:
            k = time // 4
            expected = ((k.bit_length() - 1) & 1) if k else 0
            assert (row90 & 1) == expected
            assert row30 % 2 == 0
            assert (source_part & 1) == expected
        if time == 4 * control_blocks:
            break
        boundary = DRIVE[time % 4]
        source = row30 & ~(row30 >> 1)
        source_part = step_packed(source_part, 0, 90) ^ source
        boundary_part = step_packed(boundary_part, boundary, 90)
        row90 = step_packed(row90, boundary, 90)
        row30 = step_packed(row30, boundary, 30)
        assert row30 == boundary_part ^ source_part

    path = Path(__file__)
    result = {
        "scope": "Local certificate and finite independent replays of the written all-time proofs; no RP or prize solution.",
        "checker_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "amalgamation_obstruction": {"seed": 8, "rows": rows, "accepted": [1, 3], "missing_affine_sum": 5},
        "zero_seed_cap": {"width": 13, "states": len(certificate), "exteriors_checked": closure_count,
                          "entry_time": 12, "entry_row": 1642},
        "reflection_binomial_cases": reflection_count,
        "independent_walk_dp_horizon": 80,
        "perfect_tree_involution": involution,
        "advection_kernel_integer_cases": advection_cases,
        "advection_first_down_bijection_paths": advection_paths,
        "endpoint_transport_truth_table_cases": 16,
        "endpoint_and_dilation_row_cases": 2048,
        "four_update_source_observer_relations": block_source_cases,
        "two_block_initial_cone_bits_exhausted": 9,
        "whole_path_bijection_cardinality_obstruction": path_cardinalities,
        "dilation_is_not_adequate": {"seeds": [5, 7], "shared_dilation": 15,
                                     "drive": list(DRIVE), "different_response_time": 8,
                                     "actual_rows": [1303, 1800]},
        "source_lift_cases": len(drives) * 16 * 2,
        "source_lift_horizon": 24,
        "rule90_and_actual_rule30_source_control_blocks": control_blocks,
    }
    path.with_name("cross_domain_checks.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
