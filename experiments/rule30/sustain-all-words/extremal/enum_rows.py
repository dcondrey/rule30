"""Enumerate all extremal rows. Usage: enum.py WMAX OUT [periods...]"""
import sys, os, json, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "finite-row-sustain"))
from sustain_sat import Sustain, brute_T
from concurrent.futures import ProcessPoolExecutor
CAP = 20000
def words(maxp):
    out = []
    for p in range(2, maxp + 1):
        for n in range(2 ** p):
            w = format(n, f"0{p}b")
            if w != min(w[i:] + w[:i] for i in range(p)): continue
            if any(p % d == 0 and w == w[:d] * (p // d) for d in range(1, p)): continue
            out.append(w)
    return out
def case(job):
    word, phase, W = job
    enc = Sustain(30, W)
    T = -1
    while enc.sat(word, phase, T + 1): T += 1
    # T is the last SAT depth (T = -1 only if even t=0 fails, impossible)
    enc.ensure(T)
    rows = []
    rowvars = [enc.var[(0, x)] for x in range(-W, W + 1)]
    ass = enc.assumptions(word, phase, T)
    while len(rows) < CAP and enc.s.solve(assumptions=ass):
        m = set(v for v in enc.s.get_model() if v > 0)
        bits = [1 if v in m else 0 for v in rowvars]
        rows.append("".join(map(str, bits)))
        enc.s.add_clause([(-v if b else v) for v, b in zip(rowvars, bits)])
    enc.delete()
    return dict(word=word, phase=phase, W=W, T=T, n=len(rows), capped=len(rows) >= CAP, rows=rows)
if __name__ == "__main__":
    WMAX, out = int(sys.argv[1]), sys.argv[2]
    maxp = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    jobs = [(w, f, W) for w in words(maxp) for f in range(len(w)) for W in range(0, WMAX + 1)]
    # control: W <= 3 against brute force
    with ProcessPoolExecutor(8) as ex, open(out, "w") as fh:
        for r in ex.map(case, jobs, chunksize=4):
            fh.write(json.dumps(r) + "\n")
    print("done", len(jobs))
