"""Numbered-rule checks and sound positive/negative K-entry certificates."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from supports import DrivenSupports, K, driven_supports, nonnegative


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CAP_PATH = HERE.parent / "safe-invariant-multi/caps.json"


def numbered_block(
    state: int, exterior: int, width: int, drive: tuple[int, ...] = (0, 0, 0, 1)
) -> tuple[int, tuple[int, ...]]:
    row = tuple((state >> i) & 1 for i in range(width)) + tuple(
        (exterior >> i) & 1 for i in range(4)
    )
    pattern = []
    for wall in drive:
        if wall == 0:
            pattern.append(row[0])
        padded = (wall, *row)
        row = tuple(
            (30 >> (4 * padded[i - 1] + 2 * padded[i] + padded[i + 1])) & 1
            for i in range(1, len(row))
        )
    return sum(bit << i for i, bit in enumerate(row)), tuple(pattern)


def avoidance_cap() -> tuple[int, frozenset[int]]:
    caps = json.loads(CAP_PATH.read_text())
    source = next(cap for cap in caps if cap["name"] == "X")
    assert source["window"] == 14 and len(source["states"]) == 15
    states = frozenset(4 * state for state in source["states"])
    assert len(states) == 15 and all(state & 15 == 8 for state in states)
    for state in states:
        for exterior in range(16):
            successor, pattern = numbered_block(state, exterior, 16)
            assert successor in states and pattern == (0, 0, 0)
    return 16, states


def relay_check(initial: int, width: int, expected: tuple[int, ...]) -> None:
    for final_neighbor in (0, 1):
        row = tuple((initial >> i) & 1 for i in range(width))
        last_column = []
        pattern = []
        for phase, wall in enumerate((0, 0, 0, 1)):
            last_column.append(row[-1])
            if wall == 0:
                pattern.append(row[0])
            neighbor = (0, 0, 1, final_neighbor)[phase]
            padded = (wall, *row, neighbor)
            row = tuple(
                (30 >> (4 * padded[i - 1] + 2 * padded[i] + padded[i + 1])) & 1
                for i in range(1, width + 1)
            )
        assert sum(bit << i for i, bit in enumerate(row)) == initial
        assert last_column == [0, 0, 0, 1] and tuple(pattern) == expected


def negative_family_certificate() -> frozenset[int]:
    _, outer_cap = avoidance_cap()
    cap = frozenset(state >> 1 for state in outer_cap)
    assert all(state & 15 in K for state in cap)
    for state in cap:
        for exterior in range(16):
            successor, pattern = numbered_block(state, exterior, 15)
            assert successor in cap and pattern == (0, 0, 1)
    relay_check(4, 7, (0, 0, 1))
    relay_check(0, 1, (0, 0, 0))
    return cap


def negative_family(row: int, cap: frozenset[int]) -> dict | None:
    nonnegative(row, "row")
    if row & 1:
        return None
    rest = row >> 1
    layers = 0
    while True:
        if rest & ((1 << 15) - 1) in cap:
            width = 16 + 7 * layers
            return {
                "certificate": "existing 0 D^m Z family",
                "relay_layers": layers,
                "certificate_width": width,
                "certificate_prefix": row & ((1 << width) - 1),
            }
        if rest & 127 != 4:
            return None
        rest >>= 7
        layers += 1


def classify(cone: DrivenSupports) -> dict:
    first = cone.first_k_entry()
    if first is not None:
        return {"status": "enters_K", "first_entry_time": first}
    cap = negative_family_certificate()
    for time in range(0, cone.horizon + 1, 4):
        row = cone.prefix(time, cone.seed.bit_length() + time)
        witness = negative_family(row, cap)
        if witness is not None:
            return {
                "status": "never_enters_K",
                "avoidance_certificate_time": time,
                **witness,
            }
    return {"status": "unresolved", "checked_through_time": cone.horizon}


def numbered_rows(seed: int, horizon: int, drive: tuple[int, ...] = (0, 0, 0, 1)):
    row = tuple((seed >> i) & 1 for i in range(seed.bit_length()))
    for time in range(horizon + 1):
        yield row
        if time == horizon:
            break
        padded = (drive[time % len(drive)], *row, 0, 0)
        row = tuple(
            (30 >> (4 * padded[i - 1] + 2 * padded[i] + padded[i + 1])) & 1
            for i in range(1, len(row) + 2)
        )


def verify_cone(seed: int, horizon: int) -> dict:
    cone = driven_supports(seed, horizon)
    observations = bytearray()
    comparisons = 0
    for time, row in enumerate(numbered_rows(seed, horizon)):
        observations.append(cone.prefix(time))
        for position in range(1, seed.bit_length() + time + 3):
            expected = row[position - 1] if position <= len(row) else 0
            assert cone.cell(time, position) == expected, (seed, time, position)
            comparisons += 1
    return {
        "seed": seed,
        "horizon": horizon,
        "numbered_rule_cell_comparisons": comparisons,
        "four_cell_trace_sha256": hashlib.sha256(observations).hexdigest(),
        **classify(cone),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--horizon", type=int, default=64)
    args = parser.parse_args()
    if args.seed is not None:
        print(json.dumps(verify_cone(args.seed, args.horizon), indent=2))
        return
    width, states = avoidance_cap()
    for prefix in K:
        for exterior in range(16):
            assert numbered_block(prefix, exterior, 4)[0] in K
    cases = [verify_cone(seed, horizon) for seed, horizon in (
        (0, 8), (1, 4), (2, 60), (8, 8), (24, 8), (39382602, 480),
    )]
    assert [case["status"] for case in cases] == [
        "enters_K", "enters_K", "enters_K", "never_enters_K",
        "never_enters_K", "enters_K",
    ]
    assert [case.get("first_entry_time") for case in cases] == [8, 4, 60, None, None, 480]
    pumped = []
    for layers in (1, 2, 3):
        seed = (2088 << (7 * layers)) | sum(8 << (7 * k) for k in range(layers))
        case = verify_cone(seed, 0)
        assert case["status"] == "never_enters_K" and case["relay_layers"] == layers
        pumped.append(case)
    seed_family = []
    for layers in (2, 4, 8):
        seed = sum(8 << (7 * k) for k in range(layers))
        case = verify_cone(seed, 8)
        assert case["status"] == "never_enters_K" and case["relay_layers"] == layers - 1
        assert case["avoidance_certificate_time"] == 8
        seed_family.append(case)
    catalog = ROOT / "data/research-metadata/rule30_research_db.jsonl"
    report = {
        "status": "passed",
        "scope": "Finite cone checks and closed-cylinder certificates; no total K-entry decider.",
        "K_closure_cones": 48,
        "avoidance_cap": {"width": width, "states": sorted(states), "complete_cones": 240},
        "negative_family": {
            "pattern": "0 (0010000)^m Z",
            "positive_cap_complete_cones": 240,
            "relay_interface_cases": 4,
            "scope": "All m by composition of the cap and checked interfaces.",
            "cases": pumped,
            "truncated_relay_seed_cases": seed_family,
        },
        "cases": cases,
        "catalog_comparison": {
            "catalog_sha256": hashlib.sha256(catalog.read_bytes()).hexdigest(),
            "retained_context": [
                "r30-newton-arbitrary-diagonal-extension",
                "r30-ext-nersissian-2026-diagonal-periods",
                "r30-bc-0001-three-state-invariant",
                "r30-ob-k-union-d-invariance",
                "r30-si-0011-0001-cap-families",
            ],
        },
        "sha256": {
            str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (HERE / "RESULTS.md", HERE / "supports.py", HERE / "test_supports.py",
                         HERE / "verify.py", HERE / "closure.py", HERE / "termination.py", CAP_PATH)
        },
    }
    (HERE / "verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "cases": cases}, indent=2))


if __name__ == "__main__":
    main()
