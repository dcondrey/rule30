#!/usr/bin/env python3
"""Referee check 3: does the depth-6 argument transfer to depth 7 (and 1..8)?

Order of the one-period map F_phi on {0..3}^m for every phase phi = 0..27
(even and odd; the argument needs only even), m = 1..8, with my own cycle
code.  Then the rigorous period bound P0(m) = 14 * order, and for m = 7 a
kernel census of the seven forced cut cells to k = 2 * P0 + 1 with the
maximum of k_E(3) and its residues.  Exit 0 iff the m = 7 map is a permutation
of uniform order at every even phase (what the follow-up's argument needs).
"""
from __future__ import annotations

import os
import sys
from itertools import product
from math import lcm

P1 = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, P1)
from psi_kernel import CONE, Endpoint  # noqa: E402

D = tuple(int(c) for c in "2120030303000312031112300323")
FAILS: list[str] = []


def ok(name: str, cond: bool, detail: str = "") -> None:
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail else ""), flush=True)
    if not cond:
        FAILS.append(name)


def step_tuple(x: tuple[int, ...], z: int) -> tuple[int, ...]:
    out = [CONE[z][x[0]]]
    for l in range(1, len(x)):
        out.append(CONE[x[l - 1]][x[l]])
    return tuple(out)


def one_period(m: int, phase: int) -> dict:
    tab = {}
    for x in product(range(4), repeat=m):
        y = x
        for j in range(28):
            y = step_tuple(y, D[(phase + j) % 28])
        tab[x] = y
    return tab


def order_and_cycle_type(tab: dict) -> tuple[int, dict]:
    seen = set()
    order = 1
    cycles: dict[int, int] = {}
    for x in tab:
        if x in seen:
            continue
        y, n = x, 0
        while y not in seen:
            seen.add(y)
            y = tab[y]
            n += 1
        cycles[n] = cycles.get(n, 0) + 1
        order = lcm(order, n)
    return order, dict(sorted(cycles.items()))


orders_by_m: dict[int, list[int]] = {}
for m in range(1, 9):
    orders = []
    for phase in range(28):
        tab = one_period(m, phase)
        assert len(set(tab.values())) == 4 ** m, ("not a permutation", m, phase)
        o, ct = order_and_cycle_type(tab)
        orders.append(o)
        if phase == 0:
            print(f"m={m} phase=0 order={o} cycle type={ct}")
    orders_by_m[m] = orders
    even = orders[0::2]
    odd = orders[1::2]
    print(f"m={m}: even-phase orders={even}  odd-phase orders={odd}  P0=14*{max(even)}={14*max(even)}")

ok("m=6_even_phases_all_order_64_(document_line_25)", all(o == 64 for o in orders_by_m[6][0::2]))
o7 = orders_by_m[7][0::2]
ok("m=7_even_phases_uniform_order", len(set(o7)) == 1, f"orders={o7}")
ok("m=7_order_is_128_(document_section_3_prediction)", all(o == 128 for o in o7), f"orders={o7}")
ok("orders_are_2^m_for_m=1..8", all(all(o == 2 ** m for o in orders_by_m[m]) for m in range(1, 9)),
   str({m: sorted(set(orders_by_m[m])) for m in range(1, 9)}))
P0_7 = 14 * max(o7)

# ---- depth-7 kernel census to 2*P0+1 ----
DEPTH = 7


def forced(e: Endpoint, depth: int) -> tuple[tuple[int, ...], tuple[int, ...]]:
    n = e.length
    ee = e.clone()
    syms, cuts = [], []
    for _ in range(depth):
        cands = [(s, dia[n]) for s in (1, 2) for _, dia in (ee.peek(s),) if dia[n] >> 1 == 1]
        assert len(cands) == 1
        s, c = cands[0]
        ee.append(s)
        syms.append(s)
        cuts.append(c)
    return tuple(syms), tuple(cuts)


def k_e(cuts: tuple[int, ...], c: int) -> int:
    return next((j for j, cell in enumerate(cuts) if (cell & 1) != (c & 1)), len(cuts))


kmax = 2 * P0_7 + 1
e = Endpoint()
e.append(1)
e.append(2)
data = {}
for k in range(2, kmax + 1):
    e.append(1)
    e.append(2)
    assert e.length == 2 * k
    data[k] = forced(e, DEPTH)
block = [data[k][1] for k in range(2, 2 + P0_7)]
ext = [data[k][1] for k in range(2 + P0_7, 2 + 2 * P0_7)]
ok(f"depth7_cut_vector_P0={P0_7}_periodic_by_kernel_k=2..{kmax}", block == ext)
divs = [p for p in range(1, P0_7 + 1) if P0_7 % p == 0]
P7 = next(p for p in divs if all(block[i] == block[i + p] for i in range(len(block) - p)))
Psym7 = next(p for p in divs if all(data[2 + i][0] == data[2 + i + p][0] for i in range(P0_7 - p)))
kE3 = {k: k_e(data[k][1], 3) for k in data}
kE2 = {k: k_e(data[k][1], 2) for k in data}
p3 = next(p for p in divs if all(kE3[2 + i] == kE3[2 + i + p] for i in range(P0_7 - p)))
p2 = next(p for p in divs if all(kE2[2 + i] == kE2[2 + i + p] for i in range(P0_7 - p)))
m3 = max(kE3.values())
arg3 = [k for k in data if kE3[k] == m3]
hist3 = {v: sum(1 for k in data if kE3[k] == v) for v in sorted(set(kE3.values()))}
print(f"depth 7: minimal period of seven cut cells P={P7}, of seven forced symbols {Psym7}, of k_E(2) {p2}, of k_E(3) {p3}")
print(f"depth 7: k_E(2) max {max(kE2.values())}; k_E(3) max {m3} at k={arg3[:10]} residues mod {p3}: {sorted(set(k % p3 for k in arg3))}")
print(f"depth 7: histogram k_E(3) over k=2..{kmax}: {hist3}")
print(f"depth 7 would-be bound: k_E(3) <= 6 for all k>=2 is {'TRUE' if m3 <= 6 else 'FALSE (k_E(3)>=7 somewhere)'} at this depth; residue-144 values: {[kE3[k] for k in (144, 368, 592, 816)]}")

print()
if FAILS:
    print(f"REFEREE CHECK 3 FAILED: {FAILS}")
    sys.exit(1)
print("REFEREE CHECK 3: all pass")
sys.exit(0)
