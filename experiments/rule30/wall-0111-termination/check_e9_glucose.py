"""Second-solver check of E9: STRIP(n, M_n - 1) satisfiable and STRIP(n, M_n) unsatisfiable under Glucose 4.

Usage: uv run --offline --no-project --with python-sat python -B check_e9_glucose.py
Rebuilds the clauses with e9_strip_sat's encoding but solves with Glucose4 instead of CaDiCaL, for every
n recorded in e9_strip_sat.json. A satisfying model of STRIP(n, M_n - 1) is checked cell by cell against
the rule. Writes check_e9_glucose.json.
"""
import json

from pysat.solvers import Glucose4


def build(n, M):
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
    return cl, c, q


def val(m, lit):
    return (lit in m) if lit > 0 else (-lit not in m)


res = {}
for n, r in json.load(open("e9_strip_sat.json")).items():
    n, Mn = int(n), r["M_n"]
    if Mn is None:
        continue
    out = {}
    for M, want in ((Mn - 1, True), (Mn, False)):
        if M < 1:
            continue
        cl, c, q = build(n, M)
        s = Glucose4(bootstrap_with=cl)
        sat = s.solve()
        ok = sat == want
        if sat:
            m = set(l for l in s.get_model() if l > 0)
            X = [[int(val(m, c[j][t])) for t in range(q)] for j in range(M + 2)]
            ok = ok and all(X[j][(t + 1) % q] == X[j - 1][t] ^ (X[j][t] | X[j + 1][t])
                            for j in range(1, M + 1) for t in range(q)) and any(X[1][t] for t in range(0, q, 4))
        s.delete()
        out[M] = {"sat": sat, "agrees": ok}
    res[n] = out
    print(n, out, flush=True)
json.dump(res, open("check_e9_glucose.json", "w"), indent=1)
