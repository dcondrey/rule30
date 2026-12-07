"""Independent checker of the all-input kernel-closure certificates.

Each line "K k x:d ... dim D" lists witnesses for the nonzero kernel vector k: x is a
3m-bit context (blocks J-2, J-1, J in bits [0,m), [m,2m), [2m,3m)), d a 3m-bit
difference. F is recomputed here by a list-based numbered-gate simulation over the
3m cells (moving inputs u_j, u_(j-1), u_(j-2), zeros below 0), m = 2^L steps, output
cells 2m..3m-1. Replaying in order, every block of d must lie in the current span K;
F(x) + F(x + d) is then added to K. The check passes if K = F2^m for every k.
With --corrupt one witness per file is altered, and the check must then fail.

Run from 13-rule30: uv run python experiments/rule30/p3-newton-summary-rule210/check_allinput.py [--corrupt]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def F(rule: int, m: int, x: int) -> int:
    u = [(x >> j) & 1 for j in range(3 * m)]
    for _ in range(m):
        u = [(rule >> (4 * u[j] + 2 * (u[j - 1] if j >= 1 else 0) + (u[j - 2] if j >= 2 else 0))) & 1
             for j in range(3 * m)]
    return sum(u[2 * m + b] << b for b in range(m))


def reduce(v: int, basis: dict[int, int]) -> int:
    for p in sorted(basis, reverse=True):
        if (v >> p) & 1:
            v ^= basis[p]
    return v


def check(rule: int, L: int, corrupt: bool) -> int:
    m = 1 << L
    mask = (1 << m) - 1
    lines = (HERE / "certificates" / f"allinput_rule{rule}_L{L}.txt").read_text().splitlines()
    assert len(lines) == (1 << m) - 1
    done = 0
    for li, line in enumerate(lines):
        p = line.split()
        basis: dict[int, int] = {}
        k = int(p[1], 16)
        basis[k.bit_length() - 1] = k
        for wi, w in enumerate(p[2:-2]):
            x, d = (int(s, 16) for s in w.split(":"))
            if corrupt and li == len(lines) // 2 and wi == 0:
                x ^= 1 << (3 * m - 1)  # move the witness context
                d ^= 1  # and its difference
            for q in range(3):
                assert reduce((d >> (q * m)) & mask, basis) == 0, (rule, L, k, w, "d not in K^3")
            v = reduce(F(rule, m, x) ^ F(rule, m, x ^ d), basis)
            if v:
                basis[v.bit_length() - 1] = v
        if len(basis) != m:
            raise AssertionError((rule, L, k, "span", len(basis)))
        done += 1
    return done


def main() -> None:
    corrupt = "--corrupt" in sys.argv
    res = {}
    for rule in (30, 210):
        for L in (1, 2, 3):
            try:
                res[f"rule{rule}_L{L}"] = check(rule, L, corrupt)
            except AssertionError as e:
                res[f"rule{rule}_L{L}"] = f"FAIL {e.args[0]}"
            print(rule, L, res[f"rule{rule}_L{L}"])
    if not corrupt:
        (HERE / "certificates" / "check_allinput.json").write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
