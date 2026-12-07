"""Verify existing periodic cylinders and their sharp finite-left deadlines.

The mathematical proof is in RESULTS-r1-cylinder-deadlines.md. No source
certificate or frozen search engine is modified. Only the standard library
is used.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "r1-isolated-column/torus_prefix_cuts.json"


def encode(word):
    return sum(int(bit) << i for i, bit in enumerate(word))


def lookup(a, b, c):
    return (30 >> (4 * a + 2 * b + c)) & 1


def first_failure(left_bits, prefix, tail, deadline):
    """Ordinary finite-row evolution with ample space left of the support."""
    depth = len(left_bits)
    offset = deadline + depth + 2
    row = sum(bit << (offset - j) for j, bit in enumerate(left_bits, 1))
    row |= encode(prefix) << (offset + 1)
    row |= tail << (offset + 1 + len(prefix))
    for time in range(deadline + 1):
        if ((row >> offset) & 1) != (time & 1):
            return time
        row = (row << 1) ^ (row | (row >> 1))
    raise AssertionError("alternating prefix exceeded the proved deadline")


def scalar_first_failure(left_bits, prefix, tail, deadline):
    cells = {-j for j, bit in enumerate(left_bits, 1) if bit}
    cells.update(i for i, bit in enumerate(prefix, 1) if bit == "1")
    cells.update(len(prefix) + 1 + i for i in range(tail.bit_length()) if (tail >> i) & 1)
    for time in range(deadline + 1):
        if int(0 in cells) != (time & 1):
            return time
        cells = {i for i in range(min(cells) - 1, max(cells) + 2)
                 if lookup(int(i - 1 in cells), int(i in cells), int(i + 1 in cells))}
    raise AssertionError("scalar evolution exceeded the proved deadline")


def audit_witness(witness):
    cert = witness["full_blocker"]
    period = witness["T"]
    base = tuple(map(int, witness["initial_row"]))
    space = len(base)
    prefix = cert["prefix_x1_to_xN"]
    width = len(prefix)
    expected_trace = tuple(map(int, cert["r_trace"]))
    assert prefix == "".join(str(base[i % space]) for i in range(1, width + 1))
    assert (width, period, space) in ((124, 10, 155), (104, 14, 728))

    # Independently verify the full periodic reference diagram.
    row = base
    for t in range(period):
        assert row[0] == t % 2 and row[1] == expected_trace[t]
        row = tuple(lookup(row[(i - 1) % space], row[i], row[(i + 1) % space])
                    for i in range(space))
    assert row == base

    # Recheck every complete return cone, retaining every prefix cell.
    start = encode(prefix)
    for tail in range(1 << period):
        row = start | (tail << width)
        remaining = width + period
        for t in range(period):
            assert (row & 1) == expected_trace[t]
            row = (((row << 1) | (t & 1)) ^ (row | (row >> 1)))
            remaining -= 1
            row &= (1 << remaining) - 1
        assert row == start

    # The periodic column-pair recurrence reconstructs the same entire left row.
    middle = tuple(t & 1 for t in range(period))
    right = expected_trace
    for j in range(1, space + 1):
        left = tuple(middle[(t + 1) % period] ^ (middle[t] | right[t])
                     for t in range(period))
        assert left[0] == base[-j % space]
        right, middle = middle, left

    deadlines = []
    sharp_checks = 0
    for depth in range(space):
        gap = next(q for q in range(1, space + 1) if base[-(depth + q) % space])
        deadline = depth + gap
        left = [base[-j % space] for j in range(1, depth + 1)]
        assert first_failure(left, prefix, 0, deadline) == deadline
        sharp_checks += 1
        deadlines.append({"depth_residue": depth, "extra_steps": gap})
    gap_max = max(item["extra_steps"] for item in deadlines)
    assert gap_max == {124: 7, 104: 10}[width]

    # Bounded arbitrary-left controls, plus a changed far-right continuation.
    arbitrary_checks = 0
    other_tail = int("1011010011100101", 2)
    for depth in range(9):
        deadline = depth + deadlines[depth]["extra_steps"]
        for bits in range(1 << depth):
            left = [(bits >> j) & 1 for j in range(depth)]
            assert first_failure(left, prefix, other_tail, deadline) <= deadline
            arbitrary_checks += 1
    for depth in (space - 1, space, space + 1, 2 * space):
        gap = deadlines[depth % space]["extra_steps"]
        left = [base[-j % space] for j in range(1, depth + 1)]
        assert first_failure(left, prefix, other_tail, depth + gap) == depth + gap
        sharp_checks += 1

    scalar_cases = []
    for depth in (0, 2, 9, width + 17):
        gap = deadlines[depth % space]["extra_steps"]
        left = [base[-j % space] for j in range(1, depth + 1)]
        got = scalar_first_failure(left, prefix, 1 | (1 << 4) | (1 << 16), depth + gap)
        assert got == depth + gap
        scalar_cases.append({"depth": depth, "first_failure": got})

    return {
        "right_prefix_width": width, "right_prefix": prefix,
        "reference_spatial_period": space, "neighbour_period": period,
        "full_return_cones_checked": 1 << period,
        "reference_torus_cells_checked": space * period,
        "uniform_deadline_extra": gap_max,
        "sharp_truncated_left_cases": sharp_checks,
        "arbitrary_left_cases": arbitrary_checks,
        "independent_scalar_first_failure_cases": scalar_cases,
        "first_forced_left_one": next(j for j in range(1, space + 1) if base[-j % space]),
        "deadline_gaps_by_depth_residue": deadlines,
    }


def main():
    data = json.loads(SOURCE.read_text())
    reports = [audit_witness(w) for w in data["witnesses"] if w["full_blocker"]]
    assert len(reports) == 2
    result = {
        "status": "PASS",
        "scope": "Sharp deadlines for the two certified right-prefix families; no all-seed P1 theorem.",
        "source_certificate_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "witnesses": reports,
    }
    Path(__file__).with_name("r1-cylinder-deadline-audit.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "witnesses": [
        {key: val for key, val in w.items() if key not in ("right_prefix", "deadline_gaps_by_depth_residue")}
        for w in reports]}))


if __name__ == "__main__":
    main()
