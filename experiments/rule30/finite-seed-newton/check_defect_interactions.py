"""Independently replay selected remote packet witnesses with numbered gates."""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from survivors import CAP_PATH
from verify import numbered_rows
from zero_suffix import finite_predecessor


HERE = Path(__file__).resolve().parent


def verify_capture(seed: int, claimed: dict, block_limit: int) -> dict:
    while seed & 127 == 2:
        seed >>= 7
    minimum = claimed["minimum_debt"]
    assert type(minimum) is int and minimum <= 0
    layers = 1 - minimum
    shielded = (seed << (7 * layers)) + sum(2 << (7 * j) for j in range(layers))
    caps = set(next(item for item in json.loads(CAP_PATH.read_text()) if item["name"] == "X")["states"])
    stop = claimed["block"]
    assert stop is None or type(stop) is int and 0 <= stop <= block_limit
    horizon = block_limit if stop is None else stop
    observed_minimum = 0
    minimum_front = initial_front = None
    previous = None
    old_debt = 0
    restored = set()
    reuse = None
    crossings = None
    cells = 0
    for time, row in enumerate(numbered_rows(shielded, 4 * horizon, (0, 0, 1, 1))):
        packed = sum(bit << index for index, bit in enumerate(row))
        cells += len(row)
        if previous is not None:
            assert finite_predecessor(packed, (0, 0, 1, 1)[(time - 1) % 4]) == previous
        previous = packed
        if time % 4:
            continue
        counter = 0
        current = packed
        while current & 127 == 2:
            counter += 1
            current >>= 7
        assert counter > 0
        debt = counter - layers
        observed_minimum = min(observed_minimum, debt)
        differing = [position for position in range(1, 8)
                     if (current >> (position - 1)) & 1 != int(position == 2)]
        assert differing
        local_front = min(differing)
        front = 7 * debt + local_front
        if initial_front is None:
            initial_front = local_front
            minimum_front = front
        minimum_front = min(minimum_front, front)
        block = time // 4
        assert (current & 16383 in caps) == (stop is not None and block == stop)
        if debt > old_debt:
            interval = old_debt, debt
            if interval in restored and reuse is None:
                reuse = [block - 1, *interval]
            candidates = set()
            for left, right in restored:
                a, b = interval
                if left < a < right < b or a < left < b < right:
                    candidates.add((left, right, a, b))
            if candidates and crossings is None:
                crossings = candidates
            restored.add(interval)
        old_debt = debt
    assert claimed["initial_front"] == initial_front
    assert claimed["minimum_front"] == minimum_front
    assert claimed["minimum_debt"] == observed_minimum
    assert claimed["final_debt"] == debt
    assert claimed["final_core"] == current
    assert claimed["first_reuse"] == reuse
    if crossings is None:
        assert claimed["first_crossing"] is None
    else:
        assert tuple(claimed["first_crossing"]) in crossings
    return {"numbered_rule_cells": cells, "initial_front": initial_front,
            "excursion": initial_front - minimum_front}


def verify_run(directory: Path) -> dict:
    manifest = json.loads((directory / "manifest.json").read_text())
    for filename, expected in manifest["sha256"].items():
        assert hashlib.sha256((HERE / filename).read_bytes()).hexdigest() == expected, filename
    expected = {(gap, buffer): limit for gap, buffer, limit in manifest["jobs"]}
    assert len(expected) == len(manifest["jobs"])
    counts = Counter()
    checked = {}
    summaries = []
    files = sorted(directory.glob("gap-*.json"))
    assert len(files) == len(expected)
    for path in files:
        shard = json.loads(path.read_text())
        gap, buffer, limit = shard["gap"], shard["buffer"], shard["block_limit"]
        assert expected.pop((gap, buffer)) == limit
        assert shard["counts"]["pairs"] == 127 ** 2
        assert shard["counts"]["initial_01"] == 31 * 127
        counts.update(shard["counts"])
        for label, record in shard["examples"].items():
            assert record["gap"] == gap and record["buffer"] == buffer
            left, right = record["left"], record["right"]
            assert 1 <= left < 128 and 1 <= right < 128
            periods = gap + buffer + 2
            lattice = sum(2 << (7 * j) for j in range(periods))
            seed = lattice ^ left ^ (right << (7 * (gap + 1)))
            assert str(seed) == record["seed"]
            rows = ((seed, record["pair"]), (lattice ^ left, record["left_alone"]),
                    (lattice ^ (right << (7 * (gap + 1))), record["right_alone"]))
            for initial, claimed in rows:
                key = initial, json.dumps(claimed, sort_keys=True), limit
                if key not in checked:
                    checked[key] = verify_capture(initial, claimed, limit)
            pair, a, b = record["pair"], record["left_alone"], record["right_alone"]
            if label.startswith("parallel"):
                assert pair["block"] > max(a["block"], b["block"])
            if label.startswith("serial"):
                assert pair["block"] > a["block"] + b["block"]
            if label.startswith("excursion"):
                assert pair["initial_front"] - pair["minimum_front"] > (
                    a["initial_front"] - a["minimum_front"] + b["initial_front"] - b["minimum_front"])
            if label.endswith("nonnegative_01"):
                assert seed & 3 == 2 and pair["minimum_debt"] == 0
            if label.startswith("reused"):
                assert pair["first_reuse"] is not None
            if label.startswith("crossing"):
                assert pair["first_crossing"] is not None
        summaries.append({key: shard[key] for key in shard if key != "examples"})
    assert not expected
    crossing_path = directory / "crossing-search.json"
    crossing = json.loads(crossing_path.read_text())
    for filename, expected_hash in crossing["sha256"].items():
        assert hashlib.sha256((HERE / filename).read_bytes()).hexdigest() == expected_hash, filename
    assert crossing["prefix_bits"] == 18
    assert crossing["prefixes"] == [74890, 131046, 140426, 196582, 205962, 262118]
    sampled = sampled_unresolved = sampled_crossings = 0
    for batch in crossing["batches"]:
        sampled += batch["draws"]
        sampled_unresolved += batch["unresolved"]
        sampled_crossings += int(batch["crossing"] is not None)
        for label in ("crossing", "reuse", "longest"):
            record = batch[label]
            if record is None:
                continue
            initial, claimed = int(record["seed"]), record["capture"]
            key = initial, json.dumps(claimed, sort_keys=True), crossing["block_limit"]
            if key not in checked:
                checked[key] = verify_capture(initial, claimed, crossing["block_limit"])
    return {"status": "passed", "counts": dict(counts), "shards": summaries,
            "targeted_sample": {"cores": sampled, "unresolved": sampled_unresolved,
                                "crossings": sampled_crossings},
            "independent_finite_histories": len(checked),
            "numbered_rule_cells": sum(item["numbered_rule_cells"] for item in checked.values()),
            "scope": "Independent numbered-rule replay of all selected counterexamples and extremal "
                     "records, retaining exact zero-suffix histories. Full-run counts are producer "
                     "measurements, not an all-width theorem.",
            "run_sha256": {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                           for path in [directory / "manifest.json", crossing_path, *files]},
            "sha256": {filename: hashlib.sha256((HERE / filename).read_bytes()).hexdigest()
                       for filename in ("RESULTS.md", "check_defect_interactions.py",
                                        "test_defect_interactions.py", "verify.py", "zero_suffix.py")},
            "cap_sha256": hashlib.sha256(CAP_PATH.read_bytes()).hexdigest()}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    report = verify_run(args.directory)
    (HERE / "defect-interaction-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "counts", "independent_finite_histories",
                                                 "numbered_rule_cells", "scope")}, indent=2))


if __name__ == "__main__":
    main()
