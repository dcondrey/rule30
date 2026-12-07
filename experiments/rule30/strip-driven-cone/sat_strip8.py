"""Exact SAT query with a PERIODIC strip: does some strip pair (A, B) of period P (A, B each P free bits) drive
the 0001 cone to the event "cells 1..4 = 0111 at time 4k"?  The cone holds cells 1..t at time t; cells t+1, t+2
are the strip variables a[t mod P], b[t mod P].  Only cells that can influence cells 1..4 at time 4k are kept.

Run:  uv run --no-project --with python-sat python sat_strip8.py K [P]   -> prints one line, writes sat_strip{P}_block{K}.log beside it
"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
from pysat.solvers import Cadical153

K = int(sys.argv[1]); P = int(sys.argv[2]) if len(sys.argv) > 2 else 8
T = 4 * K
drive = [0, 0, 0, 1]
nv = 0
var = {}
def new():
    global nv
    nv += 1
    return nv
a = [new() for _ in range(P)]; b = [new() for _ in range(P)]
def v(t, i):
    key = (t, i)
    if key not in var:
        var[key] = new()
    return var[key]
def cell(t, i):
    """literal (variable) of cell i at time t, or a constant 0/1 for the drive"""
    if i == 0:
        return ("const", drive[t % 4])
    if i == t + 1:
        return ("var", a[t % P])
    if i == t + 2:
        return ("var", b[t % P])
    return ("var", v(t, i))
def width(t):
    return min(t, 4 + T - t)          # cone cells kept at time t
clauses = []
for t in range(T):
    for i in range(1, width(t + 1) + 1):
        o = v(t + 1, i)
        ins = [cell(t, i - 1), cell(t, i), cell(t, i + 1)]
        for ll in (0, 1):
            for mm in (0, 1):
                for rr in (0, 1):
                    vals = (ll, mm, rr)
                    out = ll ^ (mm | rr)
                    cl = []
                    skip = False
                    for (kind, x), val in zip(ins, vals):
                        if kind == "const":
                            if x != val:
                                skip = True; break
                        else:
                            cl.append(-x if val else x)
                    if skip:
                        continue
                    cl.append(o if out else -o)
                    clauses.append(cl)
clauses += [[-v(T, 1)], [v(T, 2)], [v(T, 3)], [v(T, 4)]]
t0 = time.time()
with Cadical153(bootstrap_with=clauses) as s:
    res = s.solve()
    model = s.get_model() if res else None
dt = time.time() - t0
line = f"period {P} strip, block {K} (time {T}): variables {nv}, clauses {len(clauses)}, CaDiCaL 1.5.3, {dt:.1f} s: " + ("SAT" if res else "UNSAT")
if res:
    A = "".join("1" if model[x - 1] > 0 else "0" for x in a)
    B = "".join("1" if model[x - 1] > 0 else "0" for x in b)
    line += f"  A={A} B={B}"
    # replay
    row = int(A[0]) | (int(B[0]) << 1)
    for t in range(1, T + 1):
        c = drive[(t - 1) % 4]
        row = (((row << 1) | c) ^ (row | (row >> 1))) & ((1 << t) - 1)
        row |= int(A[t % P]) << t
        row |= int(B[t % P]) << (t + 1)
    line += f"  replay cells 1..4 at time {T}: {''.join(str((row >> j) & 1) for j in range(4))} (event iff 0111)"
open(f"{HERE}/sat_strip{P}_block{K}.log", "w").write(line + "\n")
print(line)
