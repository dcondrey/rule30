#!/usr/bin/env python3
"""Check the finite-state tail-quotient inclusion at every input length."""
from __future__ import annotations

import argparse
import json
from collections import deque
from itertools import product
from pathlib import Path

# Stream state: two original bits; two buffered normalized-input bits and
# active flag; two buffered normalized-successor bits and active flag.
START = (0, 0, 0, 0, 1, 0, 0, 1)
PAIRS = tuple(product((0, 1), repeat=2))


def normalize(row: int, origin: int) -> int:
    while row:
        top = row.bit_length() - 1
        position = top + origin
        if position <= 0:
            break
        triple = ((row << 2) >> top) & 7
        if triple == 6:
            row ^= 1 << top
        elif triple == 5 and position > 1:
            row ^= (1 << top) | (1 << (top - 1))
        else:
            break
    return row


def rule30(row: int) -> int:
    # Input origin a; output origin a-1.
    return (row << 2) ^ ((row << 1) | row)


def norm_step(state: tuple[int, int, int], bit: int,
              allow_e: bool, allow_o: bool) -> tuple[tuple[int, int, int], int]:
    first, second, active = state
    if active and first:
        if allow_e and second == 1 and bit == 0:
            return (second, bit, 1), 0
        if allow_o and second == 0 and bit == 1:
            return (1, bit, 1), 0
        active = 0
    return (second, bit, active), first


def stream_step(state: tuple[int, ...], bit: int,
                permissions: tuple[bool, bool, bool, bool]):
    raw_right, raw_center = state[:2]
    successor = bit ^ (raw_right | raw_center)
    ninput, oi = norm_step(state[2:5], bit, *permissions[:2])
    nfuture, of = norm_step(state[5:8], successor, *permissions[2:])
    return (raw_center, bit) + ninput + nfuture, oi, of


PERMISSIONS = (
    (True, True, True, True),       # j >= 0
    (True, False, True, True),      # j = -1
    (False, False, True, False),    # j = -2
    (False, False, False, False),  # j <= -3
)


def advance(node: tuple, bits: tuple[int, int], next_phase: int):
    phase, a, b, different, seen_a, seen_b = node
    a2, ia, fa = stream_step(a, bits[0], PERMISSIONS[phase])
    b2, ib, fb = stream_step(b, bits[1], PERMISSIONS[phase])
    if fa != fb:
        return None
    return (next_phase, a2, b2, int(different or ia != ib),
            int(seen_a or bits[0]), int(seen_b or bits[1]))


def edges(node: tuple):
    phase = node[0]
    if phase == 0:
        for pair in PAIRS:
            yield "positive" + "".join(map(str, pair)), advance(node, pair, 0)
        for bit in (0, 1):
            yield "center" + str(bit) * 2, advance(node, (bit, bit), 1)
    else:
        for pair in PAIRS:
            yield "negative" + "".join(map(str, pair)), advance(node, pair, min(phase + 1, 3))


def accepts_end(node: tuple) -> bool:
    if node[0] != 3:
        return False
    for _ in range(4):
        node = advance(node, (0, 0), 3)
        if node is None:
            return False
    return bool(node[3] and node[4] and node[5])


def stream_controls() -> dict:
    cases = 0
    # Different locations of the center exercise the two distinct guards.
    for width in range(1, 10):
        for origin in range(-width - 1, 3):
            for row in range(1 << width):
                state = START
                actual_i = actual_f = 0
                lower = origin - 5
                for position in range(origin + width - 1, lower - 1, -1):
                    bit = ((row >> (position - origin)) & 1) if position >= origin else 0
                    permission = (position + 2 > 0, position + 2 > 1,
                                  position + 3 > 0, position + 3 > 1)
                    state, oi, of = stream_step(state, bit, permission)
                    actual_i |= oi << (position + 2 - lower)
                    actual_f |= of << (position + 3 - lower)
                assert actual_i == normalize(row, origin) << (origin - lower)
                assert actual_f == normalize(rule30(row), origin - 1) << (origin - 1 - lower)
                cases += 1
    # Independent finite truth-table controls of E -> O and O -> E.
    gliders = 0
    for prefix_width in range(0, 8):
        for prefix in range(1 << prefix_width):
            for kind in (0, 1):
                # Bits increase from left to right, with top coordinate R.
                r = prefix_width + 1
                x = prefix | (1 << r) | (kind << (r - 1))
                z = x ^ (1 << (r + 1)) ^ ((1 << r) if kind else 0)
                fx, fz = rule30(x), rule30(z)
                expected_difference = ((1 << (r + 2)) | (1 << (r + 3))) if kind == 0 else (1 << (r + 3))
                assert fx ^ fz == expected_difference
                assert normalize(x, 1) == normalize(z, 1)
                gliders += 1
    # The observed-bit condition cannot be dropped: {-1,0} and {-1,1}
    # normalize differently, but their normalized successors coincide.
    assert normalize(3, -1) != normalize(5, -1)
    assert normalize(rule30(3), -2) == normalize(rule30(5), -2)
    assert ((3 >> 1) & 1) != ((5 >> 1) & 1)
    return {"literal_stream_cases": cases, "glider_transitions": gliders}


def exhaustive_graph() -> dict:
    root = (0, START, START, 0, 0, 0)
    states = [root]
    indices = {root: 0}
    parents = [None]
    rows = []
    accepting = []
    todo = deque([0])
    while todo:
        index = todo.popleft()
        node = states[index]
        if accepts_end(node):
            accepting.append(index)
        row = {}
        for label, following in edges(node):
            if following is None:
                row[label] = -1
            else:
                if following not in indices:
                    indices[following] = len(states)
                    states.append(following)
                    parents.append((index, label))
                    todo.append(len(states) - 1)
                row[label] = indices[following]
        rows.append(row)
    result = {"states": states, "edges": rows, "accepting": accepting}
    if accepting:
        path = []
        at = accepting[0]
        while parents[at] is not None:
            at, label = parents[at]
            path.append(label)
        path.reverse()
        positive = sum(label.startswith("positive") for label in path)
        left = positive - len(path) + 1
        inputs = [sum(int(label[-2 + side]) << (positive - j - left)
                      for j, label in enumerate(path)) for side in (0, 1)]
        x, z = inputs
        assert ((x >> -left) & 1) == ((z >> -left) & 1)
        assert normalize(x, left) != normalize(z, left)
        assert normalize(rule30(x), left - 1) == normalize(rule30(z), left - 1)
        result["witness"] = {"path": path, "origin": left, "rows": inputs}
    return result


def generate() -> dict:
    controls = stream_controls()
    graph = exhaustive_graph()
    print("controls", controls, "states", len(graph["states"]),
          "accepting", len(graph["accepting"]), flush=True)
    if "witness" in graph:
        print("counterexample", graph["witness"], flush=True)
    return {"schema": "rule30-trace-tail-quotient-v1", "controls": controls,
            "claim": "same center and normalized successor imply equal normalized input",
            "proved_by_finite_closure": not graph["accepting"], "graph": graph}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--output", type=Path)
    group.add_argument("--verify", type=Path)
    args = parser.parse_args()
    result = generate()
    serialized = json.dumps(result, indent=2) + "\n"
    if args.verify:
        assert json.loads(serialized) == json.loads(args.verify.read_text())
        print("PASS literal controls and complete all-word graph replay")
    else:
        args.output.write_text(serialized)
        print(f"Wrote {args.output} ({len(serialized)} bytes)")


if __name__ == "__main__":
    main()
