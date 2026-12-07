from __future__ import annotations

import importlib.util
import json
from pathlib import Path


repo = Path(__file__).resolve().parents[5]
oracle_path = repo / "experiments/rule30/right-response-target/check_targets.py"
spec = importlib.util.spec_from_file_location("existing_exact_oracle", oracle_path)
assert spec is not None and spec.loader is not None
oracle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oracle)


def step(y: int, boundary: int, rule: int = 30) -> int:
    result = oracle.step_table(y, boundary, rule)
    assert result == oracle.step_packed(y, boundary, rule)
    return result


def raw_descriptor(y: int) -> tuple[int | None, int, int]:
    if y == 0:
        return None, 0, 0
    v = (y & -y).bit_length() - 1
    a = 0
    z = y >> v
    while z & 1:
        a += 1
        z >>= 1
    return v, a, (y >> (v + a + 1)) & 1


def descriptor(y: int, bound: int = 3) -> tuple[int, int, int]:
    v, a, e = raw_descriptor(y)
    return bound if v is None else min(v, bound), min(a, bound), e


structured_cases = 0
for a in (1, 2, 3, 8, 31, 127):
    for e in (0, 1):
        for tail in (0, 1, 18, 2354):
            y = (1 << a) - 1 | e << (a + 1) | tail << (a + 2)
            assert raw_descriptor(step(y, 1))[0] == a + e
            structured_cases += 1
even_seeds = (2, 6, 10, 14, 2**128, 2**128 + 2, 2**128 + 4)
for y in even_seeds:
    v = raw_descriptor(y)[0]
    assert v is not None
    assert raw_descriptor(step(y, 1))[0] == (1 if v == 1 else 0)
    assert raw_descriptor(step(y, 0))[0] == v - 1

repeat_counts = (1, 2, 3, 8, 31, 127)
for m in repeat_counts:
    y = ((1 << (3 * m)) - 1) // 7
    assert raw_descriptor(y) == (0, 1, 0)
    assert step(y, 0) == (1 << (3 * m - 1)) - 1
    assert step(y, 1) == (1 << (3 * m - 1)) - 2
    assert raw_descriptor(step(y, 1)) == (1, 3 * m - 2, 0)
    A = 3 * m - 1
    for a in (0, 1):
        for b in (0, 1):
            expected = (1 << A) + ((1 - b) if a == 0 else (3 - b))
            assert step(step(y, a), b) == expected
    for r in sorted({0, A - 2, A - 1, A, A + 1}):
        z = 1 << A
        for k in range(r):
            assert (z & 1) == int(k >= A)
            z = step(z, 0)
        assert (step(z, 1) & 1) == int(r <= A - 2)

failures = []
for y in range(10):
    for x in range(y):
        if descriptor(x) == descriptor(y) and descriptor(step(x, 1)) != descriptor(step(y, 1)):
            failures.append([x, y])
assert failures == [[1, 9]]
histories = []
responses = []
for seed in (1, 9):
    y = seed
    rows = []
    masked = []
    for t in range(6):
        boundary = (1, 0)[t % 2]
        rows.append(y)
        masked.append((1 - boundary) * (y & 1))
        y = step(y, boundary)
    histories.append(rows)
    responses.append(masked)
assert histories == [[1, 2, 7, 8, 28, 39], [9, 30, 35, 116, 150, 498]]
assert [t for t in range(6) if responses[0][t] != responses[1][t]] == [5]
assert step(7, 1, 30) == 8
assert step(7, 1, 90) == 12
for prefix in (2, 6):
    assert step(prefix, 1) % 4 == 2
constant_one_rows = [8]
for _ in range(6):
    constant_one_rows.append(step(constant_one_rows[-1], 1))
assert constant_one_rows == [8, 29, 36, 127, 128, 449, 610]
assert constant_one_rows[5] & 1

out = {
    "scope": "Universal run formulas have written proofs; calculations verify structured cases and a precise finite-descriptor refutation, not P1.",
    "structured_odd_cases": structured_cases,
    "even_boundary_cases": len(even_seeds),
    "repeat_100_family_cases": repeat_counts,
    "two_update_composition_cases": 4 * len(repeat_counts),
    "zero_burst_threshold_cases_per_family": "r in {0,A-2,A-1,A,A+1}, duplicate values removed",
    "drive": "10",
    "phase": 0,
    "clip_bound": 3,
    "all_closure_failure_pairs_with_max_seed_at_most_9": failures,
    "raw_source_descriptors": [raw_descriptor(1), raw_descriptor(9)],
    "raw_next_descriptors": [raw_descriptor(2), raw_descriptor(30)],
    "histories": histories,
    "masked_responses": responses,
    "first_masked_difference": 5,
    "constant_one_cap_arbitrary_exterior_cases": 2,
    "constant_one_false_bound5_witness": constant_one_rows,
    "rule90_control": {"seed": 7, "boundary": 1, "rule30_output": 8, "rule90_output": 12},
}
Path(__file__).with_name("run_stack_checks.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps(out, indent=2))
