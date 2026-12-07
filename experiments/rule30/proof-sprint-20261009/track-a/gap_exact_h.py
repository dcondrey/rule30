"""Exact-length version of gap_automaton: closed failing walks of length exactly h (h a power of two), run position R.
Layered BFS over (mu, nu, flag, parity) up to depth h; a hit is returning to the start columns with flag 0 and the
target parity at depth exactly h.  Usage: python gap_exact_h.py R hmax"""
import sys
sys.path.insert(0, '.')
import gap_automaton as G
R = G.R; hmax = int(sys.argv[2])
cols = [(mu, nu) for mu in range(1 << R) for nu in range(1 << R) if G.failure_ok(mu, nu)]
succ_cache = {}
def succs(mu, nu, flag):
    k = (mu, nu, flag)
    if k not in succ_cache:
        succ_cache[k] = [(m2, n2, f2, dp) for (m2, n2, f2, dp) in G.steps(mu, nu, flag) if G.failure_ok(m2, n2)]
    return succ_cache[k]
h = 2
while h <= hmax:
    hits = []
    for (mu0, nu0) in cols:
        layer = {(mu0, nu0, 0, 0)}
        for depth in range(1, h + 1):
            nxt = set()
            for (mu, nu, flag, par) in layer:
                for m2, n2, f2, dp in succs(mu, nu, flag):
                    nxt.add((m2, n2, f2, par ^ dp))
            layer = nxt
            if not layer: break
        if (mu0, nu0, 0, G.target) in layer: hits.append((mu0, nu0))
    print(f"R={R} h={h}: failing closed walks of length exactly h: {'YES ' + str(hits[:3]) if hits else 'none'}", flush=True)
    h <<= 1
