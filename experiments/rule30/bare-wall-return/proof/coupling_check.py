"""Kill test for the truncation coupling (shortening relation y -> y^- = y minus its top bit).
Front lemma: if rows agree on cells 1..D-1 at time t, they agree on 1..D-2 at t+1, and also on
cell D-1 when that cell is 1 (OR masking). The coupling would be a shortening relation if the
difference front from the top bit stalled before cell 5 (the trigger window) until y^- is
certified, so that y and y^- have the same H-visits. Reports, in (width, value) order: the first
seed where the H-visit block sets differ, the first time the rows differ at a cell <= 5, the
certification block of y^-, and the fraction of seeds of width <= W where the front reaches cell 5
before y^- is certified. Writes coupling_check.json."""
import json
import sys
from pathlib import Path

from lib import D, step, G, certified, inH


def hset(y, cap=4000):
    out = []
    for k in range(cap):
        if certified(y):
            return out, k
        if inH(y):
            out.append(k)
        y = G(y)
    raise RuntimeError


def front_time(y, z, T):
    for t in range(T):
        if (y ^ z) & 31:
            return t
        c = D[t % 4]
        y, z = step(y, c), step(z, c)
    return None


W = int(sys.argv[1]) if len(sys.argv) > 1 else 12
W0 = int(sys.argv[2]) if len(sys.argv) > 2 else 2
first = None; early = total = 0
for w in range(W0, W + 1):
    for y in range(1 << (w - 1), 1 << w):
        ym = y - (1 << (w - 1))
        hy, _ = hset(y); hm, em = hset(ym)
        ft = front_time(y, ym, 4 * em + 4)
        total += 1
        early += ft is not None
        if first is None and hy != hm:
            first = dict(seed=y, seed_minus=ym, H_blocks_y=hy, H_blocks_y_minus=hm,
                         front_reaches_cell5_at_step=ft, y_minus_certified_block=em)
out = dict(W=W, W0=W0, first_difference=first, seeds=total, front_reaches_cell5_before_certification=early)
print(json.dumps(out))
Path(__file__).with_name("coupling_check_W0_%d.json" % W0).write_text(json.dumps(out) + "\n")
