"""Certified min-of-bags upper messages for fixed-origin guarded Z counts.

This is a bounded test of a precise certificate class, not a proof of the
unrestricted repeat inequality. No original-frontier census is performed.
Integer tables are proposed by max projection and independently checked by
pointwise local inequalities. Only original input symbols carry counting
weight; every chronological guard is retained in the terminal signature.
"""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from cumulative_history_transfer import graph, origin, signature, load_oracle
from constant_high_history_certificate import column_step


def repeats(tape):
    return sum(a == b for a, b in zip(tape, tape[1:]))


def windows(n, width):
    return [tuple(range(j + 1, j + width + 1))
            for j in range(n - width + 1)]


def projections(n, bags):
    assert set().union(*map(set, bags)) == set(range(1, n + 1))
    states = np.arange(2 * 4**n, dtype=np.int64)
    result = []
    for bag in bags:
        assert tuple(sorted(set(bag))) == tuple(bag)
        p = states & 1
        for j, layer in enumerate(bag):
            p |= ((states >> (2 * layer - 1)) & 3) << (2 * j + 1)
        result.append(p)
    return result


def envelope(tables, indices):
    """Lift all bags to the shared separator and take their pointwise min."""
    result = tables[0][indices[0]].copy()
    for table, index in zip(tables[1:], indices[1:]):
        np.minimum(result, table[index], out=result)
    return result


def propose(values, indices, bags):
    """Least representable majorant of values; no averaging hidden states."""
    result = []
    for index, bag in zip(indices, bags):
        table = np.zeros(2 * 4**len(bag), dtype=np.int64)
        np.maximum.at(table, index, values)
        result.append(table)
    return result


def check_tables(tables, indices, required, step):
    """Reject any proposed message violating the local upper inequality.

    Checking the lifted minimum >= required is equivalent to checking each
    lifted bag separately. The cap also proves all later four-term sums fit
    signed int64 in the bounded runs below. This checks arbitrary tables,
    not only those returned by propose().
    """
    if not tables or len(tables) != len(indices):
        raise ValueError("Wrong number of message tables")
    if required.shape != indices[0].shape:
        raise ValueError("Wrong full-separator shape")
    for table, index in zip(tables, indices):
        if (table.ndim != 1 or table.dtype != np.int64
                or len(table) != int(index.max()) + 1):
            raise ValueError("Malformed integer message table")
        if int(table.min()) < 0 or int(table.max()) > 4**step:
            raise ValueError("Message outside the declared integer range")
    lifted = envelope(tables, indices)
    bad = np.flatnonzero(lifted < required)
    if len(bad):
        q = int(bad[0])
        raise ValueError(f"Invalid upper message at state {q}: "
                         f"{int(lifted[q])} < {int(required[q])}")
    return lifted


def digest(tables):
    h = hashlib.sha256()
    for table in tables:
        h.update(len(table).to_bytes(8, "little"))
        h.update(table.astype("<i8", copy=False).tobytes())
    return h.hexdigest()


