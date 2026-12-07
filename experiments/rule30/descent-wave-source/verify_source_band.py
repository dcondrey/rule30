#!/usr/bin/env python3
"""Exact finite certificate for three-site, eight-layer source observation.

No singleton trajectory, old source-decoder cone, or torus evolution is run.
The all-time consequence is the argument in RESULTS-SOURCE-BAND.md.
"""

from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path


BITS = tuple(itertools.product((0, 1), repeat=4))


def gate(a: int, b: int, c: int) -> int:
    return (30 >> (4 * a + 2 * b + c)) & 1


def observation(x: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(x[i] * (1 - x[i + 1]) for i in range(3))


def step(x: tuple[int, ...], left: int, right: int) -> tuple[int, ...]:
    return (left,) + tuple(gate(*x[i - 1 : i + 2]) for i in (1, 2)) + (
        gate(x[2], x[3], right),
    )


def word(s: str) -> tuple[int, ...]:
    return tuple(map(int, s))


def main() -> None:
    controls = tuple(itertools.product((0, 1), repeat=2))
    successors = {x: {step(x, *a) for a in controls} for x in BITS}
    vertices = tuple((x, y) for x in BITS for y in BITS if observation(x) == observation(y))
    edges = {
        z: {
            (x, y)
            for x in successors[z[0]]
            for y in successors[z[1]]
            if observation(x) == observation(y)
        }
        for z in vertices
    }

    levels = [set(vertices)]
    while True:
        live = {z for z in levels[-1] if edges[z] & levels[-1]}
        if live == levels[-1]:
            break
        levels.append(live)
    assert list(map(len, levels)) == [60, 30, 24, 22]
    live = levels[-1]
    diagonal = {(x, x) for x in BITS}
    pairs = {
        "A": (word("0000"), word("1111")),
        "B": (word("0100"), word("1100")),
        "C": (word("0010"), word("1110")),
    }
    off_diagonal = {z for p in pairs.values() for z in (p, p[::-1])}
    assert live == diagonal | off_diagonal
    assert sum(map(len, edges.values())) == 140

    A = {pairs["A"], pairs["A"][::-1]}
    B = {pairs["B"], pairs["B"][::-1]}
    C = {pairs["C"], pairs["C"][::-1]}
    for z in A:
        assert edges[z] & live <= diagonal
    for z in B:
        assert edges[z] & live <= C
    for z in C:
        assert edges[z] & live <= A
    for z in live:
        if edges[z] & A:
            assert z in C

    # Two genuine right-interior updates. The fifth cell at the next
    # time is gate(u, v, w); it may not be chosen independently.
    coupling_cases = 0
    first_step_live = 0
    for x, y in C:
        for choices in itertools.product((0, 1), repeat=8):
            cx1, cx2, vx, wx, cy1, cy2, vy, wy = choices
            x1 = step(x, cx1, vx)
            y1 = step(y, cy1, vy)
            x2 = step(x1, cx2, gate(x[3], vx, wx))
            y2 = step(y1, cy2, gate(y[3], vy, wy))
            coupling_cases += 1
            if (x1, y1) in live:
                first_step_live += 1
                assert (x2, y2) not in live
    assert coupling_cases == 512
    assert first_step_live > 0

    # Negative control: omitting that fifth-cell update admits a cycle
    # with equal observed sources and different ordinary columns.
    relaxed_cycle = [
        (word("1000"), word("1000")),
        (word("0100"), word("1100")),
        (word("1110"), word("0010")),
        (word("0000"), word("1111")),
    ]
    for z, nxt in zip(relaxed_cycle, relaxed_cycle[1:] + relaxed_cycle[:1]):
        assert nxt in edges[z]
    assert [observation(z[0]) for z in relaxed_cycle] == [
        word("100"), word("010"), word("001"), word("000")
    ]
    assert any(z[0] != z[1] for z in relaxed_cycle)

    # Finite logical closure for an eight-layer observation block.
    # Equal observations at times 0..7 place times 0..4 in `live`.
    # Every C at time 0, 1, or 2 is forbidden by the coupling lemma.
    # Check that every live length-five path with a different state at
    # time one contains one of those forbidden occurrences.
    differing_paths = 0
    checked_paths = 0
    def inspect(path: tuple[tuple[tuple[int, ...], tuple[int, ...]], ...]) -> None:
        nonlocal differing_paths, checked_paths
        if len(path) == 5:
            checked_paths += 1
            if path[1] not in diagonal:
                differing_paths += 1
                assert any(z in C for z in path[:3])
            return
        for nxt in edges[path[-1]] & live:
            inspect(path + (nxt,))
    for z in live:
        inspect((z,))
    assert differing_paths > 0

    index = {z: i for i, z in enumerate(vertices)}
    source = Path(__file__).resolve()
    result = {
        "scope": "Complete 60-state equal-observation product graph, three pruning levels, actual fifth-cell coupling obstruction, and finite implication for eight observed time layers. No seed trajectory or previous test rerun.",
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "vertices": len(vertices),
        "edges": sum(map(len, edges.values())),
        "pruning_sizes": list(map(len, levels)),
        "states": vertices,
        "successors": [[index[w] for w in sorted(edges[z])] for z in vertices],
        "surviving_indices": [[index[z] for z in sorted(level)] for level in levels],
        "off_diagonal_pairs": pairs,
        "coupling_cases": coupling_cases,
        "coupling_first_step_live": first_step_live,
        "live_length_five_paths": checked_paths,
        "live_length_five_paths_different_at_time_one": differing_paths,
        "relaxed_countercycle": relaxed_cycle,
        "conclusion": "Three consecutive source sites at times 0..7 uniquely determine all four underlying cells at time 1, for actual full Rule 30 diagrams.",
        "not_claimed": ["Minimum number of time layers at width three", "P1", "P2", "P3"],
    }
    output = source.with_name("source_band_verification.json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in (
        "vertices", "edges", "pruning_sizes", "coupling_cases",
        "coupling_first_step_live", "live_length_five_paths",
        "live_length_five_paths_different_at_time_one", "source_sha256",
    )}, indent=2))


if __name__ == "__main__":
    main()
