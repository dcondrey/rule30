from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path


def bit_rule(a: int, b: int, c: int, rule: int = 30) -> int:
    return (rule >> (4 * a + 2 * b + c)) & 1


def finite_step(row: set[int], rule: int = 30) -> set[int]:
    if not row:
        return set()
    return {
        i
        for i in range(min(row) - 1, max(row) + 2)
        if bit_rule(int(i - 1 in row), int(i in row), int(i + 1 in row), rule)
    }


def signed_coefficients(x: set[int], y: set[int], i: int) -> tuple[int, int, int]:
    return (
        1 - 2 * int(i in y or i + 1 in y),
        (1 - 2 * int(i - 1 in x)) * (1 - int(i + 1 in y)),
        (1 - 2 * int(i - 1 in x)) * (1 - int(i in x)),
    )


def linear_step(v: set[int], x: set[int], y: set[int]) -> set[int]:
    if not v:
        return set()
    return {
        i
        for i in range(min(v) - 1, max(v) + 2)
        if (i - 1 in v)
        ^ ((i + 1 not in x) and (i in v))
        ^ ((i not in y) and (i + 1 in v))
    }


def variation(x: set[int], y: set[int]) -> int:
    signs = [int(i in y) - int(i in x) for i in sorted(x ^ y)]
    return sum(a != b for a, b in zip(signs, signs[1:]))


def matrix_product(
    a: tuple[int, int, int, int], b: tuple[int, int, int, int]
) -> tuple[int, int, int, int]:
    return tuple(
        (a[2 * r] & b[c]) ^ (a[2 * r + 1] & b[2 + c])
        for r in range(2)
        for c in range(2)
    )


def minor(d: set[int], v: set[int], i: int, j: int) -> int:
    return int((i in d and j in v) ^ (j in d and i in v))


