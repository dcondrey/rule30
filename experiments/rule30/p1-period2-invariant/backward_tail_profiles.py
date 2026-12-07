#!/usr/bin/env python3
"""Exact finite backward trees for the absolute-phase Peel tail map.

The all-length distinctness argument is in RESULTS-BACKWARD-TAIL-PROFILES.md.
This checker exhausts only periods 1, 2, 4, 8 and verifies actual lasso seams.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import deque
from pathlib import Path

from constant_tail_shift import Lasso, endpoint_shift
from dyadic_periodicity_analyzer import cone_local, inverse_cone_diagonal
from rank_zero_separator import hard_core_prefixes


def pack(word: tuple[int, ...]) -> int:
    return sum(symbol << (2 * i) for i, symbol in enumerate(word))


def unpack(value: int, period: int) -> tuple[int, ...]:
    return tuple((value >> (2 * i)) & 3 for i in range(period))


def profile(cut: Lasso, period: int) -> tuple[int, ...]:
    assert period % cut.period == 0
    return tuple(cut.cycle[(i - cut.preperiod) % cut.period]
                 for i in range(period))


def backward(word: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(cone_local(word[(i - 2) % len(word)], word[(i - 1) % len(word)])
                 for i in range(len(word)))


def scalar_backward(word: tuple[int, ...]) -> tuple[int, ...]:
    # Independently transcribed local table; no cone_local or profile packing.
    table = ((0, 1, 3, 2), (3, 2, 1, 0),
             (3, 2, 0, 1), (3, 2, 1, 0))
    size = len(word)
    return tuple(table[word[(i + size - 2) % size]]
                      [word[(i + size - 1) % size]] for i in range(size))


def least_period(word: tuple[int, ...]) -> int:
    for divisor in range(1, len(word) + 1):
        if len(word) % divisor == 0 and all(
                word[i] == word[i % divisor] for i in range(len(word))):
            return divisor
    raise AssertionError("unreachable")


def literal_controls() -> dict[str, int]:
    edges = 0
    chains = 0
    phase_sensitive = 0
    for length in range(1, 9):
        for endpoint in hard_core_prefixes(length):
            for tail in (2, 3):
                cut = Lasso.canonical(inverse_cone_diagonal(endpoint), (tail,))
                seen_profiles: list[tuple[int, ...]] = []
                all_periods: list[int] = []
                for _ in range(100):
                    seen_profiles.append(profile(cut, cut.period))
                    all_periods.append(cut.period)
                    following = endpoint_shift(cut)
                    if following is None:
                        break
                    assert following.period in (cut.period, 2 * cut.period)
                    common = following.period
                    assert backward(profile(following, common)) == profile(cut, common)
                    assert scalar_backward(profile(following, common)) == profile(cut, common)
                    raw_cycle = following.cycle * (common // following.period)
                    phase_sensitive += backward(raw_cycle) != profile(cut, common)
                    cut = following
                    edges += 1
                else:
                    raise AssertionError("literal control exceeded registered cap")
                common = all_periods[-1]
                lifted = [p * (common // len(p)) for p in seen_profiles]
                assert len(set(lifted)) == len(lifted)
                assert (0,) * common not in lifted
                assert len(lifted) + 1 <= 4 ** common
                chains += 1
    assert phase_sensitive > 0
    return {"lasso_chains": chains, "lasso_edges": edges,
            "edges_requiring_absolute_phase": phase_sensitive}


def complete_map(period: int) -> tuple[list[int], list[list[int]], str]:
    size = 4 ** period
    images = [0] * size
    predecessors: list[list[int]] = [[] for _ in range(size)]
    digest = hashlib.sha256()
    for value in range(size):
        word = unpack(value, period)
        image = backward(word)
        assert image == scalar_backward(word)
        p_in, p_out = least_period(word), least_period(image)
        assert p_in % p_out == 0
        assert p_in in (p_out, 2 * p_out)
        images[value] = target = pack(image)
        predecessors[target].append(value)
        digest.update(target.to_bytes(4, "little"))
    assert images[0] == 0
    assert set(predecessors[0]) == {0, pack((2,) * period), pack((3,) * period)}
    return images, predecessors, digest.hexdigest()


def tree(period: int, tail: int, images: list[int],
         predecessors: list[list[int]]) -> dict:
    root = pack((tail,) * period)
    assert images[root] == 0 and root != 0
    depth = {root: 0}
    levels = [1]
    todo = deque([root])
    farthest = root
    while todo:
        value = todo.popleft()
        for child in predecessors[value]:
            # A repetition would put a cycle in a tree feeding a noncyclic root.
            assert child not in depth and child != 0
            step = depth[value] + 1
            depth[child] = step
            if step == len(levels):
                levels.append(0)
                farthest = child
            levels[step] += 1
            todo.append(child)
    chain = []
    value = farthest
    while True:
        chain.append(value)
        if value == root:
            break
        value = images[value]
    chain.reverse()
    assert len(chain) == len(levels)
    words = [unpack(value, period) for value in chain]
    assert all(scalar_backward(words[i + 1]) == words[i]
               for i in range(len(words) - 1))
    assert scalar_backward(words[0]) == (0,) * period
    if len(words) > 1:
        # A wrong predecessor edge must be rejected by the separate replay.
        assert scalar_backward((0,) * period) != words[0]
    return {"tail": tail, "nodes": len(depth),
            "maximum_shifts": len(levels) - 1,
            "level_counts": levels, "longest_chain_packed": chain,
            "longest_chain_least_periods": [least_period(w) for w in words]}


def generate() -> dict:
    controls = literal_controls()
    rings = []
    for period in (1, 2, 4, 8):
        images, predecessors, digest = complete_map(period)
        trees = [tree(period, tail, images, predecessors) for tail in (2, 3)]
        rings.append({"period": period, "states": len(images),
                      "map_sha256_uint32_little_endian": digest, "trees": trees})
        print(f"period={period} states={len(images)} " + " ".join(
            f"tail={t['tail']} depth={t['maximum_shifts']} nodes={t['nodes']}"
            for t in trees), flush=True)
    return {"schema": "rule30-backward-tail-profiles-v1", "controls": controls,
            "rings": rings,
            "scope": "Exact finite profile trees and a bounded-period obstruction; no mortality theorem."}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--output", type=Path)
    group.add_argument("--verify", type=Path)
    args = parser.parse_args()
    result = generate()
    if args.verify:
        saved = json.loads(args.verify.read_text())
        assert result == saved, "saved certificate differs from complete replay"
        changed = json.loads(json.dumps(saved))
        changed["rings"][-1]["trees"][0]["maximum_shifts"] += 1
        assert changed != result
        print("PASS complete finite graphs, lasso phases, scalar edge replay, altered-bound rejection")
    else:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
        print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
