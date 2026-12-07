"""Rotating the 4-cell unit: is any rotation a symmetry, and do the switching
systems it suggests behave any differently?

Two readings have to be separated.

  Rotate the FRAME -- relabel which axis is read as time.  Legitimate, changes
  no dynamics; that is the light-cone frame change of
  `docs/rule30/RESULTS-ordered-wedge-glide.md`.

  Rotate the RULE -- permute the roles of the four sites of the unit.  This is
  only informative if some rotation FIXES rule 30, because otherwise the result
  is a statement about a different dynamical system.  `rule_orbit` settles it.

`switching_traces` then measures the systems anyway, as controls: if rule 30's
aperiodicity were fragile under mirroring, that would itself be a finding.

Run: uv run python rotations.py [T]
"""

from __future__ import annotations

import sys

QMAX = 4000


def table(rule: int) -> list[int]:
    return [(rule >> i) & 1 for i in range(8)]


def mirror(rule: int) -> int:
    """Left-right reflection of the local rule."""
    t = table(rule)
    out = 0
    for i in range(8):
        left, mid, right = (i >> 2) & 1, (i >> 1) & 1, i & 1
        if t[(right << 2) | (mid << 1) | left]:
            out |= 1 << i
    return out


def complement(rule: int) -> int:
    """0 <-> 1 relabelling of the local rule."""
    t = table(rule)
    out = 0
    for i in range(8):
        left, mid, right = (i >> 2) & 1, (i >> 1) & 1, i & 1
        j = ((1 - left) << 2) | ((1 - mid) << 1) | (1 - right)
        if not t[j]:
            out |= 1 << i
    return out


def rule_orbit(rule: int = 30) -> set[int]:
    """Closure of `rule` under mirror and complement."""
    seen: set[int] = set()
    frontier = {rule}
    while frontier:
        r = frontier.pop()
        if r in seen:
            continue
        seen.add(r)
        frontier |= {mirror(r), complement(r)}
    return seen


def step(row: int, rule: int, mask: int) -> int:
    out = 0
    for i, bit in enumerate(table(rule)):
        if not bit:
            continue
        left, mid, right = (i >> 2) & 1, (i >> 1) & 1, i & 1
        sel = (row << 1) if left else ~(row << 1)
        sel &= row if mid else ~row
        sel &= (row >> 1) if right else ~(row >> 1)
        out |= sel & mask
    return out & mask


def centre_trace(schedule, T: int) -> int:
    """schedule(t, c) -> rule number.  Lone seed.  Packed centre column."""
    mask = (1 << (2 * T + 8)) - 1
    mid = T + 4
    row = 1 << mid
    acc = 0
    for t in range(T):
        c = (row >> mid) & 1
        if c:
            acc |= 1 << t
        row = step(row, schedule(t, c), mask)
    return acc


def eventual_period(v: int, T: int, qmax: int = QMAX, frac: float = 0.5):
    """Least q <= qmax with v q-periodic on the last `frac` of [0,T), else None.

    Raises if T is too short to certify a period as large as qmax.  Returning
    None there would be a false negative that reads as "aperiodic", which is
    the one mistake this file exists to avoid: a horizon too short to see the
    answer is not evidence of the answer.
    """
    lo = int(T * (1 - frac))
    if T - qmax - lo <= qmax:
        raise ValueError(
            f"horizon too short to certify: T={T}, qmax={qmax}, frac={frac} "
            f"leaves a {T - lo}-long tail; need T*frac > 2*qmax")
    for q in range(1, qmax + 1):
        n = T - q - lo
        if (((v >> lo) ^ (v >> (lo + q))) & ((1 << n) - 1)) == 0:
            return q
    return None


def schedules(M: int) -> dict:
    return {
        "plain rule 30 (control)": lambda t, c: 30,
        "plain mirror (control)": lambda t, c: M,
        "alternate every step": lambda t, c: 30 if t % 2 == 0 else M,
        "alternate every 4 steps": lambda t, c: 30 if (t // 4) % 2 == 0 else M,
        "switch on centre value": lambda t, c: 30 if c == 0 else M,
        "switch when centre hits 0": lambda t, c: M if c == 0 else 30,
    }


def _main(T: int) -> None:
    print("[1] is any rotation a symmetry of rule 30?")
    print(f"    mirror(30) = {mirror(30)}   complement(30) = {complement(30)}")
    print(f"    orbit under <mirror, complement> = {sorted(rule_orbit(30))}")
    print("    30 is fixed by neither generator, so no nontrivial rotation is")
    print("    a symmetry: rotating the rule always leaves rule 30.")
    M = mirror(30)
    print(f"\n[2] switching systems, lone seed, T={T}, period cap {QMAX}")
    for name, sch in schedules(M).items():
        v = centre_trace(sch, T)
        q = eventual_period(v, T)
        print(f"    {name:28s} period {str(q):>6s}   "
              f"density {bin(v).count('1') / T:.4f}")


if __name__ == "__main__":
    _main(int(sys.argv[1]) if len(sys.argv) > 1 else 20000)
