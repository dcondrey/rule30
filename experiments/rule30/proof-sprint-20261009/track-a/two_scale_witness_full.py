"""Exact-length (3,1)-style witness with the full lower data: lowest gap word, rho', lower columns, upper letters and
columns at every lower position.  Usage: python two_scale_witness_full.py R Rp q"""
import sys
R = int(sys.argv[1]); Rp = int(sys.argv[2]); q = int(sys.argv[3])
sys.argv = [sys.argv[0], str(R), str(Rp)]
sys.path.insert(0, '.')
import two_scale_general as TS
enc, dec, target, G = TS.enc, TS.dec, TS.target, TS.G
cache = {}
def succs(n):
    if n not in cache: cache[n] = TS.succs(n)
    return cache[n]
starts = [tuple(map(int, line.split())) for line in open(f"hits_{R}_{Rp}.txt")]
shown = 0
for (a, b, c, d, L) in starts:
    s0 = enc(TS.cidx[(a, b)], TS.cidx[(c, d)], L, 0)
    u1, u2, acol, bcol, rho, fl, par = dec(s0)
    goal = enc(u2, u1, TS.encL(acol, bcol, rho ^ 1, fl), target)
    layer = {s0: None}; layers = [layer]
    for dd in range(q):
        nxt = {}
        for n in layer:
            for m in succs(n):
                if m not in nxt: nxt[m] = n
        layer = nxt; layers.append(layer)
        if not layer: break
    if len(layers) == q + 1 and goal in layers[-1]:
        path = [goal]
        for dd in range(q, 0, -1): path.append(layers[dd][path[-1]])
        path.reverse()
        print(f"R={R} Rp={Rp} q={q} (P={4*q}) witness from start {(a,b,c,d,L)}")
        print("t'  G_q  | a'col b'col rho' fl | letters lap1 lap2 | U1=(mu,nu) U2=(mu,nu) | frozen(R): mu1 nu1 mu2 nu2")
        gw = []
        for t, (s, s2) in enumerate(zip(path, path[1:])):
            u1, u2, acol, bcol, rho, fl, par = dec(s); pa2 = dec(s2)[6]; dp = par ^ pa2
            lt = (dp >> TS.B_LT) & 1; lt1 = (dp >> TS.B_LT1) & 1
            ell = 'T1' if lt1 else ('T0' if lt else '.'); gw.append(ell)
            la = TS.lower_letter(acol, 0); lb = TS.lower_letter(bcol, 1)
            l1 = la if rho == 0 else lb; l2 = la if rho == 1 else lb
            m1, n1 = TS.cols[u1]; m2, n2 = TS.cols[u2]
            print(f"{t:2d}  {ell:2s}   | {acol:0{Rp}b}    {bcol:0{Rp}b}    {rho}    {fl} |   {l1:2s}   {l2:2s}    | ({m1:0{R}b},{n1:0{R}b}) ({m2:0{R}b},{n2:0{R}b}) | {G.frozen(m1,0,R)} {G.frozen(n1,1,R)} {G.frozen(m2,0,R)} {G.frozen(n2,1,R)}")
        print("lowest gap word G_q:", ' '.join(gw))
        shown += 1
        if shown >= 2: break
