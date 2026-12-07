"""Explicit charge rules: is the (j+1)-th 2 from the END (R1) or from the START (R2) of W always in D_j?"""
import sys
sys.path.insert(0, "experiments/rule30/p1-period2-invariant")
import seam_history_inheritance as shi
from psi_kernel import Endpoint
from collections import Counter
def s(t): return "".join(map(str, t))
def words(n):
    out = []
    def rec(w):
        if len(w) == n: out.append(tuple(w)); return
        for x in (1, 2):
            if x == 1 and w and w[-1] == 1: continue
            rec(w + [x])
    rec([]); return out
def endpoint(seq):
    e = Endpoint()
    for x in seq: e.append(x)
    return e
def cut(Wp, Q, j, n):
    return endpoint(tuple(Wp) + tuple(Q[:j])).peek(Q[j])[1][n]
NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 15
for n in range(8, NMAX + 1):
    stats = {c: Counter() for c in (2, 3)}
    ex = {}
    for W in words(n):
        e = endpoint(W)
        twos_r = [i for i in range(n - 1, -1, -1) if W[i] == 2]   # from the end
        twos_l = [i for i in range(n) if W[i] == 2]
        for c in (2, 3):
            r, Q = shi.run(e, W, n, c, "wide", n + 4)
            for j in range(r):
                D = {i for i in range(n) if cut(W[:i] + (3 - W[i],) + W[i + 1:], Q, j, n) != c}
                stats[c]["steps"] += 1
                # R1: (j+1)-th 2 from the end; R1k: any of the 2s from the end at ranks j+1..j+1+k
                for k in (0, 1, 2, 3):
                    ok = any((j + t) < len(twos_r) and twos_r[j + t] in D for t in range(0, k + 1))
                    stats[c][f"R1 window {k}"] += ok
                okL = j < len(twos_l) and twos_l[j] in D
                stats[c]["R2 exact"] += okL
                stats[c]["last symbol in D"] += (n - 1) in D
                stats[c]["min D"] = min(stats[c].get("min D", 99), min(D))
                if not any((j + t) < len(twos_r) and twos_r[j + t] in D for t in range(0, 4)) and c not in ex:
                    ex[c] = (s(W), j, sorted(D), twos_r)
    for c in (2, 3):
        st = stats[c]; T = st["steps"]
        print(f"n={n} c={c} steps={T}: R1 exact {st['R1 window 0']/T:.3f}, R1 within 1 {st['R1 window 1']/T:.3f}, within 2 {st['R1 window 2']/T:.3f}, within 3 {st['R1 window 3']/T:.3f} | R2 exact {st['R2 exact']/T:.3f} | last symbol in D {st['last symbol in D']/T:.3f} | min position in any D {st['min D']}")
        if c in ex: print("   R1-window-3 failure:", ex[c])
