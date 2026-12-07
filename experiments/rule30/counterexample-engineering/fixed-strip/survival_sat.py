"""Best death time of the monitored left evolution (census.c semantics) by incremental SAT, for N beyond the census.
Row L on [-N,-1] with y(-N)=1, zero left of -N, evolved under Rule 30 with x^t(0) = t mod 2.
Death time D is the least t at which the constraint set fails for every row, where the constraints at time t are
  pin   x^t(-1) = 1 at odd t;  A4: e = x^t(-1) at even t extends the sequence of earlier e avoiding 00 and 11111;
  mode 'pin' keeps only the pin, 'no00' the pin and 00, 'A4' the pin and both.
Usage: survival_sat.py MODE N0 N1 [TCAP]   (prints one line per N: best death time D, a witness row)"""
import sys, time
from pysat.solvers import Cadical153

def best_death(N, mode, tcap=400):
    s = Cadical153(); nv = [0]
    def new():
        nv[0] += 1; return nv[0]
    T0 = new(); s.add_clause([-T0])          # constant false
    X = {}                                  # (t, i) -> literal, i in [-N-t, -1]
    def cell(t, i):
        if i == 0: return -T0 if t & 1 else T0   # centre: true iff t odd
        if i < -N - t: return T0
        return X[(t, i)]
    for i in range(-N, 0): X[(0, i)] = new()
    s.add_clause([X[(0, -N)]])
    es = []                                 # literals of e at even times
    D = 0
    while D < tcap:
        t = D
        # constraint at time t on layer t
        if t & 1: s.add_clause([cell(t, -1)])
        else:
            e = cell(t, -1); es.append(e)
            if mode in ("no00", "A4") and len(es) >= 2: s.add_clause([es[-2], e])
            if mode == "A4" and len(es) >= 5: s.add_clause([-l for l in es[-5:]])
            if mode in ("no00", "A4") and len(es) == 1: pass
        if not s.solve():
            return t, None
        model = set(l for l in s.get_model() if l > 0)
        row = "".join("1" if X[(0, i)] in model else "0" for i in range(-N, 0))
        # next layer t+1
        for i in range(-N - t - 1, 0):
            a, b, c = cell(t, i - 1), cell(t, i), cell(t, i + 1)
            o = new(); s.add_clause([-b, o]); s.add_clause([-c, o]); s.add_clause([b, c, -o])      # o = b OR c
            y = new(); X[(t + 1, i)] = y
            s.add_clause([-y, a, o]); s.add_clause([-y, -a, -o]); s.add_clause([y, -a, o]); s.add_clause([y, a, -o])  # y = a XOR o
        D += 1
        last = row
    return D, last

if __name__ == "__main__":
    mode, n0, n1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); tcap = int(sys.argv[4]) if len(sys.argv) > 4 else 400
    for N in range(n0, n1 + 1):
        t0 = time.time(); D, row = best_death(N, mode, tcap)
        print(f"N={N} mode={mode} best_death={D} {'cap' if row and D>=tcap else ''} {time.time()-t0:.1f}s", flush=True)
