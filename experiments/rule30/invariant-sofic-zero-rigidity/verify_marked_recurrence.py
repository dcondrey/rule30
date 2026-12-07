"""Independent finite controls for the marked recurrence obstruction."""

import hashlib
import json
from itertools import product
from pathlib import Path


HERE = Path(__file__).resolve().parent
BLANK = (0, None)
MARK = (0, 0)
ONE = (1, None)


def local(rule, a, b, c):
    return (rule >> (4 * a + 2 * b + c)) & 1


def step(row, rule):
    assert local(rule, 0, 0, 0) == 0
    if not row:
        return set()
    return {
        i for i in range(min(row) - 1, max(row) + 2)
        if local(rule, int(i - 1 in row), int(i in row), int(i + 1 in row))
    }


def blocks(row, length):
    lo = min(row, default=0) - length
    hi = max(row, default=0) + length
    return {
        tuple(row.get(i + j, BLANK) for j in range(length))
        for i in range(lo, hi + 1)
    }


def arrival(row, separation, observer, rule):
    other = row | {i - separation for i in row}
    assert len(other) == 2 * len(row)
    rightmost = max(other ^ row)
    first = observer - rightmost
    assert first > 0
    left, right = set(row), set(other)
    for t in range(first + 1):
        assert max(left ^ right) == rightmost + t
        assert ((observer in left) != (observer in right)) == (t == first)
        if t < first:
            left, right = step(left, rule), step(right, rule)
    return first


def accepts(edges, word, start=None, end=None):
    active = {start} if start is not None else {u for u, _, _ in edges}
    for label in word:
        active = {v for u, a, v in edges if u in active and a == label}
    return bool(active) if end is None else end in active


def main():
    for rule in (30, 90, 210, 240):
        for b, c in product((0, 1), repeat=2):
            assert local(rule, 0, b, c) != local(rule, 1, b, c)

    splice_cases = []
    physical = {-2, 0, 3}
    original = {i: (1, None) for i in physical}
    original[0] = (1, 0)
    for period, memory in ((1, 1), (2, 2), (3, 4), (5, 7)):
        separation = 10 + memory
        doubled = dict(original)
        doubled.update({i - separation: a for i, a in original.items()})
        assert blocks(doubled, memory + 1) <= blocks(original, memory + 1)
        first = arrival(physical, separation, 0, 30)
        assert first == separation - 3
        splice_cases.append({
            "period": period, "memory": memory,
            "separation": separation, "first_observer_disagreement": first,
            "arrival_phase": first % period,
        })

    graph = [
        ("A", BLANK, "B"), ("B", BLANK, "A"),
        ("A", MARK, "C"), ("C", BLANK, "D"), ("D", ONE, "A"),
    ]
    walk = [MARK, BLANK, ONE]
    assert accepts(graph, walk, "A", "A")
    graph_cases = []
    for cycles in (1, 2, 4):
        word = walk + [BLANK] * (2 * cycles) + walk
        assert accepts(graph, word, "A", "A")
        separation = 3 + 2 * cycles
        first = arrival({2}, separation, 0, 30)
        graph_cases.append({
            "blank_cycle_length": 2, "island_walk_length": 3,
            "blank_cycles_between_copies": cycles,
            "first_observer_disagreement": first,
        })

    transient = [
        ("A", BLANK, "A"), ("B", BLANK, "B"), ("D", BLANK, "D"),
        ("A", MARK, "B"), ("B", ONE, "D"),
    ]
    assert accepts(transient, [MARK])
    assert accepts(transient, [ONE])
    assert not accepts(transient, [ONE, MARK])
    assert not accepts(transient, [MARK, ONE, MARK, ONE])
    transient_cases = []
    for distance in (1, 2, 5):
        row = {distance}
        for t in range(9):
            assert row == {distance + t}
            assert 0 not in row
            assert accepts(transient, [MARK] + [BLANK] * (distance + t - 1) + [ONE])
            row = step(row, 240)
        transient_cases.append({"initial_distance": distance, "updates_checked": 8})

    for a, b, c in ((1, 0, 1), (0, 1, 0)):
        assert local(30, a, b, c) == b

    report = {
        "status": "passed",
        "scope": "Finite independent controls; arbitrary clocks, graphs and times use the written proof.",
        "numbered_left_permutivity_gate_cases": 16,
        "sft_splices_and_arrivals": splice_cases,
        "unequal_cycle_and_walk_length_splices": graph_cases,
        "rule240_transient_control": transient_cases,
        "checkerboard_fixed_neighborhoods": 2,
        "sha256": {
            name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
            for name in ("RESULTS-MARKED-RECURRENCE.md", "verify_marked_recurrence.py")
        },
    }
    output = HERE / "marked_recurrence_verification.json"
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
