#!/usr/bin/env python3
"""Exact certificates of Rule 30 supercell simplicity, for specified sizes.

This independently validates finite cases of the previously studied state-
collapse/coarse-graining problem. It is not an all-size theorem or a solution
of the lone-seed problems. No floating-point arithmetic or solver is used.

Generate and independently check the bundled certificates:
  python3 experiments/rule30/supercell_congruence_certificate.py --generate
Check existing certificates without changing files:
  python3 experiments/rule30/supercell_congruence_certificate.py
"""

from __future__ import annotations

import argparse
from collections import Counter, deque
import json
from pathlib import Path


DEFAULT_OUTPUT = Path(__file__).with_name("supercell-congruence-certificates.json")


def supercell(a: int, b: int, c: int, n: int) -> int:
    """MSB is the leftmost cell; evolve 3n cells n steps, retain n cells."""
    row = (a << (2 * n)) | (b << n) | c
    for _ in range(n):
        row = (row >> 2) ^ ((row >> 1) | row)
    return row & ((1 << n) - 1)


def reference_supercell(a: int, b: int, c: int, n: int) -> int:
    row = [int(bit) for v in (a, b, c) for bit in format(v, f"0{n}b")]
    for _ in range(n):
        row = [row[j] ^ (row[j + 1] | row[j + 2]) for j in range(len(row) - 2)]
    result = 0
    for bit in row:
        result = (result << 1) | bit
    return result


def elementary_maps(n: int) -> list[list[int]]:
    size = 1 << n
    return [
        [supercell(u, 0, 0, n) for u in range(size)],
        [supercell(u, 0, size - 1, n) for u in range(size)],
        [supercell(0, u, 0, n) for u in range(size)],
        [supercell(0, u, size - 1, n) for u in range(size)],
    ]


def pair_index(a: int, b: int) -> int:
    assert a != b
    hi, lo = max(a, b), min(a, b)
    return hi * (hi - 1) // 2 + lo


class UnionFind:
    def __init__(self, size: int):
        self.parent = list(range(size))
        self.components = size

    def find(self, u: int) -> int:
        while self.parent[u] != u:
            self.parent[u] = self.parent[self.parent[u]]
            u = self.parent[u]
        return u

    def merge(self, u: int, v: int) -> bool:
        a, b = self.find(u), self.find(v)
        if a == b:
            return False
        self.parent[b] = a
        self.components -= 1
        return True


def generate(n: int) -> dict:
    size = 1 << n
    maps = elementary_maps(n)
    pairs = [(a, b) for a in range(size) for b in range(a)]
    # n=2 has a different terminal pair in this small generating family.
    seed = (2, 0) if n == 2 else (1, 0)
    root = pair_index(*seed)
    reverse: list[list[tuple[int, int]]] = [[] for _ in pairs]
    for source, (a, b) in enumerate(pairs):
        for generator, mapping in enumerate(maps):
            u, v = mapping[a], mapping[b]
            if u != v:
                reverse[pair_index(u, v)].append((source, generator))
    depth = [-1] * len(pairs)
    actions = ["?"] * len(pairs)
    depth[root] = 0
    actions[root] = "-"
    pending = deque([root])
    while pending:
        target = pending.popleft()
        for source, generator in reverse[target]:
            if depth[source] == -1:
                depth[source] = depth[target] + 1
                actions[source] = str(generator)
                pending.append(source)
    if min(depth) < 0:
        raise ValueError(f"n={n}: four-generator pair reduction failed")

    # Each noninitial edge is the image of an earlier edge under one map.
    # Accepted edges join distinct components, yielding a spanning tree.
    forest = UnionFind(size)
    assert forest.merge(*seed)
    merges = [[seed[0], seed[1], -1, -1]]
    cursor = 0
    while cursor < len(merges) and forest.components > 1:
        a, b = merges[cursor][:2]
        for generator, mapping in enumerate(maps):
            u, v = mapping[a], mapping[b]
            if forest.merge(u, v):
                merges.append([u, v, cursor, generator])
        cursor += 1
    if forest.components != 1:
        raise ValueError(f"n={n}: terminal pair did not generate the universal relation")
    return {
        "n": n,
        "seed_pair": list(seed),
        "pair_order": "(a,b), a=0..2^n-1, b=0..a-1",
        "actions": "".join(actions),
        "depths": depth,
        "merges": merges,
    }


def verify(certificate: dict) -> dict:
    n = certificate["n"]
    size = 1 << n
    maps = elementary_maps(n)
    # Independent list-of-bits evaluation checks every map value used.
    for u in range(size):
        assert maps[0][u] == reference_supercell(u, 0, 0, n)
        assert maps[1][u] == reference_supercell(u, 0, size - 1, n)
        assert maps[2][u] == reference_supercell(0, u, 0, n)
        assert maps[3][u] == reference_supercell(0, u, size - 1, n)
    assert sorted(maps[0]) == sorted(maps[1]) == list(range(size))
    seed = certificate["seed_pair"]
    root = pair_index(*seed)
    depths, actions = certificate["depths"], certificate["actions"]
    pair_count = size * (size - 1) // 2
    assert len(depths) == len(actions) == pair_count
    assert depths[root] == 0 and actions[root] == "-"
    for a in range(size):
        for b in range(a):
            source = pair_index(a, b)
            if source == root:
                continue
            assert depths[source] > 0
            generator = int(actions[source])
            assert 0 <= generator < len(maps)
            u, v = maps[generator][a], maps[generator][b]
            assert u != v
            assert depths[pair_index(u, v)] < depths[source]

    forest = UnionFind(size)
    merges = certificate["merges"]
    assert merges[0] == [seed[0], seed[1], -1, -1]
    assert len(merges) == size - 1
    for step, (a, b, parent, generator) in enumerate(merges):
        if step:
            assert 0 <= parent < step and 0 <= generator < len(maps)
            u, v = merges[parent][:2]
            assert (a, b) == (maps[generator][u], maps[generator][v])
        assert forest.merge(a, b)
    assert forest.components == 1

    visited = set()
    cycles = Counter()
    for u in range(size):
        if u in visited:
            continue
        length = 0
        while u not in visited:
            visited.add(u)
            length += 1
            u = maps[1][u]
        cycles[length] += 1
    return {
        "n": n,
        "states": size,
        "nontrivial_pairs": pair_count,
        "maximum_pair_reduction_depth": max(depths),
        "universal_relation_merges": len(merges),
        "G_cycle_length_counts": dict(sorted(cycles.items())),
        "verified": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--generate", action="store_true")
    parser.add_argument("--max-n", type=int, default=8)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    if args.generate:
        certificates = [generate(n) for n in range(1, args.max_n + 1)]
        bundle = {
            "rule": 30,
            "scope": "Finite supercell congruence certificates; no all-n claim.",
            "generators": ["g_n(u,0,0)", "g_n(u,0,2^n-1)", "g_n(0,u,0)", "g_n(0,u,2^n-1)"],
            "certificates": certificates,
        }
        for certificate in certificates:
            verify(certificate)
        args.output.write_text(json.dumps(bundle, separators=(",", ":")) + "\n")
    bundle = json.loads(args.output.read_text())
    assert bundle["rule"] == 30
    for certificate in bundle["certificates"]:
        print(json.dumps(verify(certificate), sort_keys=True))


if __name__ == "__main__":
    main()
