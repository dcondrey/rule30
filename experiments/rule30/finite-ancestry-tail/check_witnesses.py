"""Independently replay the ancestry-tail witnesses using scalar Rule 30.

This imports no builder or existing simulation engine. The all-width
theorem is proved in RESULTS.md; these controls check finite instances of
its new fiber parameterization and sharpness construction.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def step(cells: set[int]) -> set[int]:
    return {
        i for i in range(min(cells) - 1, max(cells) + 2)
        if (30 >> (4 * (i - 1 in cells) + 2 * (i in cells)
                   + (i + 1 in cells))) & 1
    }


def evolve(cells: set[int], count: int) -> set[int]:
    for _ in range(count):
        cells = step(cells)
    return cells


def decode(value: str, radius: int) -> set[int]:
    integer = int(value, 16)
    assert integer > 0 and integer.bit_length() == 2 * radius + 1
    return {i - radius for i in range(2 * radius + 1) if integer >> i & 1}


def check_fiber(record: dict) -> int:
    n, h = record["n"], record["h"]
    size = max(0, n - 2 * h - 1)
    assert record["future_length"] == size
    assert len(record["completions"]) == 1 << size
    radius = n - h
    reference_ancestor = evolve({0}, radius)
    reference_row = evolve(reference_ancestor, h)
    free = list(range(-radius + 1, -radius + 1 + size))
    payloads, words, outputs = set(), set(), set()
    for entry in record["completions"]:
        ancestor = decode(entry["ancestor_hex"], radius)
        row = decode(entry["row_hex"], n)
        assert min(ancestor) == -radius and max(ancestor) == radius
        assert ancestor - set(free) == reference_ancestor - set(free)
        payload = sum(int(i in ancestor) << j for j, i in enumerate(free))
        assert payload == entry["payload"]
        payloads.add(payload)
        assert evolve(ancestor, h) == row
        assert min(row) == -n and max(row) == n
        assert {i for i in row if i >= 0} == {i for i in reference_row if i >= 0}
        future = []
        running = row
        for _ in range(size):
            running = step(running)
            future.append(int(0 in running))
        assert future == entry["future"]
        words.add(tuple(future))
        outputs.add(frozenset(row))
    assert payloads == set(range(1 << size))
    assert len(words) == len(outputs) == 1 << size
    return len(outputs)


def check_sharpness(entry: dict) -> None:
    n, h = entry["n"], entry["h"]
    assert h == n // 2 - 1
    radius = n - h
    reference_ancestor = evolve({0}, radius)
    ancestor = decode(entry["ancestor_hex"], radius)
    assert ancestor ^ reference_ancestor == {-radius + 1}
    assert -radius in ancestor and -radius + 1 not in ancestor
    # The leftmost two cells are 10. Every nonzero finite Rule 30 image
    # starts with 11, so this ancestor has no finite predecessor.
    assert max(ancestor) == radius
    row = evolve(ancestor, h)
    assert row == decode(entry["row_hex"], n)
    reference_row = evolve({0}, n)
    differences = row ^ reference_row
    assert differences and max(differences) == -n + 2 * h + 1
    assert entry["rightmost_disagreement"] == max(differences) < 0
    assert min(row) == -n and max(row) == n
    assert {i for i in row if i >= 0} == {i for i in reference_row if i >= 0}


def main() -> None:
    path = HERE / "witnesses.json"
    data = json.loads(path.read_text())
    assert data["builder_sha256"] == hashlib.sha256(
        (HERE / "build_witnesses.py").read_bytes()
    ).hexdigest()
    expected = [(8, 2), (9, 2), (18, 7), (19, 7),
                (8, 4), (9, 4), (18, 9), (19, 9)]
    assert [(x["n"], x["h"]) for x in data["fibers"]] == expected
    completions = sum(check_fiber(record) for record in data["fibers"])
    assert [x["n"] for x in data["sharpness_witnesses"]] == [8, 9, 18, 19]
    for entry in data["sharpness_witnesses"]:
        check_sharpness(entry)

    # One more supposedly free future bit doubles the asserted fiber.
    bad_length = json.loads(json.dumps(data["fibers"][0]))
    bad_length["future_length"] += 1
    bad_bit = json.loads(json.dumps(data["fibers"][0]))
    bad_bit["completions"][0]["future"][0] ^= 1
    rejected = []
    for name, bad in (("one_extra_free_future_bit", bad_length),
                      ("altered_future_bit", bad_bit)):
        try:
            check_fiber(bad)
        except AssertionError:
            rejected.append(name)
        else:
            raise AssertionError(f"Incorrect fiber accepted: {name}")

    report = {
        "status": "passed",
        "new_suffix_fibers_checked": len(data["fibers"]),
        "new_completion_and_future_pairs_checked": completions,
        "sharpness_witnesses_checked": len(data["sharpness_witnesses"]),
        "negative_controls_rejected": rejected,
        "one_fewer_ancestor_suffices_refuted_by": [8, 9, 18, 19],
        "artifact_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "checker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "all_width_claim_is_supported_by": "the symbolic proof in RESULTS.md",
        "prior_censuses_rerun": False,
        "prize_problem_solved": False,
    }
    (HERE / "verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
