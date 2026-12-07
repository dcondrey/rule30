"""Exact 48-cone check of the driven-0001 three-prefix certificate.

No eventual lock or Rule 30 prize claim. Print deterministic JSON and optionally
save it with --output. All calculations use the standard library.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


TABLE = {
    (0, 0, 0): 0, (0, 0, 1): 1,
    (0, 1, 0): 1, (0, 1, 1): 1,
    (1, 0, 0): 1, (1, 0, 1): 0,
    (1, 1, 0): 0, (1, 1, 1): 0,
}
DRIVE = (0, 0, 0, 1)
PREFIXES = {4: "0010", 12: "0011", 14: "0111"}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def little_word(number: int, width: int) -> str:
    return "".join(str((number >> index) & 1) for index in range(width))


def scalar_cone(row: list[int]) -> tuple[list[int], list[int]]:
    trace = []
    for boundary in DRIVE:
        trace.append(row[0])
        row = [TABLE[(boundary if j == 0 else row[j - 1], row[j], row[j + 1])]
               for j in range(len(row) - 1)]
    return row, trace


def packed_step(row: int, boundary: int) -> int:
    return ((row << 1) | boundary) ^ (row | (row >> 1))


def build_report() -> dict:
    records = []
    for prefix in PREFIXES:
        for tail in range(16):
            initial = prefix | (tail << 4)
            row = [(initial >> j) & 1 for j in range(8)]
            scalar_end, scalar_trace = scalar_cone(row)
            packed = initial
            packed_trace = []
            for boundary in DRIVE:
                packed_trace.append(packed & 1)
                packed = packed_step(packed, boundary)
            a, b = tail & 1, (tail >> 1) & 1
            if prefix == 4:
                expected = 12 if (a, b) == (0, 1) else 4
            elif prefix == 12:
                expected = 4 if (a, b) == (0, 0) else 14
            else:
                expected = 12 if (a, b) == (0, 0) else 4
            scalar_integer = sum(bit << j for j, bit in enumerate(scalar_end))
            expected_trace = [0, int(prefix == 14), 1, 1]
            require(scalar_integer == expected == (packed & 15), "prefix transition failed")
            require(scalar_trace == expected_trace == packed_trace, "observation failed")
            require(not (prefix == 14 and expected == 14), "adjacent e=1 states found")
            records.append({
                "prefix": PREFIXES[prefix],
                "exterior_x5_through_x8": little_word(tail, 4),
                "returned_prefix": PREFIXES[expected],
                "neighbour_block": "".join(map(str, scalar_trace)),
            })

    occupied: set[int] = set()
    packed = 0
    entrance = []
    for time in range(9):
        scalar_integer = sum(1 << (i - 1) for i in occupied)
        require(scalar_integer == packed, "entrance generators disagree")
        entrance.append(packed)
        boundary = DRIVE[time % 4]
        occupied = {
            i for i in range(1, time + 2)
            if TABLE[(boundary if i == 1 else int(i - 1 in occupied),
                      int(i in occupied), int(i + 1 in occupied))]
        }
        packed = packed_step(packed, boundary)
    require(entrance == [0, 0, 0, 0, 1, 3, 5, 13, 20], "unexpected entrance states")
    require((entrance[8] & 15) == 4, "time-eight entrance failed")

    return {
        "schema_version": 1,
        "status": "exact invariant and one-bit observation reduction; no locking bound",
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "drive": "(0001)^infinity",
        "initial_right_row": "all zero",
        "left_pin_assumed": False,
        "cell_order": "increasing spatial index; first prefix character is site one",
        "complete_cones_checked": len(records),
        "entrance_packed_rows_times_0_through_8": entrance,
        "invariant_prefixes": list(PREFIXES.values()),
        "observation": "r_(4k...4k+3)=(0,e_k,1,1), k>=2; e_k=1 iff prefix is 0111",
        "no_adjacent_e_ones": True,
        "mismatch_identity": "M_(4q)(N)=sum_(k>=2,4k+1<N) [e_(k+q) != e_k]",
        "cones": records,
        "limitations": [
            "The prefix transition reads sites five and six; it is not autonomous.",
            "The driven boundary begins at zero and is not an actual singleton centre.",
            "No eventual-periodicity or sublogarithmic mismatch estimate for e is established.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    arguments = parser.parse_args()
    encoded = json.dumps(build_report(), indent=2, sort_keys=True) + "\n"
    if arguments.output is not None:
        arguments.output.write_text(encoded, encoding="utf-8")
    print(encoded, end="")


if __name__ == "__main__":
    main()
