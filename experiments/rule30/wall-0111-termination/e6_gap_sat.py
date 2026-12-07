"""E6: SAT instances GAP(D, T): a row with an H-visit in every block window [k, k+D] up to block T.

Usage: uv run --offline --no-project --with python-sat python -B e6_gap_sat.py D T [T2 ...]
Variables are the space-time cells x_j(t), 0 <= t <= 4T, 1 <= j <= 4T + 5 - t (the cells the first 4T+5
cells of the row decide); x_0(t) is the drive 0111. Each step is x_j(t+1) = x_(j-1)(t) XOR
(x_j(t) OR x_(j+1)(t)), Tseitin-encoded. v_k <-> (cells 1..3 at time 4k are 0 and cell 4 or 5 is 1).
Solved with CaDiCaL 1.5.3. A satisfying row is re-simulated with wlib.G (zero tail beyond 4T+5 cells,
which cannot affect blocks <= T) and its visits are checked. Appends results to e6_gap_sat.json.
"""
import json
import sys
import time
from pathlib import Path

from pysat.solvers import Cadical153

from wlib import G, in_H

D = int(sys.argv[1])
TS = [int(a) for a in sys.argv[2:]]


def solve(D, T):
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
    for t in range(4 * T):
        d = (0, 1, 1, 1)[t % 4]
        for j in range(1, L - t):
            a = TRUE if (j == 1 and d) else (None if j == 1 else x[t][j - 1])
            b, c = x[t][j], x[t][j + 1]
            o = new()  # o = b | c
            cl += [[-b, o], [-c, o], [b, c, -o]]
            y = new()
            x[t + 1][j] = y
            if a is None:  # a = 0: y = o
                cl += [[-y, o], [y, -o]]
            else:  # y = a xor o
                cl += [[-y, a, o], [-y, -a, -o], [y, -a, o], [y, a, -o]]
    v = []
    for k in range(T + 1):
        c1, c2, c3, c4, c5 = (x[4 * k][j] for j in range(1, 6))
        vk = new()
        cl += [[-vk, -c1], [-vk, -c2], [-vk, -c3], [-vk, c4, c5], [vk, c1, c2, c3, -c4], [vk, c1, c2, c3, -c5]]
        v.append(vk)
    for k in range(0, T - D + 1):
        cl.append(v[k:k + D + 1])
    s = Cadical153(bootstrap_with=cl)
    t0 = time.time()
    sat = s.solve()
    dt = time.time() - t0
    rec = {"D": D, "T": T, "vars": nv[0], "clauses": len(cl), "sat": sat, "seconds": round(dt, 2)}
    if sat:
        m = set(l for l in s.get_model() if l > 0)
        y = sum(1 << (j - 1) for j in range(1, L + 1) if x[0][j] in m)
        vis, z = [], y
        for k in range(T + 1):
            if in_H(z):
                vis.append(k)
            z = G(z)
        gaps_ok = vis and vis[0] <= D and all(b - a <= D for a, b in zip(vis, vis[1:])) and T - vis[-1] <= D
        rec.update({"row_hex": hex(y), "visits": vis, "exact_check_gaps_ok": bool(gaps_ok)})
    s.delete()
    return rec


path = Path("e6_gap_sat.json")
allr = json.loads(path.read_text()) if path.exists() else []
for T in TS:
    r = solve(D, T)
    allr.append(r)
    path.write_text(json.dumps(allr, indent=1))
    print({k: r[k] for k in ("D", "T", "vars", "sat", "seconds")}, r.get("exact_check_gaps_ok"), len(r.get("visits", [])), flush=True)
    if not r["sat"]:
        break
