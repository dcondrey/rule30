"""Transient and eventual period of the edge diagonals of the lone seed.

Left-edge diagonal j at time t is x_{-t+j}(t) (born at the centre at time j with value c(j)); it obeys
e_j(t) = e_{j-2}(t-1) XOR (e_{j-1}(t-1) OR e_j(t-1)), a one-bit automaton driven by the two diagonals nearer
the edge, so by induction every e_j is eventually periodic: if e_{j-1} is not eventually zero the per-period map
is constant and the period of e_j divides the input period; if e_{j-1} is eventually zero, e_j is a running parity
of e_{j-2} and its period may double. Right-edge diagonal j is x_{t-j}(t), always a running parity
d_j(t) = d_j(t-1) XOR (d_{j-1}(t-1) OR d_{j-2}(t-1)). Reports (j, transient, period) for both sides within the
horizon N; a period is accepted only when the periodic tail covers at least max(3 periods, `tailmin`) steps, and
'-' means no period <= pmax was found with such a tail (not periodic within the horizon, or period above pmax).
Usage: edge_diagonals.py N J pmax tailmin"""
import sys
N, J, pmax, tailmin = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
R = 1 << N; rows = []
for t in range(N + 1):
    rows.append(R); R = (R << 1) ^ (R | (R >> 1))
def cell(t, p): return (rows[t] >> (N + p)) & 1
def tp(seq):
    L = len(seq)
    for p in range(1, pmax + 1):
        last = -1
        for n in range(L - p - 1, -1, -1):
            if seq[n] != seq[n + p]: last = n; break
        if L - (last + 1) >= max(3 * p, tailmin): return last + 1, p
    return None, None
for side, f in (("left", lambda t, j: cell(t, -t + j)), ("right", lambda t, j: cell(t, t - j))):
    print(f"{side}-edge diagonals, horizon {N}, pmax {pmax}, tail >= {tailmin}:  j:transient/period")
    out = []
    for j in range(0, J + 1):
        seq = [f(t, j) for t in range(j, N + 1)]
        tau, p = tp(seq)
        out.append(f"{j}:{tau}/{p}" if p else f"{j}:-")
    print("  " + "  ".join(out), flush=True)
