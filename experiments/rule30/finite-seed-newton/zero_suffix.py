"""Unique finite predecessors and an induction on initial nonzero bits."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from functools import cache
import hashlib
import json
from pathlib import Path

from supports import nonnegative
from survivors import CAP_PATH, cap_language, macro, word
from verify import numbered_rows


HERE = Path(__file__).resolve().parent
DRIVE = (0, 0, 1, 1)


def finite_predecessor_with_wall(row: int) -> tuple[int, int]:
    nonnegative(row, "row")
    if row == 0:
        return 0, 0
    result = 0
    center = right = 0
    for position in range(row.bit_length(), 0, -1):
        left = ((row >> (position - 1)) & 1) ^ (center | right)
        if position == 1:
            return result, left
        result |= left << (position - 2)
        right, center = center, left
    raise AssertionError("nonempty predecessor scan did not reach the wall")


def finite_predecessor(row: int, wall: int) -> int | None:
    nonnegative(row, "row")
    if type(wall) is not int or wall not in (0, 1):
        raise ValueError("wall must be an integer zero or one")
    before, recovered_wall = finite_predecessor_with_wall(row)
    return before if recovered_wall == wall else None


def inverse_history(row: int, blocks: int) -> tuple[int, ...] | None:
    nonnegative(row, "row")
    nonnegative(blocks, "blocks")
    result = [row]
    for time in range(4 * blocks - 1, -1, -1):
        before = finite_predecessor(result[-1], DRIVE[time % 4])
        if before is None:
            return None
        result.append(before)
    return tuple(reversed(result))


@cache
def cap_states() -> frozenset[int]:
    cap = next(c for c in json.loads(CAP_PATH.read_text()) if c["name"] == "X")
    assert cap["window"] == 14 and len(cap["states"]) == 15
    return frozenset(cap["states"])


def cap_prefix_width(row: int) -> int | None:
    nonnegative(row, "row")
    layers = 0
    while True:
        if row & 16383 in cap_states():
            return 7 * layers + 14
        if row & 127 != 2:
            return None
        layers += 1
        row >>= 7


def survivor_seed(row: int, blocks: int) -> int | None:
    history = inverse_history(row, blocks)
    if history is None or history[0] & 3 != 2:
        return None
    if any(value & 1 or cap_prefix_width(value) is not None for value in history[::4]):
        return None
    return history[0]


@dataclass(frozen=True)
class Stop:
    seed: int
    kind: str
    block: int
    prefix_width: int

    @property
    def cone_width(self) -> int:
        return self.prefix_width + 4 * self.block


def stopping_witness(seed: int, block_limit: int = 1000) -> Stop:
    nonnegative(seed, "seed")
    nonnegative(block_limit, "block_limit")
    if seed & 3 != 2:
        raise ValueError("seed must have initial head 01")
    row = seed
    for block in range(block_limit + 1):
        if row & 1:
            return Stop(seed, "rise", block, 1)
        width = cap_prefix_width(row)
        if width is not None:
            return Stop(seed, "cap", block, width)
        if block < block_limit:
            row = macro(row)
    raise RuntimeError(f"seed {seed} has no stopping witness through block {block_limit}")


def children(witness: Stop) -> tuple[int, ...]:
    return tuple(witness.seed | (1 << (position - 1))
                 for position in range(witness.seed.bit_length() + 1, witness.cone_width + 1))


def build_tree(max_ones: int = 4, block_limit: int = 1000) -> tuple[tuple[Stop, ...], ...]:
    if type(max_ones) is not int or max_ones < 1:
        raise ValueError("max_ones must be a positive integer")
    nonnegative(block_limit, "block_limit")
    seeds = (2,)
    result = []
    for depth in range(1, max_ones + 1):
        level = tuple(stopping_witness(seed, block_limit) for seed in seeds)
        result.append(level)
        if depth < max_ones:
            seeds = tuple(sorted(seed for witness in level for seed in children(witness)))
    return tuple(result)


def verify_tree(tree: tuple[tuple[Stop, ...], ...]) -> list[dict]:
    assert tree
    capture = cap_language()
    explicit_capture = cap_language(finite_zero_suffix=False)
    expected = {2}
    summaries = []
    for ones, level in enumerate(tree, 1):
        assert level
        assert len(level) == len({witness.seed for witness in level})
        assert {witness.seed for witness in level} == expected
        cells = inverse_steps = 0
        for witness in level:
            assert type(witness.seed) is int and witness.seed >= 0
            assert witness.seed & 3 == 2 and witness.seed.bit_count() == ones
            assert type(witness.block) is int and witness.block >= 0
            assert type(witness.prefix_width) is int and witness.prefix_width >= 1
            assert witness.kind in ("rise", "cap")
            previous = None
            for time, row in enumerate(numbered_rows(witness.seed, 4 * witness.block, DRIVE)):
                packed = sum(bit << position for position, bit in enumerate(row))
                cells += len(row)
                if previous is not None:
                    assert finite_predecessor(packed, DRIVE[(time - 1) % 4]) == previous
                    inverse_steps += 1
                previous = packed
                if time % 4:
                    continue
                captured = capture.accepts(word(packed))
                assert captured == (cap_prefix_width(packed) is not None)
                if time < 4 * witness.block:
                    assert not packed & 1 and not captured
                elif witness.kind == "rise":
                    assert packed & 1 and witness.prefix_width == 1
                else:
                    assert not packed & 1 and captured
                    prefix = tuple(row[:witness.prefix_width])
                    prefix += (0,) * (witness.prefix_width - len(prefix))
                    assert explicit_capture.accepts(prefix)
                    assert cap_prefix_width(packed) == witness.prefix_width
            assert witness.cone_width == witness.prefix_width + 4 * witness.block
        maximum = max(witness.block for witness in level)
        summaries.append({
            "initial_ones": ones, "nodes": len(level),
            "maximum_first_stop_block": maximum,
            "maximum_seed_width": max(witness.seed.bit_length() for witness in level),
            "maximum_initial_cone_width": max(witness.cone_width for witness in level),
            "sharp_seeds": [witness.seed for witness in level if witness.block == maximum],
            "numbered_rule_cells": cells, "zero_suffix_inverse_steps": inverse_steps,
        })
        expected = {seed for witness in level for seed in children(witness)}
    return summaries


def verify_inverse() -> dict:
    rows_checked = 0
    for wall in (0, 1):
        images = {}
        for seed in range(512):
            final = list(numbered_rows(seed, 1, (wall,)))[-1]
            packed = sum(bit << position for position, bit in enumerate(final))
            assert packed not in images
            images[packed] = seed
        for row in range(1024):
            assert finite_predecessor(row, wall) == images.get(row)
            rows_checked += 1
    capture = cap_language()
    histories_checked = 0
    for seed in range(64):
        for blocks in range(4):
            rows = tuple(sum(bit << position for position, bit in enumerate(row))
                         for row in numbered_rows(seed, 4 * blocks, DRIVE))
            assert inverse_history(rows[-1], blocks) == rows
            survives = seed & 3 == 2 and all(
                not row & 1 and not capture.accepts(word(row)) for row in rows[::4])
            assert survivor_seed(rows[-1], blocks) == (seed if survives else None)
            histories_checked += 1
    return {"one_step_output_rows": rows_checked, "complete_histories": histories_checked}


def main() -> None:
    tree = build_tree()
    summaries = verify_tree(tree)
    assert [entry["nodes"] for entry in summaries] == [1, 20, 363, 5801]
    assert [entry["maximum_first_stop_block"] for entry in summaries] == [2, 16, 29, 40]
    certificate = {"drive": DRIVE, "levels": [
        [{**asdict(witness), "seed": str(witness.seed)} for witness in level] for level in tree]}
    artifact = json.dumps(certificate, separators=(",", ":")) + "\n"
    name = "initial-bit-certificate.json"
    (HERE / name).write_text(artifact)
    report = {
        "status": "passed",
        "scope": "Exact zero-suffix inverse and initial-bit extension induction; every 01 seed with at most four initial ones rises or captures by block 40. General width divergence and entry to K union D remain open.",
        "inverse": verify_inverse(), "levels": summaries,
        "certificate": name,
        "certificate_sha256": hashlib.sha256(artifact.encode()).hexdigest(),
        "sha256": {filename: hashlib.sha256((HERE / filename).read_bytes()).hexdigest()
                   for filename in ("RESULTS.md", "zero_suffix.py", "test_zero_suffix.py",
                                    "supports.py", "survivors.py", "verify.py")},
        "cap_sha256": hashlib.sha256(CAP_PATH.read_bytes()).hexdigest(),
    }
    (HERE / "initial-bit-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "levels": summaries, "inverse": report["inverse"]}, indent=2))


if __name__ == "__main__":
    main()
