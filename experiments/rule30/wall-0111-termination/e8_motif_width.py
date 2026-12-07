"""E8: least seed width carrying m exact periods of the 28-block motif.

Usage: uv run --offline --no-project --with python-sat python -B e8_motif_width.py m [w_start] [w_stop]
MOTIF(m, w): cells > w of the row are 0, and for blocks 0..T (T = 28m) the row is in H exactly at
1 + {0, 10, 13, 16, 26} + 28 i, 0 <= i < m. Same space-time encoding as e6_gap_sat.py. Tries w = w_start,
w_start + 1, ... and stops at the first satisfiable w, which is re-checked by exact simulation with wlib.G.
Appends to e8_motif_width.json.
"""
import json
import sys
import time
from pathlib import Path

from pysat.solvers import Cadical153

from wlib import G, in_H

m = int(sys.argv[1])
w0 = int(sys.argv[2]) if len(sys.argv) > 2 else 1
w1 = int(sys.argv[3]) if len(sys.argv) > 3 else 400
T = 28 * m
VIS = sorted(1 + o + 28 * i for i in range(m) for o in (0, 10, 13, 16, 26))


def instance(w):
    L = 4 * T + 5
    nv = [0]

    def new():
        nv[0] += 1
        return nv[0]

    TRUE = new()
    cl = [[TRUE]]
    x = [[None] * (L + 2) for _ in range(4 * T + 1)]
    for j in range(1, L + 1):
        x[0][j] = new()
        if j > w:
            cl.append([-x[0][j]])
    for t in range(4 * T):
        d = (0, 1, 1, 1)[t % 4]
        for j in range(1, L - t):
            a = TRUE if (j == 1 and d) else (None if j == 1 else x[t][j - 1])
            b, c = x[t][j], x[t][j + 1]
            o = new()
            cl += [[-b, o], [-c, o], [b, c, -o]]
            y = new()
            x[t + 1][j] = y
            if a is None:
                cl += [[-y, o], [y, -o]]
            else:
                cl += [[-y, a, o], [-y, -a, -o], [y, -a, o], [y, a, -o]]
    for k in range(T + 1):
        c1, c2, c3, c4, c5 = (x[4 * k][j] for j in range(1, 6))
        if k in VIS:
            cl += [[-c1], [-c2], [-c3], [c4, c5]]
        else:
            # not in H: c1 or c2 or c3 or (not c4 and not c5)
            z = new()
            cl += [[-z, -c4], [-z, -c5], [c1, c2, c3, z]]
    return cl, x, L


path = Path("e8_motif_width.json")
allr = json.loads(path.read_text()) if path.exists() else []
for w in range(w0, w1 + 1):
    cl, x, L = instance(w)
    s = Cadical153(bootstrap_with=cl)
    t0 = time.time()
    sat = s.solve()
    rec = {"m": m, "w": w, "T": T, "sat": sat, "seconds": round(time.time() - t0, 2)}
    if sat:
        mod = set(l for l in s.get_model() if l > 0)
        y = sum(1 << (j - 1) for j in range(1, w + 1) if x[0][j] in mod)
        z, vis = y, []
        for k in range(T + 1):
            if in_H(z):
                vis.append(k)
            z = G(z)
        rec.update({"seed": y, "exact_visits_match": vis == VIS})
    s.delete()
    allr.append(rec)
    path.write_text(json.dumps(allr, indent=1))
    print(rec, flush=True)
    if sat:
        break
