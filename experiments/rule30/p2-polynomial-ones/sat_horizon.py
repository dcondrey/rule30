"""SAT replay of the sharp zero-centre horizon (thm:horizon) beyond exhaustive widths.

For radius w: is there a nonzero row supported in [-w, w] with x_0 = 0 and centre 0 at
times 0..H?  thm:horizon predicts SAT at H = 2*ceil(w/2) and UNSAT at H + 1.
Validation of a proved theorem, not discovery.
"""
import sys

from pysat.solvers import Cadical153


def solve(w, H):
    top = [0]

    def new():
        top[0] += 1
        return top[0]

    clauses = []
    # cell (t, i) is needed when |i| <= H - t; it is zero when |i| > w + t
    var = {}
    for i in range(-w, w + 1):
        var[(0, i)] = new()

    def cell(t, i):
        if abs(i) > w + t:
            return None  # constant 0
        return var[(t, i)]

    for t in range(1, H + 1):
        for i in range(-(H - t), H - t + 1):
            if abs(i) > w + t:
                continue
            y = new()
            var[(t, i)] = y
            a, b, c = cell(t - 1, i - 1), cell(t - 1, i), cell(t - 1, i + 1)
            # y = a XOR (b OR c); enumerate assignments of the non-constant inputs
            ins = [v for v in (a, b, c) if v is not None]
            for bits in range(1 << len(ins)):
                val = {}
                for k, v in enumerate(ins):
                    val[v] = (bits >> k) & 1
                av = val.get(a, 0) if a is not None else 0
                bv = val.get(b, 0) if b is not None else 0
                cv = val.get(c, 0) if c is not None else 0
                out = av ^ (bv | cv)
                cl = [(-v if val[v] else v) for v in ins]
                cl.append(y if out else -y)
                clauses.append(cl)
    for t in range(0, H + 1):
        clauses.append([-var[(t, 0)]])
    clauses.append([var[(0, i)] for i in range(-w, w + 1) if i != 0])  # nonzero
    with Cadical153(bootstrap_with=clauses) as s:
        return s.solve()


if __name__ == "__main__":
    lo, hi = int(sys.argv[1]), int(sys.argv[2])
    for w in range(lo, hi + 1):
        H = 2 * ((w + 1) // 2)
        a, b = solve(w, H), solve(w, H + 1)
        ok = a and not b
        print(f"w={w} H={H}: SAT(H)={a} SAT(H+1)={b} {'matches thm:horizon' if ok else 'MISMATCH'}", flush=True)
