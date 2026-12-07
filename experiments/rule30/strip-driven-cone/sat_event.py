"""Exact-cone SAT query: does some right row (any values on cells 1, 2, ...) have the event
"row begins 0111 at time 4k" under the drive 0001 (cell 0 = 1 iff t = 3 mod 4)?

Variables: v(t, i) for cell i >= 1 at time t, kept only while i <= 4 + 4k - t (the cells that can
influence cells 1..4 at time 4k).  Row 0 free.  Each update v(t+1,i) = v(t,i-1) XOR (v(t,i) OR v(t,i+1))
is the 8 truth-table clauses; cell 0 is the constant drive bit.  Final clauses force cells 1..4 at time 4k
to 0, 1, 1, 1.  UNSAT means no row has the event at block k; by the shift lemma (the row at time 4j is a
row and the drive repeats) none has it at any block >= k.  SAT gives an explicit finite seed (row 0 of the
model, zero beyond cell 4 + 4k) with the event at block k.

Run:  uv run --no-project --with python-sat python /tmp/sat_event.py K [timeout_s]   -> writes /tmp/sat_block{K}.cnf and .log
"""
import sys, time
from pysat.solvers import Cadical153

K = int(sys.argv[1]); TMO = float(sys.argv[2]) if len(sys.argv) > 2 else 1e9
W0 = int(sys.argv[3]) if len(sys.argv) > 3 else None   # optional: cells > W0 are zero at time 0 (finite seed of width <= W0)
T = 4 * K
drive = [0, 0, 0, 1]
nv = 0
var = {}
def v(t, i):
    global nv
    key = (t, i)
    if key not in var:
        nv += 1; var[key] = nv
    return var[key]
width = lambda t: 4 + T - t
clauses = []
for t in range(T):
    b = drive[t % 4]
    for i in range(1, width(t + 1) + 1):
        o = v(t + 1, i); m = v(t, i); r = v(t, i + 1)
        if i == 1:
            # l is the constant b
            for mm in (0, 1):
                for rr in (0, 1):
                    out = b ^ (mm | rr)
                    clauses.append([(-m if mm else m), (-r if rr else r), (o if out else -o)])
        else:
            l = v(t, i - 1)
            for ll in (0, 1):
                for mm in (0, 1):
                    for rr in (0, 1):
                        out = ll ^ (mm | rr)
                        clauses.append([(-l if ll else l), (-m if mm else m), (-r if rr else r), (o if out else -o)])
clauses += [[-v(T, 1)], [v(T, 2)], [v(T, 3)], [v(T, 4)]]
if W0 is not None:
    clauses += [[-v(0, i)] for i in range(W0 + 1, width(0) + 1)]
tag = f"{K}" if W0 is None else f"{K}_w{W0}"
cnf_path = f"/tmp/sat_block{tag}.cnf"
with open(cnf_path, "w") as f:
    f.write(f"p cnf {nv} {len(clauses)}\n")
    for c in clauses:
        f.write(" ".join(map(str, c)) + " 0\n")
t0 = time.time()
with Cadical153(bootstrap_with=clauses) as s:
    res = s.solve()
    model = s.get_model() if res else None
dt = time.time() - t0
log = [f"block {K}{' width<='+str(W0) if W0 else ''} (time {T}), variables {nv}, clauses {len(clauses)}, solver CaDiCaL 1.5.3 via pysat, {dt:.1f} s",
       "RESULT: " + ("SAT" if res else "UNSAT")]
if res:
    row0 = [1 if model[var[(0, i)] - 1] > 0 else 0 for i in range(1, width(0) + 1)]
    last = max([i for i, x in enumerate(row0, 1) if x] or [0])
    log.append(f"model row 0 (finite seed, width {last}): {''.join(map(str, row0[:last]))}")
    # independent replay of the model's seed
    row = row0[:last] + [0] * (T + 8)
    for t in range(T):
        bb = drive[t % 4]
        row = [(bb if i == 0 else row[i - 1]) ^ (row[i] | row[i + 1]) for i in range(len(row) - 1)]
    log.append(f"replay: cells 1..4 at time {T} = {''.join(map(str, row[:4]))} (event iff 0111)")
with open(f"/tmp/sat_block{tag}.log", "w") as f:
    f.write("\n".join(log) + "\n")
print("\n".join(log))