def adjacent_minor_terms(
    d: set[int], v: set[int], i: int, b: tuple[int, int], c: tuple[int, int]
) -> tuple[int, ...]:
    return (
        minor(d, v, i - 1, i),
        b[1] & minor(d, v, i - 1, i + 1),
        c[1] & minor(d, v, i - 1, i + 2),
        ((b[0] & b[1]) ^ c[0]) & minor(d, v, i, i + 1),
        b[0] & c[1] & minor(d, v, i, i + 2),
        c[0] & c[1] & minor(d, v, i + 1, i + 2),
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for values in itertools.product((0, 1), repeat=6):
        xl, xc, xr, yl, yc, yr = values
        d = (xl ^ yl, xc ^ yc, xr ^ yr)
        expected = bit_rule(xl, xc, xr) ^ bit_rule(yl, yc, yr)
        assert expected == (d[0] ^ ((1 ^ xr) & d[1]) ^ ((1 ^ yc) & d[2]))
        ds = (yl - xl, yc - xc, yr - xr)
        signed = (1 - 2 * (yc | yr)) * ds[0]
        signed += (1 - 2 * xl) * (1 - yr) * ds[1]
        signed += (1 - 2 * xl) * (1 - xc) * ds[2]
        assert signed == bit_rule(yl, yc, yr) - bit_rule(xl, xc, xr)
    matrix_cases = 0
    for values in itertools.product((0, 1), repeat=9):
        xl, xc, xr, yl, yc, yr, vl, vc, vr = values
        product_upper = (yc & vr) ^ (vc & xr)
        off_diagonal = vl ^ vc ^ vr ^ product_upper
        assert off_diagonal == (vl ^ ((1 ^ xr) & vc) ^ ((1 ^ yc) & vr))
        matrix_cases += 1
    idempotence_cases = 0
    conjugacy_cases = 0
    for x, y, v in itertools.product((0, 1), repeat=3):
        m = (y, v, 0, x)
        defect = tuple(a ^ b for a, b in zip(matrix_product(m, m), m))
        assert defect == (0, v & (1 ^ x ^ y), 0, 0)
        idempotence_cases += 1
        u = (1, v, 0, 1)
        assert matrix_product(matrix_product(u, (y, 0, 0, x)), u) == (
            y, v & (x ^ y), 0, x
        )
        conjugacy_cases += 1
    commutator_cases = 0
    for x, y, v, xx, yy, vv in itertools.product((0, 1), repeat=6):
        m, n = (y, v, 0, x), (yy, vv, 0, xx)
        commutator = tuple(
            a ^ b for a, b in zip(matrix_product(m, n), matrix_product(n, m))
        )
        assert commutator == (0, ((x ^ y) & vv) ^ ((xx ^ yy) & v), 0, 0)
        commutator_cases += 1

    adjacent_minor_cases = 0
    for values in itertools.product((0, 1), repeat=12):
        b0, b1, c0, c1 = values[:4]
        d = {i - 1 for i, bit in enumerate(values[4:8]) if bit}
        v = {i - 1 for i, bit in enumerate(values[8:12]) if bit}
        outputs = []
        for u in (d, v):
            outputs.append((
                int(-1 in u) ^ (b0 & int(0 in u)) ^ (c0 & int(1 in u)),
                int(0 in u) ^ (b1 & int(1 in u)) ^ (c1 & int(2 in u)),
            ))
        dd, vv = outputs
        expected = (dd[0] & vv[1]) ^ (dd[1] & vv[0])
        terms = adjacent_minor_terms(d, v, 0, (b0, b1), (c0, c1))
        assert expected == sum(terms) % 2
        adjacent_minor_cases += 1

    rows = [{0}]
    packed = 1
    for t in range(15):
        unpacked = {i - t for i in range(2 * t + 1) if (packed >> i) & 1}
        assert rows[t] == unpacked
        if t < 14:
            rows.append(finite_step(rows[-1]))
            packed = (packed << 2) ^ ((packed << 1) | packed)

    before = variation(rows[0], rows[3])
    after = variation(rows[1], rows[4])
    assert (before, after) == (0, 2)
    assert rows[3] - rows[0] == {-3, -2, 1, 2, 3}
    assert rows[4] - rows[1] == {-4, -3, 4}
    assert rows[1] - rows[4] == {-1, 1}
    assert all((0 in rows[t]) == (0 in rows[t + 3]) for t in (0, 1))
    assert variation({i + 1 for i in rows[0]}, {i + 1 for i in rows[3]}) == before

    idempotent_initial = {-3}
    idempotent_next = linear_step(idempotent_initial, rows[0], rows[3])
    assert rows[0] ^ rows[3] == {-3, -2, 1, 2, 3}
    assert idempotent_next == {-4, -3, -2}
    assert rows[1] ^ rows[4] == {-4, -3, -1, 1, 4}
    failed_sites = []
    for t, v in enumerate((idempotent_initial, idempotent_next)):
        for i in range(-4, 5):
            m = (int(i in rows[t + 3]), int(i in v), 0, int(i in rows[t]))
            if matrix_product(m, m) != m:
                assert t == 1
                failed_sites.append(i)
            actual = (
                int(i in rows[t + 3]),
                int(i in rows[t + 3] ^ rows[t]),
                0,
                int(i in rows[t]),
            )
            assert matrix_product(actual, actual) == actual
        assert 0 not in v
    assert failed_sites == [-2]
    nilpotent = (int(-2 in rows[4]), int(-2 in idempotent_next), 0, int(-2 in rows[1]))
    assert nilpotent == (0, 1, 0, 0)
    assert matrix_product(nilpotent, nilpotent) == (0, 0, 0, 0)
    assert matrix_product((1, 1, 0, 0), (1, 0, 0, 0)) != matrix_product(
        (1, 0, 0, 0), (1, 1, 0, 0)
    )

    paths = [
        [signed_coefficients(rows[0], rows[8], 1)[2], signed_coefficients(rows[1], rows[9], 2)[0]],
        [signed_coefficients(rows[0], rows[8], 3)[0], signed_coefficients(rows[1], rows[9], 2)[2]],
    ]
    assert paths == [[-1, -1], [1, -1]]
    assert [int(0 in rows[t]) for t in range(3)] == [1, 1, 0]
    assert all((0 in rows[t]) == (0 in rows[t + 8]) for t in range(3))
    for gauge in itertools.product((-1, 1), repeat=4):
        start, middle_a, middle_b, end = gauge
        pa = (middle_a * paths[0][0] * start) * (end * paths[0][1] * middle_a)
        pb = (middle_b * paths[1][0] * start) * (end * paths[1][1] * middle_b)
        assert pa == -pb

    minor_initial_d = rows[0] ^ rows[8]
    minor_next_d = rows[1] ^ rows[9]
    minor_initial_v = {-8, -7}
    minor_next_v = linear_step(minor_initial_v, rows[0], rows[8])
    assert minor_initial_d == {-8, -7, -4, 1, 2, 8}
    assert minor_next_d == {-9, -8, -6, -5, -4, -3, 1, 3, 7, 8, 9}
    assert minor_next_d == linear_step(minor_initial_d, rows[0], rows[8])
    assert minor_next_v == {-9, -8, -6}
    adjacent_supports = []
    for t, (d, v) in enumerate((
        (minor_initial_d, minor_initial_v), (minor_next_d, minor_next_v)
    )):
        assert v <= d
        adjacent_supports.append([
            i for i in range(min(d | v) - 1, max(d | v) + 1)
            if minor(d, v, i, i + 1)
        ])
        assert 0 in rows[t] and 0 in rows[t + 8] and 0 not in v
        assert all(minor(d, set(), i, i + 1) == 0 for i in range(-10, 11))
    assert adjacent_supports == [[], [-6]]
    source_terms = adjacent_minor_terms(
        minor_initial_d, minor_initial_v, -6,
        (int(-5 not in rows[0]), int(-4 not in rows[0])),
        (int(-6 not in rows[8]), int(-5 not in rows[8])),
    )
    assert source_terms == (0, 0, 1, 0, 0, 0)
    assert minor(minor_initial_d, minor_initial_v, -7, -4) == 1
    assert -5 not in rows[8]
    assert linear_step(set(), rows[0], rows[8]) == set()

    v = {-4, -3, 2}
    trace = []
    for t in range(9):
        trace.append(int(0 in v))
        if t < 8:
            v = linear_step(v, rows[t], rows[t + 4])
    assert trace == [0] * 8 + [1]
    actual = rows[4] ^ rows[0]
    for t in range(9):
        assert actual == rows[t + 4] ^ rows[t]
        if t < 8:
            actual = linear_step(actual, rows[t], rows[t + 4])

    mirror = {-1, 1}
    for _ in range(33):
        assert 0 not in mirror
        assert mirror == {-i for i in mirror}
        mirror = finite_step(mirror, 90)

    root = Path(__file__).resolve().parent
    result = {
        "verified": True,
        "claim_scope": "Exact local identities and finite counterexamples; late observability remains open",
        "local_secant_cases": 64,
        "matrix_cases": matrix_cases,
        "matrix_idempotence_cases": idempotence_cases,
        "matrix_commutator_cases": commutator_cases,
        "adjacent_minor_evolution_cases": adjacent_minor_cases,
        "common_conjugacy_cases": conjugacy_cases,
        "independent_singleton_rows": 15,
        "variation": [before, after],
        "opposite_path_edges": paths,
        "gauge_cases": 16,
        "extreme_mode": {"lag": 4, "support": [-4, -3, 2], "center_through_time_8": trace},
        "idempotence_failure": {
            "lag": 3,
            "initial_support": sorted(idempotent_initial),
            "next_support": sorted(idempotent_next),
            "initial_matrices_idempotent": True,
            "next_nonidempotent_sites": failed_sites,
            "matrix_at_minus_two": list(nilpotent),
            "center_agreement_times": [0, 1],
        },
        "adjacent_minor_closure_failure": {
            "lag": 8,
            "initial_discrepancy_support": sorted(minor_initial_d),
            "next_discrepancy_support": sorted(minor_next_d),
            "initial_test_support": sorted(minor_initial_v),
            "next_test_support": sorted(minor_next_v),
            "nonzero_adjacent_minor_left_sites": adjacent_supports,
            "next_minor_at_minus_six_terms": list(source_terms),
            "source_pair": [-7, -4],
            "individual_idempotence_at_both_times": True,
            "same_initial_adjacent_state_as_zero_solution": True,
            "actual_center_words": [[1, 1], [1, 1]],
            "test_center_word": [0, 0],
        },
        "rule90_reflection_control_steps": 33,
        "sha256": {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (root / "RESULTS.md", root / "verify.py")
        },
    }
    if args.write:
        (root / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
