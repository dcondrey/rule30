#!/usr/bin/env python3
"""Exact two-step Rule 30 factor audit; no asymptotic density claim.

Classify every partition of the four spatial pair states.  A nontrivial
coarse projection would need its next projected central pair to be a
function of three projected input pairs.  Each proper nonconstant
partition has an explicit collision.  The same witnesses occur in the
central cone of the actual lone seed at even times.
"""

from __future__ import annotations

import argparse
from itertools import product
import json
from pathlib import Path


def rule30(a: int, b: int, c: int) -> int:
    return a ^ (b | c)


def two_steps(word: tuple[int, ...], rule: int = 30) -> tuple[int, int]:
    def update(a: int, b: int, c: int) -> int:
        return (rule >> (4 * a + 2 * b + c)) & 1
    middle = tuple(update(*word[i:i + 3]) for i in range(4))
    return tuple(update(*middle[i:i + 3]) for i in range(2))


def compact_two_step(a: int, b: int, c: int, d: int, e: int) -> int:
    return a ^ ((1 ^ b ^ c) & (d | e))


def partitions():
    """Restricted-growth labels enumerate set partitions without relabelings."""
    for labels in product(range(4), repeat=4):
        if labels[0] != 0:
            continue
        if all(labels[i] <= 1 + max(labels[:i]) for i in range(1, 4)):
            yield labels


def project(labels: tuple[int, ...], pair: tuple[int, int]) -> int:
    return labels[2 * pair[0] + pair[1]]


def bits_word(word: tuple[int, ...]) -> str:
    return "".join(map(str, word))


def seed_rows(horizon: int):
    """Packed rows, checked independently against scalar set evolution."""
    row = 1
    scalar = {0}
    result = []
    for t in range(horizon + 1):
        scalar_encoding = sum(1 << (i + t) for i in scalar)
        assert row == scalar_encoding
        result.append(row)
        row = (row << 2) ^ ((row << 1) | row)
        scalar = {
            i for i in range(-t - 1, t + 2)
            if rule30(int(i - 1 in scalar), int(i in scalar), int(i + 1 in scalar))
        }
    return result


def row_bit(rows: list[int], t: int, i: int) -> int:
    offset = t + i
    return (rows[t] >> offset) & 1 if 0 <= offset <= 2 * t else 0


