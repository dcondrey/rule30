"""Reproducible termination-route tests on seed-generated Newton supports."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from closure import avoidance_closure, verify_closure
from supports import driven_supports
from verify import classify, numbered_block, numbered_rows


HERE = Path(__file__).resolve().parent


def cutoff_counterexample(cutoff: int) -> dict:
    width = 2 * cutoff + 5
    first = 1 << (width - 1)
    second = first | (1 << (width - 3))
    horizon = cutoff + 2
    a = driven_supports(first, horizon)
    b = driven_supports(second, horizon)
    retained = lambda cone, j: frozenset(k for k in cone.rows[j] if k <= cutoff)
    assert all(retained(a, j) == retained(b, j) == frozenset() for j in (width - 1, width))
    assert retained(a, width + 1) == frozenset()
    assert retained(b, width + 1) == frozenset((cutoff,))
    assert a.cell(horizon, cutoff + 1) == 0
    assert b.cell(horizon, cutoff + 1) == 1
    comparisons = 0
    for seed, cone in ((first, a), (second, b)):
        for time, row in enumerate(numbered_rows(seed, horizon)):
            for depth in (width - 1, width, width + 1):
                relative = time - cone.origins[depth]
                if 0 <= relative <= cutoff:
                    position = width + time - depth
                    actual = row[position - 1] if position <= len(row) else 0
                    expected = int(seed == second and depth == width + 1 and relative == cutoff)
                    assert actual == expected and cone.cell(time, position) == actual
                    comparisons += 1
    return {
        "cutoff": cutoff,
        "seed_width": width,
        "first_seed": first,
        "second_seed": second,
        "old_pair_projection": [[], []],
        "new_first_projection": [],
        "new_second_projection": [cutoff],
        "numbered_rule_ray_comparisons": comparisons,
        "scope": "Failure of fixed-cutoff transition congruence; not restricted to unresolved seeds.",
    }


def quiet_reduction() -> dict:
    cones = 0
    for tail in range(16):
        row = 4 | (tail << 4)
        outer = row << 1
        oracle_inner = list(numbered_rows(row, 4))
        oracle_outer = list(numbered_rows(outer, 4))
        for phase, wall in enumerate((0, 0, 0, 1)):
            assert row == sum(bit << i for i, bit in enumerate(oracle_inner[phase]))
            assert outer == sum(bit << i for i, bit in enumerate(oracle_outer[phase]))
            assert outer >> 1 == row
            assert outer & 1 == wall
            inner_next = ((row << 1) | wall) ^ (row | (row >> 1))
            outer_next = ((outer << 1) | wall) ^ (outer | (outer >> 1))
            assert outer_next >> 1 == inner_next
            assert outer_next & 1 == (0, 0, 0, 1)[(phase + 1) % 4]
            row, outer = inner_next, outer_next
        assert row == sum(bit << i for i, bit in enumerate(oracle_inner[4]))
        assert outer == sum(bit << i for i, bit in enumerate(oracle_outer[4]))
        assert row & 15 in (4, 12) and outer & 15 == 8
        cones += 1
    for tail in range(16):
        row = 12 | (tail << 4)
        if tail & 3:
            continue
        outer = row << 1
        oracle_inner = list(numbered_rows(row, 4))
        oracle_outer = list(numbered_rows(outer, 4))
        for phase, wall in enumerate((0, 0, 0, 1)):
            assert row == sum(bit << i for i, bit in enumerate(oracle_inner[phase]))
            assert outer == sum(bit << i for i, bit in enumerate(oracle_outer[phase]))
            assert outer >> 1 == row and outer & 1 == wall
            row = ((row << 1) | wall) ^ (row | (row >> 1))
            outer = ((outer << 1) | wall) ^ (outer | (outer >> 1))
            assert outer >> 1 == row
            assert outer & 1 == (0, 0, 0, 1)[(phase + 1) % 4]
        assert row == sum(bit << i for i, bit in enumerate(oracle_inner[4]))
        assert outer == sum(bit << i for i, bit in enumerate(oracle_outer[4]))
        assert row & 15 == 4 and outer & 15 == 8
        cones += 1
    seed = 552
    cone = driven_supports(seed, 12)
    result = classify(cone)
    assert result["status"] == "never_enters_K" and result["avoidance_certificate_time"] == 12
    inner = [cone.prefix(time, cone.seed.bit_length() + time) >> 1 for time in (0, 4, 8, 12)]
    assert inner == [276, 4100, 70468, 1078292]
    depths = []
    for row in inner:
        layers = 0
        while row & 127 == 4:
            layers += 1
            row >>= 7
        depths.append(layers)
    assert depths == [0, 1, 0, 0]
    return {"complete_quiet_cones": cones, "negative_seed": seed,
            "inner_block_rows": inner, "relay_depths": depths,
            "avoidance_certificate_time": 12}


def main() -> None:
    cutoffs = [cutoff_counterexample(c) for c in (0, 1, 2, 3, 4, 7, 8, 9, 15, 16, 17, 33)]
    closures = []
    measured_prefix = driven_supports(8, 8).prefix(8, 16)
    assert measured_prefix == 2088
    for prefix, width, budget in ((measured_prefix, 16, 15), (measured_prefix, 16, 14), (8, 4, 16)):
        result = avoidance_closure(prefix, width, budget)
        if result.status == "certified_avoidance":
            verify_closure(result)
        for source, exterior, target in result.escape_path:
            assert numbered_block(source, exterior, width)[0] == target
        closures.append({"prefix": prefix, "width": width, "state_budget": budget,
                         "status": result.status, "states": sorted(result.states),
                         "abstract_escape_path": result.escape_path})
    assert [c["status"] for c in closures] == ["certified_avoidance", "state_budget", "abstract_escape"]
    cone = driven_supports(8, 138)
    assert 128 in cone.rows[13]
    quiet = quiet_reduction()
    report = {
        "status": "passed",
        "scope": "Fixed-cutoff obstruction, conditional quiet reduction, and sound finite avoidance certificates; no total decider.",
        "cutoff_controls": cutoffs,
        "quiet_reduction": quiet,
        "closure_controls": closures,
        "post_capture_high_coefficient": {"seed": 8, "absolute_depth": 13,
                                          "tail_origin": 10, "nonzero_coefficient": 128},
        "sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                   for name in ("RESULTS.md", "supports.py", "verify.py", "closure.py", "termination.py", "test_supports.py")},
    }
    (HERE / "termination-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "cutoff_controls": len(cutoffs),
                      "quiet_cones": quiet["complete_quiet_cones"],
                      "closure_controls": [{"status": c["status"], "states": len(c["states"])} for c in closures]}, indent=2))


if __name__ == "__main__":
    main()
