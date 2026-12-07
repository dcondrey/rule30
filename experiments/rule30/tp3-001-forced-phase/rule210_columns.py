"""Column recursion under a fully pinned column 0 (Rule 210 control, period three).

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project python -B rule210_columns.py

Left coordinates as in cascade.py: column -1 is the centre word, column 0 is x_(-1).
Left permutivity for Rule 210, x_t(j+1) = x_(t+1)(j) XOR (NOT x_t(j) AND x_t(j-1)), determines
column j+1 at times 0..L-2-j from columns j-1 and j at times 0..L-1-j.  When both columns
are 3-periodic words (the centre and a fully pinned column 0), every column is a 3-periodic
word, and the pair (column j-1, column j) ranges over 64 values, so the sequence of columns
is eventually periodic and is computed exactly here.  If every column contains a one, a
finite row x < 2^n (zero in column j at time t whenever j >= n + t) dies by time n + 5.
The same recursion is reported for Rule 30 with the phase-1 entry of column 0 unknown,
to show where it stops.  Writes rule210-columns.json.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def columns(rule, centre, col0, count=40):
    cols = [tuple(centre), tuple(col0)]
    while len(cols) < count:
        a, b = cols[-2], cols[-1]
        nxt = []
        for t in range(3):
            if None in (b[(t + 1) % 3], b[t], a[t]):
                nxt.append(None)
                continue
            m = (b[t] | a[t]) if rule == 30 else ((1 - b[t]) & a[t])
            nxt.append(b[(t + 1) % 3] ^ m)
        cols.append(tuple(nxt))
    return cols


def analyse(rule, centre, col0):
    cols = columns(rule, centre, col0, 80)
    seen = {}
    pre = per = None
    for j in range(1, len(cols)):
        key = (cols[j - 1], cols[j])
        if key in seen:
            pre, per = seen[key], j - seen[key]
            break
        seen[key] = j
    has_one = [1 in c for c in cols[1:]]
    first_one = [min((t for t in range(3) if c[t] == 1), default=None) for c in cols[1:]]
    return {"rule": rule, "centre": list(centre), "column0": list(col0),
            "columns_0_to_11": ["".join("?" if v is None else str(v) for v in c) for c in cols[1:13]],
            "pair_cycle_start_column": None if pre is None else pre - 1, "pair_cycle_period": per,
            "every_column_has_a_one": all(has_one),
            "max_first_one_time": max((x for x in first_one if x is not None), default=None),
            "columns_without_one": [j for j, h in enumerate(has_one) if not h][:10]}


def main():
    runs = [
        analyse(210, (0, 0, 1), (1, 1, 0)),
        analyse(210, (0, 1, 1), (0, 1, 0)),
        analyse(30, (0, 0, 1), (0, None, 1)),
    ]
    for r in runs:
        print(json.dumps(r))
    (HERE / "rule210-columns.json").write_text(json.dumps({"date": "2026-10-07", "runs": runs}, indent=1) + "\n")


if __name__ == "__main__":
    main()
