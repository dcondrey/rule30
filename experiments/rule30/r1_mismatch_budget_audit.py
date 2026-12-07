"""Exact finite controls for the mismatch/glue-error budget, with zero origin."""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path


def driven_neighbours(c):
    left = right = 0
    ls, rs = [], []
    for bit in c:
        ls.append(left & 1)
        rs.append(right & 1)
        left = (left >> 1) ^ (left | ((left << 1) | bit))
        right = ((right << 1) | bit) ^ (right | (right >> 1))
    return ls, rs


def scalar_neighbours(c):
    lrow, rrow = {}, {}
    ls, rs = [], []
    for t, bit in enumerate(c):
        ls.append(lrow.get(-1, 0))
        rs.append(rrow.get(1, 0))
        lrow[0] = rrow[0] = bit
        def cell(row, x):
            index = 4 * row.get(x - 1, 0) + 2 * row.get(x, 0) + row.get(x + 1, 0)
            return (30 >> index) & 1
        lrow = {x: cell(lrow, x) for x in range(-t - 1, 0)}
        rrow = {x: cell(rrow, x) for x in range(1, t + 2)}
    return ls, rs


def main():
    cases = eligible = identities = budgets = 0
    for suffix in itertools.product((0, 1), repeat=11):
        c = (1,) + suffix
        ls, rs = driven_neighbours(c)
        assert (ls, rs) == scalar_neighbours(c)
        errors = [c[t + 1] ^ ls[t] ^ (c[t] | rs[t]) for t in range(11)]
        for start in range(5):
            for period in range(1, 6 - start):
                cases += 1
                end = 2 * start + period
                # Inclusive final centre equality supplies c_(t+1)'s shift too.
                if not all(c[t + period] == c[t] for t in range(start, end + 1)):
                    continue
                eligible += 1
                right_count = error_count = left_count = 0
                for t in range(start, end):
                    dl = ls[t + period] ^ ls[t]
                    dr = (1 - c[t]) * (rs[t + period] ^ rs[t])
                    de = errors[t + period] ^ errors[t]
                    assert dl == (dr ^ de)
                    identities += 1
                    left_count += dl
                    right_count += dr
                    error_count += errors[t] + errors[t + period]
                assert left_count >= 1
                assert right_count + error_count >= 1
                budgets += 1
    # True singleton trace: the two driven halves glue without any correction.
    row = 1 << 32
    c = []
    for _ in range(25):
        c.append((row >> 32) & 1)
        row = (row << 1) ^ (row | (row >> 1))
    ls, rs = driven_neighbours(c)
    assert all(c[t + 1] == (ls[t] ^ (c[t] | rs[t])) for t in range(24))
    report = {
        "status": "PASS", "length_12_drives_c0_one": 2048,
        "drive_interval_cases": cases, "eligible_period_windows": eligible,
        "pointwise_budget_identities": identities, "interval_budgets": budgets,
        "actual_seed_glue_updates": 24,
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "scope": "Exact universal identity and finite-origin lower budget; no right-side upper bound.",
    }
    Path(__file__).with_name("r1-mismatch-budget-audit.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
