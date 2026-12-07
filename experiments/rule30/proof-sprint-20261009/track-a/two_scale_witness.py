"""Exact-length witnesses for two_scale_general.py: twisted closed walks of lower length exactly q (q a power of two,
i.e. upper period P = 4q) through failure_ok states, by layered BFS from every start.  Prints, per q, whether a
C'-failing walk exists and one lowest gap word.  Usage: python two_scale_witness.py R Rp qmax"""
import sys
R = int(sys.argv[1]); Rp = int(sys.argv[2]); qmax = int(sys.argv[3])
sys.argv = [sys.argv[0], str(R), str(Rp)]
sys.path.insert(0, '.')
import two_scale_general as TS
enc, dec, NC, NL, target = TS.enc, TS.dec, TS.NC, TS.NL, TS.target
cache = {}
def succs(n):
    if n not in cache: cache[n] = TS.succs(n)
    return cache[n]
q = 2
while q <= qmax:
    hit = None
    starts = [enc(TS.cidx[(a, b)], TS.cidx[(c, d)], L, 0) for (a, b, c, d, L) in
              (tuple(map(int, line.split())) for line in open(f"hits_{R}_{Rp}.txt"))]
    for s0 in starts:
        u1, u2, acol, bcol, rho, fl, par = dec(s0)
        goal = enc(u2, u1, TS.encL(acol, bcol, rho ^ 1, fl), target)
        layer = {s0: None}; layers = [layer]
        for d in range(q):
            nxt = {}
            for n in layer:
                for m in succs(n):
                    if m not in nxt: nxt[m] = n
            layer = nxt; layers.append(layer)
            if not layer: break
        if goal in layers[-1] and len(layers) == q + 1:
            path = [goal]
            for d in range(q, 0, -1): path.append(layers[d][path[-1]])
            path.reverse()
            word = []
            for a, b in zip(path, path[1:]):
                pa, pb = dec(a)[6], dec(b)[6]; dp = pa ^ pb
                lt = (dp >> TS.B_LT) & 1; lt1 = (dp >> TS.B_LT1) & 1
                word.append('T1' if lt1 else ('T0' if lt else '.'))
            hit = (dec(s0)[:6], word); break
    print(f"R={R} Rp={Rp} q={q} (P={4*q}): " + (f"FAILING WALK, start {hit[0]}, lowest gap word {' '.join(hit[1])}" if hit else "none"), flush=True)
    q <<= 1
