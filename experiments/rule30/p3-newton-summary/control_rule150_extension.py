"""Positive control: an exact binary-index extension with a constant-size state
for Rule 150 (Newton round 1), obtained from the one-channel level-L closure
(Frobenius: A_(2m)(X) = A_m(X^2), A_(2m+1)(X) = (1+X+X^2) A_m(X^2)).

Query: q(n, j) = [X^j] (1+X+X^2)^n mod 2 (right-edge coordinate), e.g. the column
j = n - 1 next to the (constant 1) Rule 150 centre. Reading n and j MSB-first,
the state S is the parity vector of q(m, J + d), d = -1,0,1, where
(m, J) are the read prefixes; the extension maps are fixed 3x3 matrices over F2
per input digit pair (n_bit, j_bit). Base state: (m, J) = (0, 0) -> (0, 1, 0).

Run from 13-rule30: uv run python experiments/rule30/p3-newton-summary/control_rule150_extension.py
"""

from __future__ import annotations

import json
from pathlib import Path


def coeff_direct(n: int) -> int:
    a = 1
    for _ in range(n):
        a = a ^ (a << 1) ^ (a << 2)
    return a


def ext_tables():
    # q(2m+e, 2J+f+d') expressed from q(m, J + d):
    # A_(2m+e)(X) = (1+X+X^2)^e A_m(X^2); coefficient at 2J+f+d'' collects
    # A_m coefficient at (2J+f+d''-u)/2 for u in support of (1+X+X^2)^e.
    tab = {}
    for e in (0, 1):
        sup = [0] if e == 0 else [0, 1, 2]
        for f in (0, 1):
            M = []
            for dn in (-1, 0, 1):  # new offset
                row = [0, 0, 0]
                for u in sup:
                    x = f + dn - u  # q(2m+e, 2J + f + dn) needs A_m at (2J+x)/2
                    if x % 2 == 0:
                        d = x // 2
                        if -1 <= d <= 1:
                            row[d + 1] ^= 1
                        else:
                            raise AssertionError("offset outside the state window")
                M.append(row)
            tab[(e, f)] = M
    return tab


def query(n: int, j: int, base=(0, 1, 0)) -> int:
    tab = ext_tables()
    L = max(n.bit_length(), j.bit_length())
    s = list(base)
    for i in range(L - 1, -1, -1):
        M = tab[((n >> i) & 1, (j >> i) & 1)]
        s = [sum(M[r][c] & s[c] for c in range(3)) & 1 for r in range(3)]
    return s[1]


def main() -> None:
    try:
        ext_tables()
        offsets_ok = True
    except AssertionError:
        offsets_ok = False
    N = 600
    rows = [coeff_direct(n) for n in range(N + 1)]
    bad = 0
    checked = 0
    for n in range(N + 1):
        for j in range(0, 2 * n + 1):
            checked += 1
            bad += query(n, j) != ((rows[n] >> j) & 1)
    # wrong base states must fail somewhere
    wrong = {}
    for base in [(1, 0, 0), (0, 1, 1), (1, 1, 0)]:
        wrong[str(base)] = sum(query(n, j, base) != ((rows[n] >> j) & 1)
                               for n in range(N + 1) for j in range(2 * n + 1))
    col = [query(n, n - 1) for n in range(1, 65)]
    out = {"offsets_closed": offsets_ok, "checked_cells": checked, "mismatches": bad,
           "wrong_base_mismatches": wrong, "column_j_eq_n_minus_1_first64": col,
           "state_bits": 3, "steps": "ell(n) extension steps"}
    print(json.dumps(out))
    # (0,1,1) only changes q(0,1), which no cone query (0 <= j <= 2n) ever reads.
    assert offsets_ok and bad == 0 and wrong["(1, 0, 0)"] > 0 and wrong["(1, 1, 0)"] > 0
    (Path(__file__).resolve().parent / "control_rule150_extension.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
