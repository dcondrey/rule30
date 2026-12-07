"""Oracle cross-check with psi_kernel.Endpoint only: horizon-q L_1(c) signatures of 1^m and 2^m, m <= M."""
from __future__ import annotations

import sys
from itertools import product

sys.path.insert(0, "experiments/rule30/p1-period2-invariant")
from psi_kernel import Endpoint  # noqa: E402

M = int(sys.argv[1]) if len(sys.argv) > 1 else 64
Q = int(sys.argv[2]) if len(sys.argv) > 2 else 8


def in_L1(e: Endpoint, last: int, c: int) -> int:
    n = e.length
    for s in (1, 2):
        _, nd = e.peek(s)
        if nd[n] == c:
            return 0 if (s == 1 and last == 1) else 1
    return 0


for sym in (1, 2):
    sigs = {2: [], 3: []}
    base = Endpoint()
    for m in range(1, M + 1):
        base.append(sym)
        row = {2: [], 3: []}
        for l in range(1, Q + 1):
            for v in product((1, 2), repeat=l):
                e = base.clone()
                for s in v:
                    e.append(s)
                for c in (2, 3):
                    row[c].append(in_L1(e, v[-1], c))
        for c in (2, 3):
            sigs[c].append(tuple(row[c]))
    for c in (2, 3):
        counts = []
        for qq in range(1, Q + 1):
            k = sum(2 ** l for l in range(1, qq + 1))
            counts.append(len({s[:k] for s in sigs[c]}))
        print(f"{sym}^m, m<={M}, c={c}: distinct signatures at horizon q=1..{Q}: {counts}")
