"""Exact small statistics of saved guarded lift certificates; no new orbits.

This is an analysis of the certificate, not its independent transition check.
Run verify_guarded_two_block_lift.py to certify the actual skipped paths.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

import numpy as np


IDENTITY = 228


def image(p, x):
    return (int(p) >> (2*int(x))) & 3


def compose(after, before):
    return sum(image(after, image(before, x)) << (2*x) for x in range(4))


def permutation_order(p):
    q = IDENTITY
    for order in range(1, 5):
        q = compose(p, q)
        if q == IDENTITY:
            return order
    raise AssertionError("A declared one-pair return is outside the D8 group")


def histogram(values):
    return {str(k): int(v) for k, v in sorted(Counter(values).items())}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def accepts(state, depth, suffix):
    """Read the fixed suffix, then every chronological guard and birth cell."""
    for symbol in map(int, suffix):
        p, a, b = state & 1, symbol >> 1, symbol & 1
        following = a
        for j in range(depth):
            old = (state >> (2*j+1)) & 3
            v = (old & 1) ^ (p | b)
            u = (old >> 1) ^ (v | a)
            following |= (2*u+v) << (2*j+1)
            p, a, b = old >> 1, u, v
        state = following
    birth, previous_high = [], state & 1
    for j in range(depth):
        pair = (state >> (2*j+1)) & 3
        u, v, p = pair >> 1, pair & 1, previous_high
        following = []
        for symbol in birth:
            a, b = symbol >> 1, symbol & 1
            v ^= p | b
            u ^= v | a
            following.append(2*u+v)
            p = a
        if u != v:
            return False
        birth = following + [3-u]
        previous_high = pair >> 1
    return True


def analyze(primary_path):
    path = Path(primary_path).resolve()
    primary = json.loads(path.read_text())
    assert primary["schema"] == "rule30.two-block-guarded-lift.v1"
    # Every local scan belongs to exactly this eight-element affine group.
    group = {
        sum((2*((x >> 1) ^ (t*(x & 1)) ^ e) + ((x & 1) ^ c)) << (2*x)
            for x in range(4))
        for t in range(2) for e in range(2) for c in range(2)
    }
    assert len(group) == 8
    assert all(compose(p, q) in group for p in group for q in group)
    assert all(permutation_order(p) in (1, 2, 4) for p in group)
    layers, hashes = [], {}
    for layer in primary["layers"]:
        depth, old_depth = layer["depth"], layer["old_depth"]
        files = layer["files"]
        route_path = path.parent / files["routes"]["path"]
        cover_path = path.parent / files["cover"]["path"]
        routes = np.fromfile(route_path, dtype="<u8").reshape(-1, 6)
        cover = np.fromfile(cover_path, dtype="<u8").reshape(-1, 8)
        hashes[str(route_path.relative_to(path.parent))] = digest(route_path)
        hashes[str(cover_path.relative_to(path.parent))] = digest(cover_path)
        assert len(routes) == layer["route_count"] and len(cover) == layer["cover_count"]
        terminal = routes[routes[:, 2] == 0]
        old_states = terminal[:, 0]
        assert len(old_states) == layer["old_survivors"]
        assert np.all(terminal[:, 1] == old_states) and np.all(terminal[:, 3] == IDENTITY)
        low_mask = (1 << (2*old_depth+1))-1
        projected = cover[:, 0] & np.uint64(low_mask)
        old_indices = np.searchsorted(old_states, projected)
        assert np.array_equal(old_states[old_indices], projected)
        sheets = np.bincount(old_indices, minlength=len(old_states))
        live = cover[:, 6] == depth
        live_sheets = np.bincount(old_indices[live], minlength=len(old_states))
        assert np.all((sheets >= 1) & (sheets <= 4))
        assert int(live.sum()) == layer["survivors"]
        accepted_masks = []
        for q in map(int, old_states):
            accepted = sum(1 << sheet for sheet in range(4)
                           if accepts(q | (sheet << (2*old_depth+1)), depth,
                                      primary["config"]["suffix"]))
            # Exactly one accepted high bit for either low bit.
            assert accepted in (3, 6, 9, 12)
            accepted_masks.append(accepted)
        assert all(bool(accepted_masks[int(i)] & (1 << (int(q) >> (2*old_depth+1)))) == bool(ok)
                   for i, q, ok in zip(old_indices, cover[:, 0], live))
        successors, permutations, lengths = [], [], []
        for row in terminal:
            state, _, _, _, next_state, local = map(int, row)
            index = int(np.searchsorted(routes[:, 0], np.uint64(next_state)))
            assert index < len(routes) and int(routes[index, 0]) == next_state
            tail = routes[index]
            p = compose(int(tail[3]), local)
            assert p in group
            permutations.append(p)
            successors.append(int(tail[1]))
            lengths.append(int(tail[2])+1)
        positions = {int(q): i for i, q in enumerate(old_states)}
        successor_indices = [positions[q] for q in successors]
        assert sorted(successor_indices) == list(range(len(old_states)))
        visited = set()
        monodromies, cycle_sizes, spatial_lengths = [], [], []
        transitive_old_states, transitive_new_survivors = 0, 0
        for initial in range(len(old_states)):
            if initial in visited:
                continue
            i, p, size, length, cycle = initial, IDENTITY, 0, 0, []
            while i not in visited:
                visited.add(i)
                cycle.append(i)
                p = compose(permutations[i], p)
                length += lengths[i]
                size += 1
                i = successor_indices[i]
            assert i == initial
            monodromies.append(p)
            cycle_sizes.append(size)
            spatial_lengths.append(length)
            if permutation_order(p) == 4:
                assert all(int(sheets[i]) == 4 and int(live_sheets[i]) == 2 for i in cycle)
                transitive_old_states += size
                transitive_new_survivors += 2*size
        layers.append({
            "depth": depth,
            "reachable_sheet_count_histogram": histogram(map(int, sheets)),
            "successful_sheet_count_histogram": histogram(map(int, live_sheets)),
            "accepted_guard_mask_histogram": histogram(accepted_masks),
            "first_return_permutation_histogram": histogram(permutations),
            "first_return_length_histogram": histogram(lengths),
            "old_survivor_cycles": len(monodromies),
            "cycle_monodromy_order_histogram": histogram(map(permutation_order, monodromies)),
            "cycle_spatial_length_histogram": histogram(spatial_lengths),
            "cycle_survivor_count_histogram": histogram(cycle_sizes),
            "order4_cycle_old_survivors": transitive_old_states,
            "order4_cycle_new_survivors": transitive_new_survivors,
        })
    return {
        "schema": "rule30.guarded-lift-statistics.v1",
        "primary": str(path),
        "primary_sha256": digest(path),
        "source_sha256": digest(__file__),
        "data_sha256": hashes,
        "affine_group_packed_permutations": sorted(group),
        "layers": layers,
        "scope": "Exact statistics of saved finite covers. Independent path verification is separate. No all-depth extension or mortality claim.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--primary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = analyze(args.primary)
    args.output.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
