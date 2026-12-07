"""M1: span rank, affine rank and distinct counts of level-L channel vectors.

Run from 13-rule30: uv run python experiments/rule30/p3-newton-summary/m1_channel_span.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fields import (blocks, rows_newton2, rows_random, rows_rule30,  # noqa: E402
                    rows_rule90, rows_rule150)

T = 4096
LEVELS = range(1, 9)


def rank(vectors) -> int:
    basis: dict[int, int] = {}
    for v in vectors:
        while v:
            p = v.bit_length() - 1
            if p in basis:
                v ^= basis[p]
            else:
                basis[p] = v
                break
    return len(basis)


def measure(rows: list[int]) -> list[dict]:
    out = []
    for L in LEVELS:
        m = 1 << L
        vals: set[int] = set()
        ctx: set[tuple[int, int, int]] = set()
        nblocks = 0
        by_n: dict[int, dict[int, int]] = {}
        for n, J, v in blocks(rows, L):
            vals.add(v)
            nblocks += 1
            by_n.setdefault(n, {})[J] = v
        for n, row in by_n.items():
            for J in range(max(row) + 3):
                ctx.add((row.get(J - 2, 0), row.get(J - 1, 0), row.get(J, 0)))
        first = next(iter(vals))
        out.append({
            "L": L, "width": m, "blocks": nblocks, "distinct": len(vals),
            "rank": rank(vals),
            "affine_rank": rank(v ^ first for v in vals),
            "distinct_contexts": len(ctx),
        })
    return out


def main() -> None:
    fields = {
        "rule30": rows_rule30(T),
        "newton2": rows_newton2(T),
        "rule150": rows_rule150(T),
        "rule90": rows_rule90(T),
        "random_null": rows_random(T),
    }
    res = {"schema": "p3-newton-summary.m1.v1", "horizon_T": T,
           "fields": {k: measure(r) for k, r in fields.items()}}
    # Frobenius identity behind the positive control, checked on the data.
    a = fields["rule150"]
    for L in range(1, 9):
        m = 1 << L
        for n in range(1, T // m + 1):
            spread = sum(((a[n] >> j) & 1) << (m * j) for j in range(2 * n + 1))
            assert a[m * n] == spread
    out = Path(__file__).resolve().parent / "m1_channel_span.json"
    out.write_text(json.dumps(res, indent=1) + "\n")
    for k, v in res["fields"].items():
        print(k)
        for r in v:
            print("  ", r)


if __name__ == "__main__":
    main()
