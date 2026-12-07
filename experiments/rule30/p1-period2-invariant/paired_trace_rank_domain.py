#!/usr/bin/env python3
"""Controls for the marked-pair causal budget, with Rule 90 sharpness."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def step(row: set[int], rule: int) -> set[int]:
    if not row:
        return set()
    return {i for i in range(min(row) - 1, max(row) + 2)
            if (rule >> (4 * ((i - 1) in row)
                         + 2 * (i in row) + ((i + 1) in row))) & 1}


def orbit(row: set[int], rule: int, count: int) -> list[set[int]]:
    rows = []
    for _ in range(count):
        rows.append(row)
        row = step(row, rule)
    return rows


def generate() -> dict:
    frozen = json.loads(Path(__file__).with_name("trace_left_edge.json").read_text())
    interval_controls = pin_controls = 0
    records = []
    for entry in frozen["bounds"]:
        horizon = entry["maximum_common_prefix_different_left_edges"]
        seeds = [{i - 8 for i in range(17) if row & (1 << i)}
                 for row in entry["witness_rows_in_radius8_packing"]]
        histories = [orbit(seed, 30, horizon + 1) for seed in seeds]
        x, z = histories
        assert all((0 in x[t]) == (0 in z[t]) for t in range(horizon))
        assert (0 in x[horizon]) != (0 in z[horizon])
        a = min(min(seed) for seed in seeds)
        assert min(seeds[0]) != min(seeds[1])
        gated = [int(0 not in x[t] and ((1 in x[t]) != (1 in z[t])))
                 for t in range(horizon)]
        for t in range(horizon - 1):
            assert gated[t] == int((-1 in x[t]) != (-1 in z[t]))
            assert min(x[t]) == min(seeds[0]) - t
            assert min(z[t]) == min(seeds[1]) - t
            pin_controls += 1
        intervals = []
        for start in range(max(0, a + 1), horizon):
            stop = 2 * start - a
            # The last use of the center rule reads center[stop].
            if stop >= horizon:
                break
            events = sum(gated[start:stop])
            assert events >= 1
            intervals.append([start, stop, events])
            interval_controls += 1
        records.append({"radius": entry["radius"], "a": a,
                        "equal_prefix_length": horizon, "intervals": intervals})

    x, z = orbit({-1}, 90, 256), orbit({1}, 90, 256)
    assert all((0 in left) == (0 in right) for left, right in zip(x, z))
    events = [t for t in range(256) if (1 in x[t]) != (1 in z[t])]
    expected = [(1 << k) - 2 for k in range(1, 9)]
    assert events == expected
    sharp_intervals = []
    for power in range(7):
        start, stop = (1 << (power + 1)) - 1, (1 << (power + 2)) - 1
        hits = [t for t in events if start <= t < stop]
        assert hits == [stop - 1]
        sharp_intervals.append([start, stop, hits[0]])
    # A common singleton background keeps the Rule 90 traces equal by
    # linearity and reflection, but invalidates the Rule 30 gate identity.
    y, w = orbit({-1, 0}, 90, 16), orbit({0, 1}, 90, 16)
    assert all((0 in left) == (0 in right) for left, right in zip(y, w))
    assert int((-1 in y[0]) != (-1 in w[0])) == 1
    assert int(0 not in y[0] and ((1 in y[0]) != (1 in w[0]))) == 0
    # Explicit finite-prefix placement behind the rank no-go argument.
    far = [orbit(seed, 30, 33) for seed in ({100}, {101})]
    assert all(0 not in row for history in far for row in history)
    return {
        "schema": "rule30-paired-trace-rank-domain-v1",
        "scope": "Symbolic rank no-go and causal-budget controls; LE remains open",
        "rule30_pin_controls": pin_controls,
        "rule30_interval_controls": interval_controls,
        "retained_pairs": records,
        "rule90_events": events,
        "rule90_sharp_intervals": sharp_intervals,
        "rule90_gate_negative_control": {"time": 0, "left_difference": 1,
                                         "wrong_gated_right_difference": 0},
        "translated_zero_prefix_control_length": 33,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--output", type=Path)
    group.add_argument("--verify", type=Path)
    args = parser.parse_args()
    result = generate()
    if args.verify:
        assert json.loads(args.verify.read_text()) == result
        print("PASS marked intervals, Rule 90 sharpness, gate negative control")
    else:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in (
        "rule30_pin_controls", "rule30_interval_controls", "rule90_events",
        "rule90_gate_negative_control")}, indent=2))


if __name__ == "__main__":
    main()
