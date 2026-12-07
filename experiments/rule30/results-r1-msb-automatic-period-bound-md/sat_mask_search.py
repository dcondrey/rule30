"""SAT search for an N-state MSB machine whose mask u(q*n+r) violates the sharp bound.

Unknown: transitions t[s][d], outputs o[s], root 0 with a 0-loop. Constrained (window
qn+r < 2^L, canonical prefixes): u(q n + r) = v[n mod p] for n >= n0, with v free of
least period p (each maximal proper divisor p/l is NOT a period of v). UNSAT excludes
every machine and every such v for onset <= n0 within the window; SAT is verified
exactly by the LSD classifier before being reported.

mode period: p given (a+b>N by choice), n0=2^N
mode onset : p=P_sharp, n0=2^N, plus a forced mismatch u(n)!=u(n+P) at some n in [H_sharp, n0)
"""
from __future__ import annotations

import itertools
import json
import math
import sys
import time
from pathlib import Path

from pysat.solvers import Cadical153

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[0] / "r1-isolated-column"))
from automatic_period_bound import mismatch as lsd_mismatch, reachable  # noqa: E402
from msb_period_sharp_audit import reverse  # noqa: E402
from odd_mask_probe import compose  # noqa: E402


def sharp(N):
    return 2 ** max(0, N - 2), 2 ** (N - 1) * math.lcm(*range(1, N + 1, 2))


def verify(delta, out, q, r):
    rd, ro = reverse(delta, out)
    cd, co = compose(rd, ro, q, r)
    return dict(machine_reachable=reachable(delta),
                mask_eventually_periodic=lsd_mismatch(cd, co)["eventually_periodic"])


def encode(N, q, r, p, mode, L):
    """The CNF alone, so a CEGIS loop can own the solver without copying the encoding.

    Returns (clauses, t, o, v, nvars). Variable allocation is positional through `new()`,
    so this body must stay byte-for-byte the clause and variable sequence `solve` built
    before the split; `onset_cegis_probe.py` asserts the committed vars/clauses counts of
    two logged runs against it.
    """
    H, P = sharp(N)
    n0 = 2 ** N
    nv = [0]

    def new():
        nv[0] += 1
        return nv[0]
    t = [[[new() for _ in range(N)] for _ in range(2)] for _ in range(N)]
    o = [new() for _ in range(N)]
    x = {}
    clauses = []
    for s in range(N):
        for d in range(2):
            clauses.append(t[s][d][:])
            clauses += [[-t[s][d][a], -t[s][d][b]] for a, b in itertools.combinations(range(N), 2)]
    clauses.append([t[0][0][0]])
    for m in range(0, 1 << L):
        x[m] = [new() for _ in range(N)]
    clauses.append([x[0][0]])
    for s in range(1, N):
        clauses.append([-x[0][s]])
    for m in range(0, 1 << (L - 1)):
        for d in range(2):
            child = 2 * m + d
            if child == 0:
                continue
            for s in range(N):
                for s2 in range(N):
                    clauses.append([-x[m][s], -t[s][d][s2], x[child][s2]])
    v = [new() for _ in range(p)]
    if mode == "period":
        for l in {pr for pr in range(2, p + 1) if p % pr == 0 and all(pr % z for z in range(2, pr))}:
            step = p // l
            diffs = []
            for i in range(p):
                dvar = new()
                a, b = v[i], v[(i + step) % p]
                clauses += [[-dvar, a, b], [-dvar, -a, -b]]
                diffs.append(dvar)
            clauses.append(diffs)

    def outv(m, val_var, sign_eq=True):
        for s in range(N):
            if sign_eq:
                clauses.append([-x[m][s], -o[s], val_var])
                clauses.append([-x[m][s], o[s], -val_var])

    top = ((1 << L) - r + q - 1) // q
    for n in range(n0, top):
        m = q * n + r
        if m < (1 << L):
            outv(m, v[n % p])
    if mode == "onset":
        sel = []
        for n in range(H, n0):
            m1, m2 = q * n + r, q * (n + P) + r
            if m2 >= (1 << L):
                continue
            z = new()
            sel.append(z)
            for s in range(N):
                for s2 in range(N):
                    clauses.append([-z, -x[m1][s], -x[m2][s2], o[s], o[s2]])
                    clauses.append([-z, -x[m1][s], -x[m2][s2], -o[s], -o[s2]])
        clauses.append(sel)
    return clauses, t, o, v, nv[0]


def solve(N, q, r, p, mode, L, timeout=None):
    clauses, t, o, v, nvars = encode(N, q, r, p, mode, L)
    solver = Cadical153(bootstrap_with=clauses)
    ok = solver.solve()
    res = dict(N=N, q=q, r=r, p=p, mode=mode, L=L, vars=nvars, clauses=len(clauses), sat=ok)
    if ok:
        model = set(l for l in solver.get_model() if l > 0)
        delta = tuple(tuple(next(a for a in range(N) if t[s][d][a] in model) for d in range(2)) for s in range(N))
        out = tuple(int(o[s] in model) for s in range(N))
        res.update(delta=delta, output=out)
        res.update(verify(delta, out, q, r))
    solver.delete()
    return res


def recheck(log):
    """Re-run the exact classifier over the SAT records of an existing log, for
    logs written before `verify` existed."""
    for line in Path(log).read_text().splitlines():
        rec = json.loads(line)
        if not rec["sat"]:
            continue
        delta = tuple(tuple(row) for row in rec["delta"])
        out = tuple(rec["output"])
        keys = ("N", "q", "r", "p", "mode", "L")
        print(json.dumps(dict(recheck_of=Path(log).name, **{k: rec[k] for k in keys},
                              delta=delta, output=out,
                              **verify(delta, out, rec["q"], rec["r"]))), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "recheck":
        recheck(sys.argv[2])
        sys.exit(0)
    N, q, r, mode, L = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5])
    p = int(sys.argv[6]) if len(sys.argv) > 6 else sharp(N)[1]
    t0 = time.time()
    res = solve(N, q, r, p, mode, L)
    res["seconds"] = round(time.time() - t0, 1)
    print(json.dumps(res), flush=True)
