"""Focused periodic-cylinder, linear-doubling, and observable-closure checks."""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def truth(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def rotate(state: int, offset: int, width: int) -> int:
    offset %= width
    return ((state << offset) | (state >> (width - offset))) & ((1 << width) - 1)


def ring_step(state: int, width: int, rule: int) -> int:
    left, right = rotate(state, 1, width), rotate(state, -1, width)
    if rule == 30:
        return left ^ (state | right)
    if rule == 90:
        return left ^ right
    if rule == 150:
        return left ^ state ^ right
    raise ValueError("Expected Rule 30, 90, or 150")


def independent_ring(state: int, width: int, rule: int) -> int:
    return sum(truth(rule, (state >> ((i - 1) % width)) & 1,
                     (state >> i) & 1, (state >> ((i + 1) % width)) & 1) << i
               for i in range(width))


def linear_jump(state: int, width: int, time: int, rule: int) -> tuple[int, int]:
    if rule not in (90, 150):
        raise ValueError("The doubling identity requires a linear rule")
    shift, iterations = 1 % width, 0
    while time:
        if time & 1:
            state = rotate(state, shift, width) ^ rotate(state, -shift, width) ^ (
                state if rule == 150 else 0)
        shift = (2 * shift) % width
        time >>= 1
        iterations += 1
    return state, iterations


def rule90_cell(time: int, position: int) -> int:
    if type(time) is not int or type(position) is not int or time < 0:
        raise ValueError("Expected a nonnegative integer time and an integer position")
    if abs(position) > time or (time + position) % 2:
        return 0
    submask = (time + position) // 2
    return int(submask & time == submask)


def physical_step(occupied: set[int], rule: int = 30) -> set[int]:
    if not occupied:
        return set()
    return {i for i in range(min(occupied) - 1, max(occupied) + 2)
            if truth(rule, int(i - 1 in occupied), int(i in occupied), int(i + 1 in occupied))}


def moments(occupied: set[int], width: int) -> tuple[tuple[int, ...], tuple[int, ...]]:
    folded = [0] * width
    adjacent = [0] * width
    for i in occupied:
        folded[i % width] ^= 1
        if i + 1 in occupied:
            adjacent[i % width] ^= 1
    return tuple(folded), tuple(adjacent)


def next_fold(folded: tuple[int, ...], adjacent: tuple[int, ...]) -> tuple[int, ...]:
    width = len(folded)
    return tuple(folded[(i - 1) % width] ^ folded[i] ^ folded[(i + 1) % width] ^ adjacent[i]
                 for i in range(width))


def row_certificate(occupied: set[int], time: int) -> dict:
    return {"time": time, "origin": -time, "length": 2 * time + 1,
            "bits": sum(1 << (i + time) for i in occupied),
            "center": int(0 in occupied)}


def anf(values: list[int]) -> list[list[int]]:
    coefficients = values.copy()
    dimensions = (len(values) - 1).bit_length()
    for i in range(dimensions):
        for mask in range(len(values)):
            if mask & (1 << i):
                coefficients[mask] ^= coefficients[mask ^ (1 << i)]
    return [list(i for i in range(dimensions) if mask & (1 << i))
            for mask, coefficient in enumerate(coefficients) if coefficient]


def local_checks() -> dict:
    cases = 0
    for width in range(1, 7):
        for state in range(1 << width):
            for rule in (30, 90, 150):
                assert ring_step(state, width, rule) == independent_ring(state, width, rule)
                cases += 1
    for x, y in itertools.product(range(8), repeat=2):
        a, b, c = ((x >> i) & 1 for i in range(3))
        d, e, f = ((y >> i) & 1 for i in range(3))
        assert (truth(30, a ^ d, b ^ e, c ^ f) ^ truth(30, a, b, c) ^ truth(30, d, e, f)
                == (b & f) ^ (e & c))
    two_steps, products = [], []
    for state in range(32):
        a, b, c, d, e = ((state >> i) & 1 for i in range(5))
        two_steps.append(truth(30, truth(30, a, b, c), truth(30, b, c, d), truth(30, c, d, e)))
    for state in range(16):
        a, b, c, d = ((state >> i) & 1 for i in range(4))
        products.append(truth(30, a, b, c) & truth(30, b, c, d))
    assert anf(two_steps) == [[0], [3], [1, 3], [2, 3], [4], [1, 4], [2, 4],
                              [3, 4], [1, 3, 4], [2, 3, 4]]
    assert anf(products) == [[1], [0, 1], [2], [0, 2], [0, 3], [1, 3],
                             [0, 2, 3], [1, 2, 3]]
    return {"ring_truth_cases": cases, "superposition_cases": 64,
            "two_step_truth_cases": 32, "two_step_anf_variables": ["a", "b", "c", "d", "e"],
            "two_step_anf": anf(two_steps), "adjacent_product_truth_cases": 16,
            "adjacent_product_anf_variables": ["a", "b", "c", "d"],
            "adjacent_product_anf": anf(products)}


def doubling_checks() -> dict:
    cases = 0
    for width in range(1, 9):
        for initial in (0, 1, (1 << width) - 1, (1 << width) // 3):
            for rule in (90, 150):
                state = initial
                for time in range(65):
                    answer, iterations = linear_jump(initial, width, time, rule)
                    assert answer == state
                    assert iterations == time.bit_length()
                    state = independent_ring(state, width, rule)
                    cases += 1
    nilpotent_cases = 0
    for width in (2, 4, 8):
        for initial in range(1 << width):
            state = initial
            for _ in range(width // 2):
                state = independent_ring(state, width, 90)
            assert state == 0
            nilpotent_cases += 1
    huge, iterations = linear_jump(1, 8, 1 << 80, 90)
    assert huge == 0 and iterations == 81
    occupied, point_cases = {0}, 0
    for time in range(65):
        for position in range(-time - 2, time + 3):
            assert rule90_cell(time, position) == int(position in occupied)
            point_cases += 1
        assert rule90_cell(time, 0) == int(time == 0)
        occupied = physical_step(occupied, 90)
    assert rule90_cell(1 << 80, 0) == 0
    assert rule90_cell(1 << 80, 1 << 80) == 1
    assert rule90_cell((1 << 80) - 1, 1) == 1
    return {"linear_jump_cases": cases, "nilpotent_cases": nilpotent_cases,
            "singleton_point_cases": point_cases,
            "huge_clock": str(1 << 80), "huge_clock_bit_iterations": iterations,
            "rule90_singleton_dyadic_variance": "V_k=1 for every k>=1"}


def folding_checks() -> dict:
    cases = 0
    for state in range(1 << 9):
        occupied = {i - 4 for i in range(9) if state & (1 << i)}
        for width in (2, 3, 4):
            folded, adjacent = moments(occupied, width)
            output = physical_step(occupied)
            assert moments(output, width)[0] == next_fold(folded, adjacent)
            folded_bits = sum(bit << i for i, bit in enumerate(folded))
            linear_output = moments(physical_step(occupied, 90), width)[0]
            assert sum(bit << i for i, bit in enumerate(linear_output)) == independent_ring(folded_bits, width, 90)
            cases += 1
    rows = [{0}]
    for _ in range(64):
        rows.append(physical_step(rows[-1]))
    first_fold_failure = None
    for time in range(64):
        folded, _ = moments(rows[time], 2)
        predicted = independent_ring(sum(bit << i for i, bit in enumerate(folded)), 2, 30)
        actual = sum(bit << i for i, bit in enumerate(moments(rows[time + 1], 2)[0]))
        if predicted != actual:
            first_fold_failure = {"entering_time": time, "output_time": time + 1,
                                  "predicted_fold_bits": predicted, "actual_fold_bits": actual}
            break
    assert first_fold_failure == {"entering_time": 1, "output_time": 2,
                                  "predicted_fold_bits": 1, "actual_fold_bits": 2}
    seen = {}
    witness = None
    for time in range(64):
        current = moments(rows[time], 2)
        following = moments(rows[time + 1], 2)
        key = time % 8, current
        if key in seen and seen[key][1] != following:
            before = seen[key][0]
            witness = {"width": 2, "phase_modulus": 8, "times": [before, time],
                       "common_moments": current, "next_moments": [seen[key][1], following],
                       "second_next_fold": [moments(rows[before + 2], 2)[0], moments(rows[time + 2], 2)[0]],
                       "current_physical_centers": [int(0 in rows[before]), int(0 in rows[time])],
                       "second_next_physical_centers": [int(0 in rows[before + 2]), int(0 in rows[time + 2])],
                       "physical_rows": [row_certificate(rows[t], t)
                                         for t in range(time + 3)]}
            break
        seen[key] = time, following
    assert witness is not None and witness["times"] == [2, 10]
    assert witness["second_next_fold"] == [(1, 1), (0, 0)]
    assert witness["current_physical_centers"] == [0, 0]
    assert witness["second_next_physical_centers"] == [1, 0]
    return {"finite_row_identity_cases": cases, "first_parity_fold_failure": first_fold_failure,
            "adjacent_correlation_closure_witness": witness}


def cylinder_checks() -> dict:
    rows = [{0}]
    for _ in range(64):
        rows.append(physical_step(rows[-1]))
    reports = []
    for width in (1, 2, 3, 4, 8, 16):
        state, orbit, seen = 1, [], {}
        while state not in seen:
            seen[state] = len(orbit)
            orbit.append(state)
            state = independent_ring(state, width, 30)
        onset = seen[state]
        period = len(orbit) - onset
        differences = []
        for time in range(65):
            index = time if time < len(orbit) else onset + (time - onset) % period
            center = orbit[index] & 1
            if time < width:
                assert center == int(0 in rows[time])
            if center != int(0 in rows[time]):
                differences.append(time)
        reports.append({"width": width, "onset": onset, "period": period,
                        "retained_orbit_records": len(orbit), "truth_cell_updates": width * len(orbit),
                        "first_center_divergence_through_64": differences[0] if differences else None})
        if width % 2 == 0:
            checkerboard = sum(1 << i for i in range(0, width, 2))
            assert independent_ring(checkerboard, width, 30) == checkerboard
    assert [r["period"] for r in reports] == [1, 1, 1, 8, 40, 6016]
    return {"singleton_cylinders": reports, "center_transfer_guarantee": "0<=time<width"}


def front_checks() -> dict:
    cases, width, horizon = 0, 42, 8
    for background in (0, (1 << width) - 1, sum(1 << i for i in range(0, width, 2))):
        for error in range(1, 8):
            shifted = error << (width // 2 - 1)
            a, b = background, background ^ shifted
            initial_right = shifted.bit_length() - 1
            for time in range(horizon + 1):
                difference = a ^ b
                assert difference.bit_length() - 1 == initial_right + time
                assert difference & 1 == 0 and difference >> (width - 1) == 0
                a = independent_ring(a, width, 30)
                b = independent_ring(b, width, 30)
                cases += 1
    return {"localized_difference_front_cases": cases, "time_horizon": horizon,
            "proved_right_front_speed": 1,
            "scope": "finite perturbations of the same evolving background on the infinite line"}


def comparison_svg() -> None:
    cell, width, steps = 6, 33, 32
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="450" height="460" viewBox="0 0 450 460">',
             '<rect width="450" height="460" fill="white"/>']
    for panel, rule in enumerate((90, 30)):
        physical, ring = {0}, 1
        for side in range(2):
            x0, y0 = 12 + side * 222, 28 + panel * 224
            title = f'Rule {rule}: ' + ('infinite singleton' if side == 0 else 'width-8 cylinder repeated')
            parts.append(f'<text x="{x0}" y="{y0 - 10}" font-family="sans-serif" font-size="11">{title}</text>')
            source, cyclic = physical.copy(), ring
            for time in range(steps + 1):
                for j, position in enumerate(range(-16, 17)):
                    value = int(position in source) if side == 0 else (cyclic >> (position % 8)) & 1
                    if value:
                        parts.append(f'<rect x="{x0 + j * cell}" y="{y0 + time * cell}" width="6" height="6" fill="#17233c"/>')
                source, cyclic = physical_step(source, rule), independent_ring(cyclic, 8, rule)
            parts.append(f'<rect x="{x0 + 16 * cell}" y="{y0}" width="6" height="198" fill="none" stroke="#d9534f" stroke-width="0.7"/>')
    parts.append('</svg>')
    (ROOT / "cylinder-comparison.svg").write_text('\n'.join(parts) + '\n')


def main() -> None:
    result = {"status": "PASS", "schema": "rule30.cylinder-linear-lift.v1", "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "local": local_checks(), "doubling": doubling_checks(), "folding": folding_checks(),
              "cylinders": cylinder_checks(), "universality_front": front_checks()}
    comparison_svg()
    result["figure_sha256"] = hashlib.sha256((ROOT / "cylinder-comparison.svg").read_bytes()).hexdigest()
    (ROOT / "verification.json").write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({"status": "PASS", "ring_truth_cases": result["local"]["ring_truth_cases"],
                      "moment_closure_witness_times": result["folding"]["adjacent_correlation_closure_witness"]["times"],
                      "cylinders": result["cylinders"]["singleton_cylinders"]}, indent=2))


if __name__ == "__main__":
    main()
