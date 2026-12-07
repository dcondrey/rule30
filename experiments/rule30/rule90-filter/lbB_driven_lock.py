"""Periodic centre drives on a zero-initial right half-line: does column 1 lock?

Replays 974154e19d50eaf0 (lock-driven half-line, primitive nonconstant necklaces p<=8) and
c366b88afc4610dd (tail periodicity of the lone-seed right half driven by its own centre) on
every control, plus the boundary-prefix non-synchronization test of
r30-driven-zero-origin-prefix-control-nonsynchronization: two controllers sharing an 8-bit
prefix, then the common drive (01)^inf; count later site-one disagreements.
"""
import random
from lbB_common import RULES, half_int_step, eventual_period, step_full

T = 20000
QMAX = 2000
MASK = (1 << (T + 2)) - 1


def necklaces(p):
    seen, out = set(), []
    for v in range(1, 2 ** p - 1):
        w = tuple((v >> k) & 1 for k in range(p))
        rots = {w[i:] + w[:i] for i in range(p)}
        if w in seen:
            continue
        seen |= rots
        # primitive
        if all(w != w[d:] + w[:d] for d in range(1, p)):
            out.append(w)
    return out


for rule in RULES:
    print(f"=== Rule {rule}")
    locked = total = 0
    examples = []
    for p in range(2, 9):
        for w in necklaces(p):
            row = 0
            col1 = []
            for t in range(T):
                col1.append(row & 1)
                row = half_int_step(rule, row, w[t % p], MASK)
            per = eventual_period(col1[T // 5:], QMAX)
            total += 1
            if per is not None:
                locked += 1
                if len(examples) < 6:
                    examples.append(("".join(map(str, w)), per))
    print(f"  drives p=2..8 primitive nonconstant: {locked} of {total} lock (period<= {QMAX}, T={T}); examples {examples}")
    # lone seed right half driven by its own centre (== actual right half), tail periodicity
    row = {0: 1}
    rows = [row]
    for _ in range(1400):
        row = step_full(rule, row); rows.append(row)
    tail = [rows[1400].get(x, 0) for x in range(1400 - 117, 1401)]
    print("  lone-seed row at t=1400, right tail (117 cells) eventual period <=40:", eventual_period(tail, 40, 2))
    # non-synchronization: two controllers with common 8-bit prefix, then (01)^inf
    rng = random.Random(7)
    d = [rng.randint(0, 1) for _ in range(8)]
    b1 = d + [rng.randint(0, 1) for _ in range(124)]
    b2 = d + [rng.randint(0, 1) for _ in range(124)]
    traces = []
    for b in (b1, b2):
        row = 0
        tr = []
        for t in range(3000):
            c = b[t] if t < len(b) else (t - len(b)) % 2
            row = half_int_step(rule, row, c, MASK)
            tr.append(row & 1)
        traces.append(tr)
    diffs = [t for t in range(len(b1), 3000) if traces[0][t] != traces[1][t]]
    print(f"  two controllers, common (01) drive from t=132: site-1 disagreements in [132,3000): {len(diffs)}, last at {diffs[-1] if diffs else None}")
