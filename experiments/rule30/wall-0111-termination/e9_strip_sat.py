"""E9: least strip width M_n excluding H-visits from rows whose first M+1 cells are G^n-periodic.

Usage: uv run --offline --no-project --with python-sat python -B e9_strip_sat.py MMAX n [n ...]
STRIP(n, M): columns c_0 (drive) .. c_(M+1) on Z_q, q = 4n; c_j(t+1) = c_(j-1)(t) XOR (c_j(t) OR c_(j+1)(t))
for j = 1..M; c_1(t) = 1 for some t = 0 mod 4. Unsatisfiability is monotone in M (a strip of width M+1
restricts to one of width M), so M_n is found by increasing M. CaDiCaL 1.5.3. Appends to e9_strip_sat.json.
"""
import json
import sys
import time
from pathlib import Path

from pysat.solvers import Cadical153

MMAX = int(sys.argv[1])
NS = [int(a) for a in sys.argv[2:]]


def strip(n, M):
    q = 4 * n
    nv = [0]

    def new():
        nv[0] += 1
        return nv[0]

    T = new()
    cl = [[T]]
    c = [[None] * q for _ in range(M + 2)]
    for t in range(q):
        c[0][t] = T if (0, 1, 1, 1)[t % 4] else -T
    for j in range(1, M + 2):
        for t in range(q):
            c[j][t] = new()
    for j in range(1, M + 1):
        for t in range(q):
            a, b, d, y = c[j - 1][t], c[j][t], c[j + 1][t], c[j][(t + 1) % q]
            o = new()
            cl += [[-b, o], [-d, o], [b, d, -o], [-y, a, o], [-y, -a, -o], [y, -a, o], [y, a, -o]]
    cl.append([c[1][t] for t in range(0, q, 4)])
    s = Cadical153(bootstrap_with=cl)
    r = s.solve()
    s.delete()
    return r


path = Path("e9_strip_sat.json")
res = json.loads(path.read_text()) if path.exists() else {}
for n in NS:
    t0 = time.time()
    M_n = None
    for M in range(1, MMAX + 1):
        if not strip(n, M):
            M_n = M
            break
    res[str(n)] = {"q": 4 * n, "M_n": M_n, "MMAX": MMAX, "seconds": round(time.time() - t0, 1)}
    path.write_text(json.dumps(res, indent=1))
    print(n, res[str(n)], flush=True)
