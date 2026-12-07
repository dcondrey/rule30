"""Export distinct level-L transitions for the exhaustive projection search (m2_closure.c).

File format (little-endian uint32): L, has_driver, n_trans, n_diag, then n_trans
records (a, b, c, d, drv) and n_diag records (v). a,b,c = V_L(n,J-2..J), d = V_L(n+1,J),
drv = 3 driver bits A_(n,J-2..J) (0 when no driver). Diagonal records are V_L(n,n).

Run from 13-rule30: uv run python experiments/rule30/p3-newton-summary/m2_export.py T L...
"""

from __future__ import annotations

import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fields import (rows_newton2, rows_random, rows_rule30, rows_rule90,  # noqa: E402
                    rows_rule150)


def transitions(rows, L, driver=None):
    m = 1 << L
    mask = (1 << m) - 1
    nmax = (len(rows) - 1) // m
    blk = lambda x, J: (x >> (m * J)) & mask if J >= 0 else 0  # noqa: E731
    trans, diag = {}, set()
    for n in range(nmax):
        x, y = rows[m * n], rows[m * (n + 1)]
        dr = driver[n] if driver is not None else 0
        for J in range(2 * (n + 1) + 1):
            d3 = 0
            if driver is not None:
                d3 = sum(((dr >> (J - k)) & 1 if J - k >= 0 else 0) << k for k in range(3))
            trans.setdefault((blk(x, J - 2), blk(x, J - 1), blk(x, J), blk(y, J), d3), (n, J))
    for n in range(nmax + 1):
        diag.add(blk(rows[m * n], n))
    keys = sorted(trans)
    return keys, sorted(diag), [trans[k] for k in keys]


def main() -> None:
    T = int(sys.argv[1])
    levels = [int(a) for a in sys.argv[2:]]
    a150 = rows_rule150(T)
    fields = {
        "rule30": (rows_rule30(T), None),
        "newton2": (rows_newton2(T), a150),
        "rule150": (a150, None),
        "rule90": (rows_rule90(T), None),
        "random_null": (rows_random(T), None),
        # deterministic generic-orbit control: Rule 30 from a fixed random 64-bit seed
        "rule30_randseed": (rows_rule30(T, seed=0x9F3A5C71D2E4B86B), None),
    }
    import os
    only = os.environ.get("FIELDS")
    if only:
        fields = {k: v for k, v in fields.items() if k in only.split(",")}
    outdir = HERE / "m2_data"
    outdir.mkdir(exist_ok=True)
    for name, (rows, drv) in fields.items():
        for L in levels:
            tr, dg, loc = transitions(rows, L, drv)
            p = outdir / f"{name}_L{L}_T{T}.bin"
            with p.open("wb") as f:
                f.write(struct.pack("<4I", L, int(drv is not None), len(tr), len(dg)))
                for rec in tr:
                    f.write(struct.pack("<5I", *rec))
                for v in dg:
                    f.write(struct.pack("<I", v))
            # first-occurrence coordinates (n, J) of each transition, same order
            with p.with_suffix(".loc").open("wb") as f:
                for n, J in loc:
                    f.write(struct.pack("<2I", n, J))
            print(name, L, len(tr), len(dg), p.name)


if __name__ == "__main__":
    main()