def audit(horizon: int = 568) -> dict:
    for word in product(range(2), repeat=5):
        middle = tuple(rule30(*word[i:i + 3]) for i in range(3))
        assert rule30(*middle) == compact_two_step(*word)

    rows = seed_rows(horizon)
    first_seen = {}
    covered_at = None
    for t in range(0, horizon - 1, 2):
        word = tuple(row_bit(rows, t, i) for i in range(-2, 4))
        first_seen.setdefault(word, t)
        actual_output = tuple(row_bit(rows, t + 2, i) for i in (0, 1))
        assert actual_output == two_steps(word)
        if len(first_seen) == 64 and covered_at is None:
            covered_at = t

    records = []
    for labels in partitions():
        table = {}
        collision = None
        for word in product(range(2), repeat=6):
            coarse_input = tuple(project(labels, word[i:i + 2]) for i in (0, 2, 4))
            coarse_output = project(labels, two_steps(word))
            if coarse_input in table and table[coarse_input][0] != coarse_output:
                previous_output, previous_word = table[coarse_input]
                collision = {
                    "projected_input": coarse_input,
                    "input_words": [bits_word(previous_word), bits_word(word)],
                    "projected_outputs": [previous_output, coarse_output],
                    "seed_even_times": [first_seen.get(previous_word), first_seen.get(word)],
                }
                break
            table[coarse_input] = (coarse_output, word)
        classes = len(set(labels))
        assert (collision is None) == (classes in (1, 4))
        if collision:
            assert all(t is not None for t in collision["seed_even_times"])
        seed_table = {}
        earliest_seed_collision = None
        for t in range(0, horizon - 1, 2):
            word = tuple(row_bit(rows, t, i) for i in range(-2, 4))
            coarse_input = tuple(project(labels, word[i:i + 2]) for i in (0, 2, 4))
            coarse_output = project(labels, tuple(row_bit(rows, t + 2, i) for i in (0, 1)))
            if coarse_input in seed_table and seed_table[coarse_input][0] != coarse_output:
                previous_output, previous_word, previous_time = seed_table[coarse_input]
                earliest_seed_collision = {
                    "projected_input": coarse_input,
                    "input_words": [bits_word(previous_word), bits_word(word)],
                    "projected_outputs": [previous_output, coarse_output],
                    "seed_even_times": [previous_time, t],
                }
                break
            seed_table.setdefault(coarse_input, (coarse_output, word, t))
        assert (earliest_seed_collision is None) == (collision is None)
        records.append({"labels_00_01_10_11": labels, "class_count": classes,
                        "collision": collision,
                        "earliest_seed_collision": earliest_seed_collision})

    witnesses = [r["collision"] for r in records if r["collision"]]
    controls = {}
    expected_closures = [(0, 0, 0, 0), (0, 0, 1, 1), (0, 1, 0, 1),
                         (0, 1, 1, 0), (0, 1, 2, 3)]
    for rule in (90, 150):
        closed = []
        for labels in partitions():
            table = {}
            failed = False
            for word in product(range(2), repeat=6):
                coarse_input = tuple(project(labels, word[i:i + 2]) for i in (0, 2, 4))
                coarse_output = project(labels, two_steps(word, rule))
                if coarse_input in table and table[coarse_input] != coarse_output:
                    failed = True
                    break
                table[coarse_input] = coarse_output
            if not failed:
                closed.append(labels)
                if len(set(labels)) == 2:
                    for inputs, output in table.items():
                        a, b, c = inputs
                        assert output == ((rule >> (4 * a + 2 * b + c)) & 1)
        assert closed == expected_closures
        controls[str(rule)] = {
            "closing_partitions": closed,
            "nonconstant_binary_factors": ["first bit", "second bit", "pair XOR"],
            "induced_binary_rule": rule,
        }
    return {
        "status": "EXACT FINITE CLASSIFICATION; NO P1/P2/P3 SOLUTION",
        "two_step_identity": "F^2(x)_i = x_(i-2) XOR ((1 XOR x_(i-1) XOR x_i) AND (x_(i+1) OR x_(i+2)))",
        "truth_assignments_checked": 32,
        "seed_rows_checked_independently": len(rows),
        "central_even_time_words_seen": len(first_seen),
        "all_64_words_first_covered_at": covered_at,
        "nontrivial_partitions_refuted": len(witnesses),
        "latest_first_occurrence_used_in_partition_witnesses": max(
            t for w in witnesses for t in w["seed_even_times"]),
        "all_seed_partitions_refuted_by_even_input_time": max(
            r["earliest_seed_collision"]["seed_even_times"][1]
            for r in records if r["earliest_seed_collision"]),
        "partition_certificates": records,
        "linear_rule_controls": controls,
        "word_first_occurrences": {bits_word(w): t for w, t in sorted(first_seen.items())},
        "scope": {
            "universal": "No proper nonconstant projection of spatial pairs determines its own next projected field under two Rule30 steps, even by a nonlocal deterministic map: zero-extend each collision pair.",
            "seed": "No time-homogeneous radius-one evolution for any such projected pair field is valid from the start on the lone-seed orbit: both central collision words occur at even seed times.",
            "not_proved": "This does not exclude eventual closure after an unknown cutoff, larger blocks, larger neighborhoods restricted to the seed, scale-dependent states, inequalities without exact closure, or sublinear center discrepancy."
        }
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = audit()
    encoded = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.write_text(encoded)
    print(json.dumps({k: v for k, v in report.items()
                      if k not in ("partition_certificates", "word_first_occurrences")}, indent=2))
