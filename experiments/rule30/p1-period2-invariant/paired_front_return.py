#!/usr/bin/env python3
"""Certify an unbounded marked-front reset in a fixed nonconstant drive."""
from __future__ import annotations

import argparse
import json
from collections import deque
from pathlib import Path

SEED, WIDTH, START_TIME, PHASES = 0x10C, 24, 8, 4


def full_step(row: int) -> int:
    return (row << 2) ^ ((row << 1) | row)


def right_step(row: int, time: int) -> int:
    return ((row << 1) | (time & 1)) ^ (row | (row >> 1))


def shield_certificate() -> dict:
    row, initial_rows = SEED, []
    for time in range(START_TIME + 1):
        initial_rows.append(row)
        row = right_step(row, time)
    mask = (1 << WIDTH) - 1
    root = (START_TIME % PHASES, initial_rows[START_TIME] & mask)
    states, indices, edges = [root], {root: 0}, []
    todo = deque([root])
    while todo:
        phase, row = todo.popleft()
        assert row & 1 == phase // 2
        targets = []
        for external in (0, 1):
            future = (((row << 1) | (phase & 1))
                      ^ (row | (row >> 1) | (external << (WIDTH - 1)))) & mask
            following = ((phase + 1) % PHASES, future)
            if following not in indices:
                indices[following] = len(states)
                states.append(following)
                todo.append(following)
            targets.append(indices[following])
        edges.append(targets)
        assert len(states) <= 50_000, "Frozen certificate cap; do not increase width"
    return {"seed": SEED, "width": WIDTH, "start_time": START_TIME,
            "phases": PHASES, "initial_rows": initial_rows,
            "states": states, "edges": edges}


def time_shift(column: int) -> int:
    # The eight samples represent a preperiod of four and a period of four.
    return (column >> 1) | (((column >> 4) & 1) << 7)


def left_certificate(shield: dict) -> dict:
    center = sum((t & 1) << t for t in range(8))
    right = sum((shield["initial_rows"][t] & 1) << t for t in range(8))
    first = time_shift(center) ^ (center | right)
    states, indices = [], {}
    state = (center, first)
    while state not in indices:
        indices[state] = len(states)
        states.append(state)
        previous, current = state
        state = current, time_shift(current) ^ (current | previous)
    preperiod = indices[state]
    period = len(states) - preperiod
    return {"states": states, "preperiod": preperiod, "period": period,
            "initial_left_prefix": "".join(str(v & 1) for _, v in states[:preperiod]),
            "initial_left_period": "".join(str(v & 1) for _, v in states[preperiod:])}


def left_bit(certificate: dict, distance: int) -> int:
    index = distance - 1
    if index >= len(certificate["states"]):
        pre, period = certificate["preperiod"], certificate["period"]
        index = pre + (index - pre) % period
    return certificate["states"][index][1] & 1


def nearest_fronts(row: int, shifted_row: int, center_index: int):
    difference = (row << 4) ^ shifted_row
    left = difference & ((1 << center_index) - 1)
    right = difference >> (center_index + 1)
    l = center_index - left.bit_length() + 1 if left else None
    r = (right & -right).bit_length() if right else None
    return l, r


def family_controls(left: dict) -> list[dict]:
    assert (left["preperiod"], left["period"]) == (11, 7)
    # This fixed residue is selected from the complete spatial lasso:
    # both its last retained position M and the first omitted M+1 are ones.
    results = []
    for k in (0, 1, 2, 10, 16):
        depth = 25 + 7 * k
        assert left_bit(left, depth) == left_bit(left, depth + 1) == 1
        row = sum(left_bit(left, j) << (depth - j) for j in range(1, depth + 1))
        row |= SEED << (depth + 1)
        seed_row = row
        histories = []
        for time in range(depth + 10):
            histories.append(row)
            row = full_step(row)
        center = [(row >> (depth + t)) & 1 for t, row in enumerate(histories)]
        first_deviation = next(t for t, bit in enumerate(center) if bit != (t & 1))
        first_mismatch = next(t for t in range(len(center) - 4) if center[t] != center[t + 4])
        assert first_deviation == depth + 1
        assert first_mismatch == depth - 3
        l2, r2 = nearest_fronts(histories[2], histories[6], depth + 6)
        l3, r3 = nearest_fronts(histories[3], histories[7], depth + 7)
        assert (l2, r2) == (1, 1)
        assert (l3, r3) == (depth - 6, 5)
        # The right tails are irreducible 001/111 throughout the orbit.
        for row in histories:
            top = row.bit_length() - 1
            assert ((row << 2) >> top) & 7 in (4, 7)
        results.append({"k": k, "depth": depth, "seed_packed_origin_minus_depth": str(seed_row),
                        "first_center_deviation": first_deviation,
                        "first_pair_mismatch": first_mismatch,
                        "fronts_at_2": [l2, r2], "fronts_at_3": [l3, r3],
                        "advantage_at_3": l3 - r3})
    return results


def generate() -> dict:
    shield = shield_certificate()
    left = left_certificate(shield)
    controls = family_controls(left)
    return {"schema": "rule30-paired-front-return-v1", "shield": shield,
            "left_completion": left, "family_controls": controls,
            "scope": "Unbounded reset family; neither PT2 nor P1 is solved"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--output", type=Path)
    group.add_argument("--verify", type=Path)
    args = parser.parse_args()
    result = generate()
    if args.verify:
        assert json.loads(args.verify.read_text()) == json.loads(json.dumps(result))
        print("PASS complete shield and spatial-column closures, fixed family controls")
    else:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"shield_states": len(result["shield"]["states"]),
                      "left_completion": result["left_completion"],
                      "family_controls": result["family_controls"]}, indent=2))


if __name__ == "__main__":
    main()
