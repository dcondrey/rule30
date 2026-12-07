"""Exact minimum |Q_tail| over ALL purely periodic v with least period p, radix k.

|Q_tail| = number of classes of the residue automaton r -> (k*r+d) mod p under
bisimulation with output v(r). An N-state eventually periodic sequence with tail
period p exists iff min over v of |Q_tail| <= N (extra prefix states only add).
Compared with a+d, the proof's lower bound. Exhaustive over all 2^p labelings.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from radix_census import split_period  # noqa: E402


def classes(v, succ, p):
    cls = v[:]
    n = len(set(cls))
    while True:
        ids = {}
        new = [ids.setdefault((cls[r],) + tuple(cls[s] for s in succ[r]), len(ids)) for r in range(p)]
        m = len(ids)
        cls = new
        if m == n:
            return m
        n = m


def least_period(bits, p):
    return all(any(bits[i] != bits[(i + q) % p] for i in range(p)) for q in range(1, p) if p % q == 0)


def main(bases, pmax):
    rows = []
    for k in bases:
        for p in range(1, pmax + 1):
            succ = [[(k * r + d) % p for d in range(k)] for r in range(p)]
            best = None
            for mask in range(1 << p):
                bits = [(mask >> i) & 1 for i in range(p)]
                if not least_period(bits, p):
                    continue
                m = classes(bits, succ, p)
                if best is None or m < best:
                    best = m
            e, d, a = split_period(p, k)
            rows.append(dict(base=k, p=p, e=e, d=d, a=a, bound=a + d, min_states=best))
            print(json.dumps(rows[-1]), flush=True)
    (HERE / "radix-min-states.json").write_text(json.dumps(rows, indent=1) + "\n")


if __name__ == "__main__":
    main([int(x) for x in sys.argv[1].split(",")], int(sys.argv[2]))
