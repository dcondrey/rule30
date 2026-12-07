#!/usr/bin/env python3
"""Exact controls for the invariant domain of the unguarded tail quotient."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from trace_tail_quotient import rule30


def global_normalize(row: int) -> int:
    while row:
        top = row.bit_length() - 1
        triple = ((row << 2) >> top) & 7
        if triple == 6:
            row ^= 1 << top
        elif triple == 5:
            row ^= (1 << top) | (1 << (top - 1))
        else:
            return row
    return row


def normal_form_formula(row: int) -> int:
    if not row:
        return 0
    top = row.bit_length() - 1
    bit = lambda index: (row >> index) & 1 if index >= 0 else 0
    for left in range(top - 2, -3, -1):
        if bit(left) == bit(left + 1):
            boundary = left + 2
            return (row & ((1 << boundary) - 1)) | (1 << boundary)
    raise AssertionError("The implicit zero tail must terminate reduction")


def truth_step(row: int) -> int:
    result = 0
    for index in range(row.bit_length() + 2):
        def bit(at):
            return (row >> at) & 1 if at >= 0 else 0
        neighborhood = 4 * bit(index - 2) + 2 * bit(index - 1) + bit(index)
        result |= ((30 >> neighborhood) & 1) << index
    return result


def generate() -> dict:
    cases = cone_checks = irreducibles = 0
    for row in range(1, 1 << 12):
        reduced = global_normalize(row)
        assert reduced == normal_form_formula(row)
        assert (row & -row) == (reduced & -reduced)
        assert global_normalize(rule30(row)) == rule30(reduced)
        assert global_normalize(rule30(reduced)) == rule30(reduced)
        if row == reduced:
            irreducibles += 1
        a = (row & -row).bit_length() - 1
        x, y = row, reduced
        for time in range(17):
            difference = x ^ y
            # At time t the packed origin is -t, so physical coordinate
            # a+t is packed coordinate a+2t.
            assert difference & ((1 << (a + 2 * time)) - 1) == 0
            assert difference.bit_length() <= row.bit_length() + 2 * time
            x, y = rule30(x), rule30(y)
            cone_checks += 1
        cases += 1
    scalar_cases = 0
    for row in range(1, 1 << 9):
        assert truth_step(row) == rule30(row)
        assert global_normalize(truth_step(row)) == truth_step(global_normalize(row))
        scalar_cases += 1
    singleton = 1
    for _ in range(129):
        assert global_normalize(singleton) == singleton
        singleton = truth_step(singleton)
    return {
        "schema": "rule30-trace-quotient-scope-v1",
        "scope": "Controls of the symbolic proof, not a trace-distinguishing bound",
        "word_controls": cases,
        "irreducible_words_in_controls": irreducibles,
        "escaping_cone_controls": cone_checks,
        "scalar_kernel_controls": scalar_cases,
        "singleton_orbit_rows": 129,
        "irreducible_tail_map": {"001": "111", "111": "001"},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--output", type=Path)
    group.add_argument("--verify", type=Path)
    args = parser.parse_args()
    result = generate()
    print(json.dumps(result, indent=2))
    if args.verify:
        assert json.loads(args.verify.read_text()) == result
        print("PASS scope controls; infinite trace separation remains open")
    else:
        args.output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
