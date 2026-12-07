#!/usr/bin/env python3
"""Independent scalar verification of the paired-front certificate."""
from __future__ import annotations

import copy
import json
import sys
from collections import deque
from pathlib import Path


def local(a: int, b: int, c: int) -> int:
    return (30 >> (4 * a + 2 * b + c)) & 1


def full_step(row: set[int]) -> set[int]:
    return {i for i in range(min(row) - 1, max(row) + 2)
            if local(int(i - 1 in row), int(i in row), int(i + 1 in row))}


def driven_step(row: set[int], time: int) -> set[int]:
    return {i for i in range(1, max(row, default=0) + 2)
            if local(time & 1 if i == 1 else int(i - 1 in row),
                     int(i in row), int(i + 1 in row))}


def verify_shield(cert: dict) -> None:
    assert (cert["seed"], cert["width"], cert["start_time"], cert["phases"]) == (268, 24, 8, 4)
    row = {3, 4, 9}
    for time, encoded in enumerate(cert["initial_rows"]):
        assert sum(1 << (i - 1) for i in row) == encoded
        row = driven_step(row, time)
    assert len(cert["initial_rows"]) == 9
    states, edges = cert["states"], cert["edges"]
    assert len(states) == len(edges) == 1848
    assert len({tuple(s) for s in states}) == len(states)
    assert states[0] == [0, cert["initial_rows"][8] & ((1 << 24) - 1)]
    for index, (phase, value) in enumerate(states):
        assert 0 <= phase < 4 and 0 <= value < (1 << 24)
        assert (value & 1) == phase // 2
        cells = {i for i in range(1, 25) if value & (1 << (i - 1))}
        assert len(edges[index]) == 2
        for exterior in (0, 1):
            output = 0
            for i in range(1, 25):
                a = phase & 1 if i == 1 else int(i - 1 in cells)
                b = int(i in cells)
                c = exterior if i == 24 else int(i + 1 in cells)
                output |= local(a, b, c) << (i - 1)
            assert states[edges[index][exterior]] == [(phase + 1) % 4, output]
    seen, todo = {0}, deque([0])
    while todo:
        for target in edges[todo.popleft()]:
            if target not in seen:
                seen.add(target)
                todo.append(target)
    assert len(seen) == len(states)


def value_at(column: int, time: int) -> int:
    index = time if time < 4 else 4 + (time - 4) % 4
    return (column >> index) & 1


def verify_left(cert: dict, shield: dict) -> None:
    states = cert["states"]
    assert (cert["preperiod"], cert["period"], len(states)) == (11, 7, 18)
    r = lambda t: (shield["initial_rows"][t] & 1) if t < 8 else (t % 4) // 2
    assert [r(t) for t in range(8)] == [0, 0, 0, 1, 0, 0, 1, 1]
    assert all(r(t) == r(t + 4) for t in range(4, 12))
    assert [t for t in range(8) if not (t & 1) and r(t) != r(t + 4)] == [2]
    center = sum((t & 1) << t for t in range(8))
    left = 0
    for t in range(8):
        candidates = [a for a in (0, 1) if local(a, t & 1, r(t)) == ((t + 1) & 1)]
        assert len(candidates) == 1
        left |= candidates[0] << t
    assert states[0] == [center, left]
    for index, (previous, current) in enumerate(states):
        following = states[index + 1 if index + 1 < len(states) else 11]
        new = 0
        for t in range(8):
            candidates = [a for a in (0, 1)
                          if local(a, value_at(current, t), value_at(previous, t))
                          == value_at(current, t + 1)]
            assert len(candidates) == 1
            new |= candidates[0] << t
        assert following == [current, new]
        assert all(value_at(current, t) == value_at(current, t + 4) for t in range(3, 12))
    assert cert["initial_left_prefix"] == "10101000101"
    assert cert["initial_left_period"] == "1110011"
    assert "".join(str(v & 1) for _, v in states) == cert["initial_left_prefix"] + cert["initial_left_period"]


def fronts(x: set[int], z: set[int]):
    difference = x ^ z
    left, right = [i for i in difference if i < 0], [i for i in difference if i > 0]
    return -max(left) if left else None, min(right) if right else None


def verify_families(result: dict) -> dict:
    count = return_checks = lag_checks = cocycle_checks = 0
    prefix, periodic = "10101000101", "1110011"
    for record in result["family_controls"]:
        m = record["depth"]
        assert m == 25 + 7 * record["k"]
        word = (prefix + periodic * (m // 7 + 2))[:m]
        row = {-(j + 1) for j, bit in enumerate(word) if bit == "1"} | {3, 4, 9}
        assert min(row) == -m
        assert sum(1 << (i + m) for i in row) == int(record["seed_packed_origin_minus_depth"])
        history = []
        for _ in range(m + 10):
            history.append(row)
            edge = max(row)
            assert ((edge - 1) in row) == ((edge - 2) in row)
            row = full_step(row)
        center = [int(0 in row) for row in history]
        deviation = next(t for t, bit in enumerate(center) if bit != (t & 1))
        horizon = next(t for t in range(len(center) - 4) if center[t] != center[t + 4])
        assert deviation == record["first_center_deviation"] == m + 1
        assert horizon == record["first_pair_mismatch"] == m - 3
        assert list(fronts(history[2], history[6])) == record["fronts_at_2"] == [1, 1]
        assert list(fronts(history[3], history[7])) == record["fronts_at_3"] == [m - 6, 5]
        assert record["advantage_at_3"] == m - 11
        gated = [int(not center[t] and ((1 in history[t]) != (1 in history[t + 4])))
                 for t in range(horizon)]
        left_emissions = [int((-1 in history[t]) != (-1 in history[t + 4]))
                          for t in range(horizon)]
        assert [t for t, bit in enumerate(gated) if bit] == [2]
        assert [t for t, bit in enumerate(left_emissions) if bit] == [2, m - 4]
        distances = [fronts(history[t], history[t + 4]) for t in range(horizon)]
        for t, (l, r) in enumerate(distances):
            assert l is not None and r is not None
            if l < r:
                assert horizon == t + l
                lag_checks += 1
            arrival = t + l - 1
            if arrival + 1 < horizon:
                assert distances[arrival] == (1, 1)
                assert not any(left_emissions[t:arrival]) and left_emissions[arrival] == 1
                delay = sum(distances[s + 1][1] - distances[s][1] + 1
                            for s in range(t, arrival))
                assert delay == l - r
                return_checks += 1
            if t + 1 < horizon:
                ln, rn = distances[t + 1]
                paid, delay = ln - l + 1, rn - r + 1
                assert paid == left_emissions[t] * ln and delay >= 0
                assert (ln - rn) == (l - r) + paid - delay
                cocycle_checks += 1
        count += 1
    return {"scalar_families": count, "first_return_checks": return_checks,
            "exact_separation_checks": lag_checks, "cocycle_checks": cocycle_checks}


def main() -> None:
    result = json.loads(Path(sys.argv[1]).read_text())
    verify_shield(result["shield"])
    verify_left(result["left_completion"], result["shield"])
    controls = verify_families(result)
    damaged = copy.deepcopy(result["shield"])
    damaged["edges"][0][0] = (damaged["edges"][0][0] + 1) % len(damaged["states"])
    try:
        verify_shield(damaged)
    except AssertionError:
        pass
    else:
        raise AssertionError("An altered transition was accepted")
    print("PASS 1848 shield states, 3696 scalar transitions, 18 spatial states, altered-edge rejection")
    print(json.dumps(controls, indent=2))


if __name__ == "__main__":
    main()
