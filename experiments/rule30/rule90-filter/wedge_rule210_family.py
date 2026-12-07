#!/usr/bin/env python3
"""Rule 210 binary-wedge horizon: maximisers at small n and named families at large n.

wedge_control_census.py measures M_2^(210)(n) = 2^k - n with k minimal such that
2^k - n >= 3 for 1 <= n <= 18.  This script (i) lists the tail-2 maximisers for
small n by per-source enumeration, (ii) evaluates b_2 for the named families
1^n, 2^n, (12)^k, (21)^k, 1^(n-1)2, 2^(n-1)1 up to n=66 in O(n^2) per word, so the
staircase can be tested at n = 30, 31, 62, 63 without a 2^n census, and (iii) does
the same for Rule 30 as a control on the script.

    uv run --no-project python wedge_rule210_family.py
"""
from __future__ import annotations

import sys
from itertools import product

sys.path.insert(0, "experiments/rule30/rule90-filter")
from wedge_control_census import RULES, tables  # noqa: E402
from wedge_lemma_checks import EP  # noqa: E402


def horizon(rule, w, c, cap):
    _, _, bnd, cone = tables(RULES[rule])
    n = len(w)
    ep = EP(cone, bnd)
    for s in w:
        ep.append(s)
    b = 0
    for _ in range(cap):
        c1 = ep.peek(1)[1][n]
        c2 = ep.peek(2)[1][n]
        assert (c1 >> 1) != (c2 >> 1)
        cell, sym = (c2, 2) if (c2 >> 1) == 1 else (c1, 1)
        if cell != c:
            return b
        ep.append(sym)
        b += 1
    return None  # still binary at cap


def staircase(n):
    k = 0
    while (1 << k) - n < 3:
        k += 1
    return (1 << k) - n


def main():
    print("== Rule 210 tail-2 maximisers, n <= 10 (per-source enumeration)")
    for n in range(1, 11):
        best, words = -1, []
        for w in product((1, 2), repeat=n):
            b = horizon(210, w, 2, 3 * n + 4)
            if b > best:
                best, words = b, [w]
            elif b == best:
                words.append(w)
        show = " ".join("".join(map(str, w)) for w in words[:6])
        print(f"  n={n:2d} M_2={best:2d} staircase={staircase(n):2d} #max={len(words):4d} e.g. {show}")
    fams = {
        "1^n": lambda n: (1,) * n,
        "2^n": lambda n: (2,) * n,
        "(12)^*": lambda n: tuple(1 + (i % 2) for i in range(n)),
        "(21)^*": lambda n: tuple(2 - (i % 2) for i in range(n)),
        "1^(n-1)2": lambda n: (1,) * (n - 1) + (2,),
        "2^(n-1)1": lambda n: (2,) * (n - 1) + (1,),
    }
    for rule in (210, 30):
        print(f"== rule {rule}: b_2 of named families (None = still binary at cap 3n+4); staircase 2^k-n; n+1")
        for n in list(range(1, 19)) + [29, 30, 31, 32, 61, 62, 63, 64]:
            vals = {name: horizon(rule, f(n), 2, 3 * n + 4) for name, f in fams.items()}
            print(f"  n={n:2d} " + " ".join(f"{k}={v}" for k, v in vals.items()) + f"  stair={staircase(n)} n+1={n+1}", flush=True)


if __name__ == "__main__":
    main()