def certify(delta, tape, r, bags, deadline):
    """Count-majorant certificate with r fixed at the original boundary."""
    n = len(tape)
    assert 1 <= n <= 9 and 1 <= r <= 25
    assert 4**(r - 1) < 2**63
    indices = projections(n, bags)
    target = signature(tuple(map(int, tape)))
    accept = np.zeros(len(delta), dtype=np.int64)
    accept[target:target + 2] = 1
    tables = propose(accept, indices, bags)
    lifted = check_tables(tables, indices, accept, 0)
    # Covering all pairs preserves the complete guarded signature at the leaf.
    assert np.array_equal(lifted, accept)
    rows = []
    positive = None
    # Contract up to three original symbols at the fixed origin exactly.
    # These are weighted separator states, not newly sampled current fronts.
    boundary_weights = [Counter({origin(n, 0): 1, origin(n, 1): 1})]
    for _ in range(min(3, r - 1)):
        following = Counter()
        for q, weight in boundary_weights[-1].items():
            for x in range(4):
                following[int(delta[q, x])] += weight
        boundary_weights.append(following)
    assert all(sum(weights.values()) == 2 * 4**b
               for b, weights in enumerate(boundary_weights))
    boundary_bounds = {}
    for step in range(r):
        if time.monotonic() > deadline:
            raise RuntimeError("Time cap reached; no completed certificate")
        if step:
            # One common full state q supplies all four original-input edges.
            required = lifted[delta].sum(axis=1)
            tables = propose(required, indices, bags)
            lifted = check_tables(tables, indices, required, step)
        minimum, maximum = int(lifted.min()), int(lifted.max())
        root = sum(int(lifted[origin(n, beta)]) for beta in (0, 1))
        row = {"spatial_transfers": step, "root_upper_count": root,
               "minimum": minimum, "maximum": maximum,
               "tables_sha256": digest(tables)}
        rows.append(row)
        boundary_steps = r - 1 - step
        if boundary_steps < len(boundary_weights):
            boundary_bounds[boundary_steps] = sum(
                weight * int(lifted[q])
                for q, weight in boundary_weights[boundary_steps].items())
        if positive is None and minimum:
            positive = {"spatial_transfers": step,
                        "normalized_floor": str(Fraction(minimum, 4**step))}
    assert all(boundary_bounds[b + 1] <= boundary_bounds[b]
               for b in range(len(boundary_bounds) - 1))
    return {
        "guarded_prefix": tape, "original_length": r,
        "bags": [list(bag) for bag in bags],
        "full_separator_states": len(delta),
        "stored_message_entries_per_level": sum(len(t) for t in tables),
        "root_upper_count": rows[-1]["root_upper_count"],
        "exact_origin_block_upper_counts": dict(sorted(boundary_bounds.items())),
        "normalized_global_upper": str(Fraction(rows[-1]["maximum"], 4**(r-1))),
        "first_positive_floor": positive,
        "pointwise_inequalities_checked": r * len(delta),
        "levels": rows,
    }


def local_controls():
    """Separate scalar-loop recurrence and a deliberately bad certificate."""
    n, tape = 3, "000"
    delta, _ = graph(n)
    assert all(int(delta[q, x]) == column_step(q, n, x)
               for q in range(len(delta)) for x in range(4))
    bags = windows(n, 1)
    indices = projections(n, bags)
    target = signature(tuple(map(int, tape)))
    exact = np.zeros(len(delta), dtype=np.int64)
    exact[target:target + 2] = 1
    greedy = exact.copy()
    for step in range(1, 4):
        exact = np.array([sum(int(exact[column_step(q, n, x)])
                              for x in range(4)) for q in range(len(delta))],
                         dtype=np.int64)
        needed = greedy[delta].sum(axis=1)
        tables = propose(needed, indices, bags)
        greedy = check_tables(tables, indices, needed, step)
    grouped = envelope(propose(exact, indices, bags), indices)
    root = lambda h: sum(int(h[origin(n, beta)]) for beta in (0, 1))
    assert (root(greedy), root(grouped), root(exact)) == (30, 0, 0)
    rejected = False
    bad = [np.zeros_like(table) for table in tables]
    try:
        check_tables(bad, indices, needed, 3)
    except ValueError:
        rejected = True
    assert rejected
    return {"independent_column_edges": 4 * len(delta),
            "invalid_message_rejected": rejected,
            "grouping_control": {"tape": tape, "original_length": 4,
                "singleton_bag_stepwise_upper": root(greedy),
                "same_bags_after_three_exact_steps_upper": root(grouped),
                "exact_count": root(exact)}}


def oracle_controls():
    """Targeted membership controls, not a rerun of a frontier census."""
    oracle = load_oracle()
    attempts = memberships = 0
    controls = [
        ("3", 7), ("32", 7), ("202", 7), ("222", 7),
        ("20100011110201", 8), ("20100011110203", 8),
        ("310333131311233123331121", 9),
        ("310333131311233123331123", 9),
        ("303" + "0" * 84, 9), ("303" + "0" * 83 + "2", 9),
    ]
    tapes = ["1011100", "00001111", "000111000", "001001111"]
    for word, n in controls:
        symbols = tuple(map(int, word))
        a, b = [x >> 1 for x in symbols], [x & 1 for x in symbols]
        actual = ""
        for _ in range(n):
            a, b, alive, scalar = oracle(a, b, 1)
            attempts += 1
            if not alive:
                break
            actual += str(scalar)
        q = origin(n, symbols[0] & 1)
        for x in symbols[1:]:
            q = column_step(q, n, x)
        for tape in tapes:
            if len(tape) == n:
                target = signature(tuple(map(int, tape)))
                assert (q in (target, target + 1)) == (actual == tape)
                memberships += 1
    return {"originals": len(controls), "frozen_oracle_attempts": attempts,
            "signature_membership_comparisons": memberships}


