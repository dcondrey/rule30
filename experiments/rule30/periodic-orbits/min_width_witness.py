"""Narrowest finite right seed with x_1(T) = 1 at a zero time T of the drive 0111.

The cone of x_1(T) in RHP(R, c) is the cells x_i(t), 1 <= i <= T + 1 - t, so a CNF over
those cells (clauses from Rule 30's truth table, column 0 fixed to c) with x_1(T) = 1 is
satisfiable exactly when some infinite right row has x_1(T) = 1. Assuming x_i(0) = 0 for
i > w restricts to seeds of width w; the least such w is w*(T). Each witness is replayed by
direct simulation. Writes min_width_witness.json.
"""
import json, sys, time
from pysat.solvers import Cadical153

TT = {(l, c, r): l ^ (c | r) for l in (0, 1) for c in (0, 1) for r in (0, 1)}


def build(word, T):
    p = len(word)
    var, n = {}, [0]

    def v(t, i):
        if i == 0:
            return ("const", int(word[t % p]))
        if (t, i) not in var:
            n[0] += 1; var[(t, i)] = n[0]
        return ("var", var[(t, i)])

    s = Cadical153()
    for t in range(T):
        for i in range(1, T + 1 - t):
            ins = [v(t, i - 1), v(t, i), v(t, i + 1)]
            out = v(t + 1, i)[1]
            for (a, b, d), val in TT.items():
                cl, dead = [], False
                for (kind, x), bit in zip(ins, (a, b, d)):
                    if kind == "const":
                        if x != bit:
                            dead = True; break
                    else:
                        cl.append(-x if bit else x)
                if not dead:
                    s.add_clause(cl + [out if val else -out])
    return s, var


def simulate(word, row, T):
    p = len(word); cells = list(row) + [0] * (T + 2)
    for t in range(T):
        c = int(word[t % p])
        cells = [ (c if i == 0 else cells[i - 1]) ^ (cells[i] | (cells[i + 1] if i + 1 < len(cells) else 0))
                  for i in range(len(cells))]
    return cells[0]


if __name__ == "__main__":
    word = sys.argv[1]
    Ts = [int(x) for x in sys.argv[2].split(",")]
    out = []
    for T in Ts:
        assert word[T % len(word)] == "0"
        t0 = time.time()
        s, var = build(word, T)
        target = var[(T, 1)]
        wcap = int(sys.argv[3]) if len(sys.argv) > 3 else T + 1
        lo, hi = 0, min(wcap, T + 1)            # find least w with SAT, w <= wcap
        if not s.solve(assumptions=[target] + [-var[(0, i)] for i in range(hi + 1, T + 2)]):
            out.append(dict(T=T, w=None, wcap=hi)); print(T, "UNSAT for every width <=", hi, f"{time.time() - t0:.1f}s", flush=True)
            s.delete(); continue
        best = None
        while lo < hi:
            mid = (lo + hi) // 2
            assum = [target] + [-var[(0, i)] for i in range(mid + 1, T + 2)]
            if s.solve(assumptions=assum):
                hi = mid
                m = set(x for x in s.get_model() if x > 0)
                best = [1 if var[(0, i)] in m else 0 for i in range(1, mid + 1)]
            else:
                lo = mid + 1
        if best is None or len(best) != lo:
            assum = [target] + [-var[(0, i)] for i in range(lo + 1, T + 2)]
            assert s.solve(assumptions=assum)
            m = set(x for x in s.get_model() if x > 0)
            best = [1 if var[(0, i)] in m else 0 for i in range(1, lo + 1)]
        ok = simulate(word, best, T) == 1
        s.delete()
        out.append(dict(T=T, w=lo, seed="".join(map(str, best)), replay_ok=ok, seconds=round(time.time() - t0, 1)))
        print(T, "w*", lo, "replay", ok, f"{time.time() - t0:.1f}s", "".join(map(str, best)), flush=True)
    json.dump(out, open(f"min_width_witness_{word}.json", "w"), indent=1)
