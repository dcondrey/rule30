"""Initial-bit induction for the two remaining constant-wall entry branches."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json

from entry_returns import (
    HERE, RETURN_DRIVES, STABLE_THREE_BLOCK_HEADS, STABLE_TWO_BLOCK_HEADS,
)
from supports import nonnegative
from survivors import macro
from verify import numbered_rows
from zero_suffix import finite_predecessor


def branch_data(label: str) -> tuple[frozenset[int], tuple[int, ...], tuple[int, ...]]:
    if label == "a":
        return STABLE_TWO_BLOCK_HEADS, RETURN_DRIVES[0][1], (15, 23)
    if label == "c":
        return STABLE_THREE_BLOCK_HEADS, RETURN_DRIVES[2][1], (2,)
    raise ValueError("branch must be a or c")


def exit_prefix_width(row: int, label: str) -> int | None:
    nonnegative(row, "row")
    guard, _, _ = branch_data(label)
    for width in range(1, 6):
        mask = (1 << width) - 1
        if all(row & mask != head & mask for head in guard):
            return width
    return None


@dataclass(frozen=True)
class BranchStop:
    seed: int
    returns: int
    prefix_width: int

    def cone_width(self, label: str) -> int:
        return self.prefix_width + len(branch_data(label)[1]) * self.returns


def stopping_witness(seed: int, label: str, return_limit: int = 1000) -> BranchStop:
    nonnegative(seed, "seed")
    nonnegative(return_limit, "return_limit")
    guard, drive, _ = branch_data(label)
    if seed & 31 not in guard:
        raise ValueError("seed must start in the branch guard")
    row = seed
    for returns in range(return_limit + 1):
        width = exit_prefix_width(row, label)
        if width is not None:
            return BranchStop(seed, returns, width)
        if returns < return_limit:
            row = macro(row, drive)
    raise RuntimeError(f"branch {label} seed {seed} has no exit through return {return_limit}")


def children(witness: BranchStop, label: str) -> tuple[int, ...]:
    guard, _, _ = branch_data(label)
    return tuple(seed for position in range(witness.seed.bit_length() + 1,
                                            witness.cone_width(label) + 1)
                 if (seed := witness.seed | (1 << (position - 1))) & 31 in guard)


def build_tree(label: str, max_ones: int, return_limit: int = 1000
               ) -> tuple[tuple[BranchStop, ...], ...]:
    _, _, seeds = branch_data(label)
    if type(max_ones) is not int or max_ones < seeds[0].bit_count():
        raise ValueError("max_ones must cover the branch's initial roots")
    nonnegative(return_limit, "return_limit")
    result = []
    for ones in range(seeds[0].bit_count(), max_ones + 1):
        level = tuple(stopping_witness(seed, label, return_limit) for seed in seeds)
        result.append(level)
        if ones < max_ones:
            seeds = tuple(sorted(seed for witness in level for seed in children(witness, label)))
    return tuple(result)


def verify_tree(label: str, tree: tuple[tuple[BranchStop, ...], ...]) -> list[dict]:
    guard, drive, roots = branch_data(label)
    assert tree
    expected = set(roots)
    summaries = []
    for ones, level in enumerate(tree, roots[0].bit_count()):
        assert level and len(level) == len({witness.seed for witness in level})
        assert {witness.seed for witness in level} == expected
        cells = inverse_steps = 0
        for witness in level:
            assert type(witness.seed) is int and witness.seed >= 0
            assert witness.seed & 31 in guard and witness.seed.bit_count() == ones
            assert type(witness.returns) is int and witness.returns > 0
            assert type(witness.prefix_width) is int and 1 <= witness.prefix_width <= 5
            previous = None
            for time, row in enumerate(numbered_rows(witness.seed,
                                                     len(drive) * witness.returns, drive)):
                packed = sum(bit << position for position, bit in enumerate(row))
                cells += len(row)
                if previous is not None:
                    assert finite_predecessor(packed, drive[(time - 1) % len(drive)]) == previous
                    inverse_steps += 1
                previous = packed
                if time % len(drive):
                    continue
                returns = time // len(drive)
                if returns < witness.returns:
                    assert packed & 31 in guard
                else:
                    assert packed & 31 not in guard
                    width = witness.prefix_width
                    mask = (1 << width) - 1
                    assert all(packed & mask != head & mask for head in guard)
                    if width > 1:
                        smaller = (1 << (width - 1)) - 1
                        assert any(packed & smaller == head & smaller for head in guard)
        maximum = max(witness.returns for witness in level)
        summaries.append({
            "initial_ones": ones, "nodes": len(level), "maximum_first_exit_return": maximum,
            "maximum_initial_cone_width": max(witness.cone_width(label) for witness in level),
            "sharp_seed": min(witness.seed for witness in level if witness.returns == maximum),
            "numbered_rule_cells": cells, "zero_suffix_inverse_steps": inverse_steps,
        })
        expected = {seed for witness in level
                    for exponent in range(witness.seed.bit_length(),
                                          witness.prefix_width + len(drive) * witness.returns)
                    if (seed := witness.seed + 2 ** exponent) & 31 in guard}
    return summaries


def main() -> None:
    trees = {label: build_tree(label, max_ones) for label, max_ones in (("a", 6), ("c", 4))}
    summaries = {label: verify_tree(label, tree) for label, tree in trees.items()}
    assert [row["nodes"] for row in summaries["a"]] == [2, 27, 281]
    assert [row["maximum_first_exit_return"] for row in summaries["a"]] == [2, 6, 9]
    assert [row["nodes"] for row in summaries["c"]] == [1, 46, 703, 7530]
    assert [row["maximum_first_exit_return"] for row in summaries["c"]] == [4, 5, 7, 15]
    certificate = {
        label: {"drive": branch_data(label)[1], "guard": sorted(branch_data(label)[0]),
                "levels": [[{**asdict(witness), "seed": str(witness.seed)} for witness in level]
                           for level in tree]}
        for label, tree in trees.items()
    }
    artifact = json.dumps(certificate, separators=(",", ":")) + "\n"
    name = "branch-induction-certificate.json"
    (HERE / name).write_text(artifact)
    report = {
        "status": "passed",
        "scope": "Every finite a-guard seed with at most six initial ones exits by return nine; "
                 "every finite c-guard seed with at most four initial ones exits by return fifteen. "
                 "All widths and exact zero suffixes are included. The universal statements (60) "
                 "and (71), and unrestricted finite entry termination, remain unproved.",
        "branches": summaries, "certificate": name,
        "certificate_sha256": hashlib.sha256(artifact.encode()).hexdigest(),
        "sha256": {filename: hashlib.sha256((HERE / filename).read_bytes()).hexdigest()
                   for filename in ("RESULTS.md", "branch_induction.py", "test_branch_induction.py",
                                    "entry_returns.py", "survivors.py", "verify.py", "zero_suffix.py")},
    }
    (HERE / "branch-induction-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "scope", "branches")}, indent=2))


if __name__ == "__main__":
    main()