def run(seconds):
    started = time.monotonic()
    deadline = started + seconds
    controls = local_controls()
    controls["oracle"] = oracle_controls()
    cases = []
    for n, r, tape, widths in [
        (7, 6, "1011100", (1, 2, 3)),
        (8, 14, "00001111", (1, 2, 3, 4, 5)),
        (9, 24, "000111000", (7, 8)),
        (9, 18, "001001111", (3,)),
    ]:
        delta, _ = graph(n)
        for width in widths:
            row = certify(delta, tape, r, windows(n, width), deadline)
            row["label"] = f"n{n}-r{r}-window{width}-{tape}"
            cases.append(row)
        if tape == "000111000":
            bags = windows(n, 7) + [(1, 2, 3, 4, 7, 8, 9)]
            row = certify(delta, tape, r, bags, deadline)
            row["label"] = "n9-r24-window7-plus-separated-bag"
            cases.append(row)
    roots = {c["label"]: c["root_upper_count"] for c in cases}
    for width, expected in enumerate((32839186, 6219076, 1249176, 216684, 196488), 1):
        assert roots[f"n8-r14-window{width}-00001111"] == expected
    assert roots["n9-r24-window7-000111000"] == 5094846684
    assert roots["n9-r24-window8-000111000"] == 951964326
    bridge = roots["n9-r24-window7-plus-separated-bag"]
    assert bridge == 4051343556
    full_tape = "00011100001111111100"
    assert repeats(full_tape) == 15
    assert bridge * 2**15 <= 2**47
    assert roots["n9-r24-window7-000111000"] * 2**15 > 2**47
    bridge_row = next(c for c in cases if c["label"] ==
                      "n9-r24-window7-plus-separated-bag")
    origin_bridge = bridge_row["exact_origin_block_upper_counts"][1]
    assert origin_bridge == 3952981782
    block_bridge = bridge_row["exact_origin_block_upper_counts"][3]
    assert block_bridge == 2705778216
    tail = cases[-1]
    assert tail["label"] == "n9-r18-window3-001001111"
    maximum = tail["levels"][-1]["maximum"]
    assert maximum * 2**5 <= 4**17
    return {
        "complete": True,
        "scope": "Exact upper-message certificates for the listed instances only",
        "unrestricted_repeat_bound_proved": False,
        "mortality_proved": False, "seed_reachability_claimed": False,
        "controls": controls, "cases": cases,
        "plateau_certificate": {"original_length": 24, "full_tape": full_tape,
            "repeats": 15, "upper_count_from_guarded_nine_prefix": block_bridge,
            "exact_origin_block_length": 3,
            "upper_count_with_one_exact_origin_step": origin_bridge,
            "upper_count_before_exact_origin_contraction": bridge,
            "required_upper_threshold": 2**32,
            "previously_verified_full_count": 55885140,
            "previously_verified_nine_prefix_count": 380628720,
            "source_report": "docs/rule30/RESULTS-weighted-history-endpoints.md"},
        "r87_certificate": {"guarded_prefix": "001001111", "repeats": 5,
            "original_length_tail_cutoff": 18,
            "normalized_upper_for_every_r_at_least_cutoff": str(Fraction(maximum, 4**17)),
            "r87_upper_count": 2 * maximum * 4**(86 - 17),
            "one_bit_bound_certified": True},
        "wall_seconds": time.monotonic() - started,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=30)
    parser.add_argument("--output", type=Path,
                        default=HERE / "guarded-message-certificate.json")
    args = parser.parse_args()
    oracle_path = HERE / "panel/cert33.py"
    before = hashlib.sha256(oracle_path.read_bytes()).hexdigest()
    result = run(args.seconds)
    result["source_sha256"] = {
        path.name: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in (Path(__file__), HERE / "cumulative_history_transfer.py",
                     HERE / "constant_high_history_certificate.py", oracle_path)}
    assert result["source_sha256"][oracle_path.name] == before
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"complete": True, "cases": len(result["cases"]),
                      "controls": result["controls"],
                      "plateau_certificate": result["plateau_certificate"],
                      "r87_certificate": result["r87_certificate"],
                      "wall_seconds": result["wall_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
