"""Tight words of the charge inequality (12): run_c(W) close to #2(W) (+[22 in W] for c=2, +3 for c=3), hard-core W."""
import sys
sys.path.insert(0, "experiments/rule30/p1-period2-invariant")
import seam_history_inheritance as shi
from psi_kernel import Endpoint
def s(t): return "".join(map(str, t))
def words(n):
    out = []
    def rec(w):
        if len(w) == n: out.append(tuple(w)); return
        for x in (1, 2):
            if x == 1 and w and w[-1] == 1: continue
            rec(w + [x])
    rec([]); return out
for n in range(8, 21):
    tight = {2: [], 3: []}
    maxrun = {2: 0, 3: 0}
    for W in words(n):
        e = Endpoint()
        for x in W: e.append(x)
        n2 = W.count(2); has22 = "22" in s(W)
        for c in (2, 3):
            r, forced = shi.run(e, W, n, c, "wide", n + 4)
            maxrun[c] = max(maxrun[c], r)
            bound = n2 + (has22 if c == 2 else 3)
            if bound - r <= (0 if c == 2 else 2):
                tight[c].append((bound - r, s(W), r, n2, s(forced)))
    print(f"n={n} D=({maxrun[2]},{maxrun[3]}) tight c=2 (slack<=0): {len(tight[2])}  c=3 (slack<=2): {len(tight[3])}")
    for c in (2, 3):
        for row in sorted(tight[c])[:6]:
            print(f"   c={c} slack={row[0]} W={row[1]} run={row[2]} #2={row[3]} forced={row[4]}")
