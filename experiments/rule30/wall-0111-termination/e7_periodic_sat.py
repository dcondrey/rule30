"""E7: SAT search for rows with G^n(x) = x, eventually periodic in space, that visit H.

Usage: uv run --offline --no-project --with python-sat python -B e7_periodic_sat.py [nobad] n M p [n M p ...]
(nobad drops the visit clause: a sanity run that must find e.g. the relay row P^infinity.)
Columns c_0 (drive) .. c_(M+1), each q = 4n bits on the cycle Z_q. For j = 1..M and every t:
c_j(t+1) = c_(j-1)(t) XOR (c_j(t) OR c_(j+1)(t)). Closure c_M = c_(M-p), c_(M+1) = c_(M-p+1).
c_1(t) = 1 for some t = 0 mod 4. A model gives the row x_j = c_j(0), which is re-checked by exact
evolution with wlib.G on L = M + 40 p + 8n cells (periodic part repeated). Appends to e7_periodic_sat.json.
"""
import json
import sys
import time
from pathlib import Path

from pysat.solvers import Cadical153

from wlib import G, in_H

NOBAD = sys.argv[1] == "nobad"
args = [int(a) for a in sys.argv[1 + NOBAD:]]


def solve(n, M, p):
    q = 4 * n
    nv = [0]

    def new():
        nv[0] += 1
        return nv[0]

    TRUE = new()
    cl = [[TRUE]]
    c = [[None] * q for _ in range(M + 2)]
    for t in range(q):
        c[0][t] = TRUE if (0, 1, 1, 1)[t % 4] else -TRUE
    for j in range(1, M + 2):
        for t in range(q):
            c[j][t] = new()
    for j in (M, M + 1):
        for t in range(q):
            a, b = c[j][t], c[j - p][t]
            cl += [[-a, b], [a, -b]]
    for j in range(1, M + 1):
        for t in range(q):
            a, b, d, y = c[j - 1][t], c[j][t], c[j + 1][t], c[j][(t + 1) % q]
            o = new()
            cl += [[-b, o], [-d, o], [b, d, -o]]
            cl += [[-y, a, o], [-y, -a, -o], [y, -a, o], [y, a, -o]]
    if not NOBAD:
        cl.append([c[1][t] for t in range(0, q, 4)])
    s = Cadical153(bootstrap_with=cl)
    t0 = time.time()
    sat = s.solve()
    rec = {"n": n, "M": M, "p": p, "vars": nv[0], "sat": sat, "seconds": round(time.time() - t0, 2)}
    if sat:
        m = set(l for l in s.get_model() if l > 0)
        col0 = [1 if c[j][0] in m else 0 for j in range(1, M + 1)]
        pre, per = col0[:M - p], col0[M - p:]
        rec.update({"row_preperiod": "".join(map(str, pre)), "row_period": "".join(map(str, per)),
                    "column1": "".join("1" if c[1][t] in m else "0" for t in range(q))})
        L = M + 40 * p + 8 * n
        cells = (pre + per * (L // p + 1))[:L]
        y = sum(b << i for i, b in enumerate(cells))
        z, vis = y, []
        for k in range(n):
            if in_H(z):
                vis.append(k)
            z = G(z)
        exact = L - 4 * n
        mask = (1 << exact) - 1
        rec.update({"exact_cells_checked": exact, "returns_to_itself": (z & mask) == (y & mask),
                    "visits_in_one_period": vis})
    s.delete()
    return rec


path = Path("e7_sanity_nobad.json" if NOBAD else "e7_periodic_sat.json")
allr = json.loads(path.read_text()) if path.exists() else []
for i in range(0, len(args), 3):
    r = solve(*args[i:i + 3])
    allr.append(r)
    path.write_text(json.dumps(allr, indent=1))
    print({k: r[k] for k in r if k not in ("row_preperiod", "row_period", "column1")}, flush=True)
