#!/usr/bin/env python3
"""Pin cascade: which (rule, periodic centre word) pairs force the left half-line.

Cells are (column j >= 0, phase t mod p).  The wall is column -1 with value
c_t.  The trace pins are the latch consequences c_t = 1 => x_t(0) = pin value.
Left permutivity x_(t+1)(j) = x_t(j+1) XOR g(x_t(j), x_t(j-1)) determines
x_t(j+1) whenever x_(t+1)(j) is known and g(x_t(j), x_t(j-1)) is determined by
the known cells.  The closure is computed column by column; the pair of
consecutive column patterns is eventually periodic in j.  If every column from
the periodic cycle carries a forced one at some phase, infinitely many columns
do, and a forced one in a column j >= n+p at a time below p contradicts
x_t(j) = 0 for j >= n+t: no finite start survives beyond bit length plus a
constant.

Writes ``pin-cascade.json``.
"""

from __future__ import annotations

import hashlib
import json
import sys
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def g(rule: int, q: int | None, r: int | None) -> int | None:
    """Rule 30: q OR r.  Rule 210: NOT q AND r.  None means unknown."""
    if rule == 30:
        if q == 1 or r == 1:
            return 1
        if q == 0 and r == 0:
            return 0
        return None
    if q == 1 or r == 0:
        return 0
    if q == 0 and r == 1:
        return 1
    return None


def pin_value(rule: int, c_next: int) -> int:
    return 1 - c_next if rule == 30 else c_next


def cascade(rule: int, word: tuple[int, ...], max_columns: int = 400) -> dict:
    p = len(word)
    wall = tuple(word)
    col0 = tuple(pin_value(rule, word[(t + 1) % p]) if word[t] == 1 else None for t in range(p))
    columns = [wall, col0]
    seen = {}
    period_start = period_len = None
    for j in range(1, max_columns):
        prev2, prev1 = columns[-2], columns[-1]
        new = []
        for t in range(p):
            known_next = prev1[(t + 1) % p]
            mask = g(rule, prev1[t], prev2[t])
            new.append(None if known_next is None or mask is None else known_next ^ mask)
        new = tuple(new)
        key = (prev1, new)
        if key in seen:
            period_start, period_len = seen[key], j - seen[key]
            columns.append(new)
            break
        seen[key] = j
        columns.append(new)
    forced_cols = columns[1:]  # column j is forced_cols[j]
    has_one = [any(v == 1 for v in col) for col in forced_cols]
    # One forced one inside the periodic cycle recurs in infinitely many columns j at a
    # phase t < p, and x_t(j) = 0 for j >= n + t: no finite start survives.
    closes = period_start is not None and any(has_one[period_start:period_start + period_len])
    return {
        "rule": rule, "word": "".join(map(str, word)), "period": p,
        "columns_shown": ["".join("." if v is None else str(v) for v in col) for col in forced_cols[:12]],
        "pattern_period_start": period_start, "pattern_period": period_len,
        "cycle_has_forced_one": closes,
        "first_column_with_forced_one": next((j for j, h in enumerate(has_one) if h), None),
        "forced_cells_per_column_in_cycle": (
            [sum(v is not None for v in col) for col in forced_cols[period_start:period_start + period_len]]
            if period_start is not None else None),
    }


def primitive_words(max_period: int):
    for p in range(1, max_period + 1):
        for w in product((0, 1), repeat=p):
            if any(w == w[k:] + w[:k] for k in range(1, p)):
                continue  # not primitive
            if any(w > w[k:] + w[:k] for k in range(1, p)):
                continue  # not the lexicographically least rotation
            yield w


def main() -> None:
    max_period = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    rows = []
    for rule in (30, 210):
        for w in primitive_words(max_period):
            rows.append(cascade(rule, w))
    closing = [(r["rule"], r["word"]) for r in rows if r["cycle_has_forced_one"]]
    # Cyclic factors: a word closes for Rule 210 exactly when it contains 11 and avoids 00.
    crit = {(r["rule"], r["word"]): ("11" in r["word"] + r["word"] and "00" not in r["word"] + r["word"])
            for r in rows}
    rule210_iff_11 = all(r["cycle_has_forced_one"] == crit[(r["rule"], r["word"])]
                         for r in rows if r["rule"] == 210)
    rule30_only_constant = [r["word"] for r in rows if r["rule"] == 30 and r["cycle_has_forced_one"]] == ["1"]
    out = {"rule210_closes_iff_word_has_11_and_no_00": rule210_iff_11,
           "rule30_closes_only_for_constant_one": rule30_only_constant,"date": "2026-09-29", "max_period": max_period, "rows": rows, "closing": closing,
           "sha256_self": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (HERE / "pin-cascade.json").write_text(json.dumps(out, indent=1) + "\n")
    for r in rows:
        if r["period"] <= 3:
            print(r["rule"], r["word"], "closes" if r["cycle_has_forced_one"] else "open ",
                  r["columns_shown"][:6], "cycle", r["pattern_period_start"], r["pattern_period"])
    print("closing pairs:", closing)
    print("rule210 closes iff 11 and no 00:", out["rule210_closes_iff_word_has_11_and_no_00"],
          "rule30 only constant:", out["rule30_closes_only_for_constant_one"])


if __name__ == "__main__":
    main()
