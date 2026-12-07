"""Exact correlated-block controls; no pushdown or periodicity claim."""
from __future__ import annotations

from collections import deque
import hashlib
import itertools
import json
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
SOURCE = ROOT / "experiments/rule30/right-response-target/check_targets.py"
oracle = runpy.run_path(str(SOURCE))


def predecessors(output: int, width: int, boundary: int, rule: int) -> set[int]:
    assert width >= 1 and 0 <= output < 1 << width
    assert boundary in (0, 1) and rule in (30, 90)
    candidates = set()
    for center, right in itertools.product((0, 1), repeat=2):
        parent = (center << (width - 1)) | (right << width)
        for j in range(width, 0, -1):
            bit = (output >> (j - 1)) & 1
            left = bit ^ ((center | right) if rule == 30 else right)
            if j > 1:
                parent |= left << (j - 2)
            else:
                if left == boundary:
                    candidates.add(parent)
            center, right = left, center
    return candidates


def terminal_seeds(word: tuple[int, ...], desired: int, rule: int) -> set[int]:
    frontier = {desired}
    width = 1
    for boundary in reversed(word):
        branches = [parent for output in frontier
                    for pair in itertools.product((0, 1), repeat=2)
                    if (parent := queue_candidate(output, width, boundary, rule, pair)) is not None]
        assert len(branches) == len(set(branches))
        frontier = set(branches)
        width += 1
    return frontier


def queue_candidate(output: int, width: int, boundary: int, rule: int,
                    pair: tuple[int, int]) -> int | None:
    marker = object()
    queue = deque((output >> j) & 1 for j in range(width - 1, -1, -1))
    queue.append(marker)
    center, right = pair
    queue.append(right)
    queue.append(center)
    boundary_ok = False
    while queue[0] is not marker:
        bit = queue.popleft()
        left = bit ^ ((center | right) if rule == 30 else right)
        if queue[0] is marker:
            boundary_ok = left == boundary
        else:
            queue.append(left)
        center, right = left, center
        assert len(queue) <= width + 3
    queue.popleft()
    assert len(queue) == width + 1
    if not boundary_ok:
        return None
    parent = 0
    while queue:
        parent = (parent << 1) | queue.popleft()
    return parent


def main() -> None:
    block_checks = 0
    word_checks = 0
    seed_checks = 0
    zero_checks = 0
    for rule in (30, 90):
        for width in range(1, 9):
            mask = (1 << width) - 1
            for boundary in (0, 1):
                expected = [set() for _ in range(1 << width)]
                for parent in range(1 << (width + 1)):
                    out = oracle["step_table"](parent, boundary, rule) & mask
                    expected[out].add(parent)
                for out, parents in enumerate(expected):
                    assert predecessors(out, width, boundary, rule) == parents
                    assert {parent for pair in itertools.product((0, 1), repeat=2)
                            if (parent := queue_candidate(out, width, boundary, rule, pair))
                            is not None} == parents
                    block_checks += 1
        for length in range(8):
            for word in itertools.product((0, 1), repeat=length):
                expected = [set(), set()]
                for seed in range(1 << (length + 1)):
                    row = seed
                    for boundary in word:
                        row = oracle["step_packed"](row, boundary, rule)
                    expected[row & 1].add(seed)
                    seed_checks += 1
                for desired in (0, 1):
                    assert terminal_seeds(word, desired, rule) == expected[desired]
                    word_checks += 1
    for length in range(1, 11):
        expected = {(0,) * (length + 2),
                    (1,) * length + (0, 1),
                    (1,) * (length + 1) + (0,),
                    (1,) * (length + 2)}
        actual = set()
        for block in itertools.product((0, 1), repeat=length + 2):
            if all(oracle["step_table"](
                    block[j] | (block[j + 1] << 1), block[j - 1], 30) & 1 == 0
                   for j in range(1, length + 1)):
                actual.add(block)
            zero_checks += 1
        assert actual == expected
    control = {(0, 0, 0, 0), (0, 1, 0, 1),
               (1, 0, 1, 0), (1, 1, 1, 1)}
    assert {block for block in itertools.product((0, 1), repeat=4)
            if all(block[j - 1] == block[j + 1] for j in (1, 2))} == control
    receipt = {
        "scope": "Exact finite correlated-frontier checks; CFL, unary regularity and P1 remain open.",
        "predecessor_block_checks": block_checks,
        "terminal_word_observation_checks": word_checks,
        "forward_seed_word_checks": seed_checks,
        "zero_block_candidates_checked": zero_checks,
        "source_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                          for path in (Path(__file__).resolve(), SOURCE)},
    }
    (HERE / "correlated_frontier_checks.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
