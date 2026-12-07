"""Depth-five mask affinity, singleton populations, and the drive-01 spatial tail, per control.

r30-mask-depth-five-affinity-obstruction: for rows supported in [-5,5], group by the six-bit
centre prefix; is B_5=x_(-5)(0) an affine GF(2) function of the mask Z_0..Z_4, Z_t=(1+C_t)R_t,
on the realised mask set? Reports the first centre prefix where affinity fails.
166649834cba751a: population of the singleton row at dyadic times (Rule 30 population
divergence is the step used against the Rule 150 source factor).
c366b88afc4610dd: zero-initial right half driven by w=01 for 1400 steps; is the spatial tail
(the source's window is cells 78..194 of the first 195 cells; the front window is also reported) eventually periodic with period <= 40?
"""
import itertools
from lbB_common import RULES, step_full, half_int_step, eventual_period


def affine_consistent(samples):
    """samples: set of (mask tuple, value). Is there an affine map agreeing on all?"""
    rows = []
    for m, v in samples:
        rows.append(list(m) + [1, v])
    # Gaussian elimination over GF(2) on augmented matrix
    ncol = len(rows[0]) - 1
    r = 0
    for c in range(ncol):
        piv = next((i for i in range(r, len(rows)) if rows[i][c]), None)
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        for i in range(len(rows)):
            if i != r and rows[i][c]:
                rows[i] = [a ^ b for a, b in zip(rows[i], rows[r])]
        r += 1
    return not any(all(x == 0 for x in row[:-1]) and row[-1] for row in rows)


for rule in RULES:
    print(f"=== Rule {rule}")
    groups = {}
    sites = list(range(-5, 6))
    for bits in itertools.product((0, 1), repeat=11):
        if not any(bits):
            continue
        row = {s: 1 for s, b in zip(sites, bits) if b}
        C, R = [], []
        for _ in range(6):
            C.append(row.get(0, 0)); R.append(row.get(1, 0))
            row = step_full(rule, row)
        Z = tuple((1 ^ C[t]) & R[t] for t in range(5))
        groups.setdefault(tuple(C), set()).add((Z, bits[0]))
    bad = [("".join(map(str, c)), len(s)) for c, s in sorted(groups.items()) if not affine_consistent(s)]
    print(f"  depth-5: {len(groups)} centre prefixes; affinity of B_5 in the mask fails for {len(bad)} prefixes; first: {bad[:3]}")
    row = {0: 1}
    pops = {}
    for t in range(1, 257):
        row = step_full(rule, row)
        if t & (t - 1) == 0:
            pops[t] = len(row)
    print("  singleton population at dyadic times:", pops)
    T = 1400
    mask = (1 << (T + 2)) - 1
    r = 0
    for t in range(T):
        r = half_int_step(rule, r, t % 2, mask)
    near_wall = [(r >> i) & 1 for i in range(78, 195)]   # the source's window: cells 78..194 of the first 195
    near_front = [(r >> i) & 1 for i in range(T - 117, T)]
    print("  drive 01 from zero, row at t=1400: cells 78..194 eventual period <=40:", eventual_period(near_wall, 40, 4),
          "| cells 1283..1399:", eventual_period(near_front, 40, 4))
