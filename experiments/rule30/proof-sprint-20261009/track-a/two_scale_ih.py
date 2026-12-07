"""Exact two-scale cells (two_scale_general.py) with the inductive hypothesis added: e'_i = a'_i + b'_i (the
half-shift difference of lower level i = j'+1..j'+Rp on Z/q) must be nonconstant over the lap, i.e. C' at every
level of the preceding run.  Two monotone flag bits per lower level.  BFS over (node, flags) from every start of
hits_R_Rp.txt (the complete list of starts admitting a failing walk without the IH); a start survives iff the
twisted goal is reachable with all flags set.  Also reports, per start, the shortest surviving walk length.
Usage: python two_scale_ih.py R Rp [maxlen]"""
import sys
R = int(sys.argv[1]); Rp = int(sys.argv[2]); MAXLEN = int(sys.argv[3]) if len(sys.argv) > 3 else 200
sys.argv = [sys.argv[0], str(R), str(Rp)]
sys.path.insert(0, '.')
import two_scale_general as TS
enc, dec, target = TS.enc, TS.dec, TS.target
ALLF = (1 << (2 * Rp)) - 1
def flags_of(node):
    u1, u2, acol, bcol, rho, fl, par = dec(node)
    f = 0
    for i in range(Rp):
        e = ((acol >> i) & 1) ^ ((bcol >> i) & 1)
        f |= 1 << (2 * i + e)
    return f
cache = {}
def succs(n):
    if n not in cache: cache[n] = TS.succs(n)
    return cache[n]
starts = [tuple(map(int, line.split())) for line in open(f"hits_{R}_{Rp}.txt")]
alive = []; lengths = {}
for (a, b, c, d, L) in starts:
    s0 = enc(TS.cidx[(a, b)], TS.cidx[(c, d)], L, 0)
    goal = enc(TS.cidx[(c, d)], TS.cidx[(a, b)], L ^ 2, target)
    st0 = (s0, flags_of(s0)); seen = {st0}; frontier = [st0]; hit = None
    for depth in range(1, MAXLEN + 1):
        nxt = []
        for (n, f) in frontier:
            for w in succs(n):
                st = (w, f | flags_of(w))
                if st not in seen:
                    seen.add(st); nxt.append(st)
                    if w == goal and st[1] == ALLF and hit is None: hit = depth
        frontier = nxt
        if not frontier: break
    if hit: alive.append((a, b, c, d, L)); lengths[(a, b, c, d, L)] = hit
print(f"R={R} Rp={Rp} with IH (e' nonconstant at lower levels j'+1..j'+{Rp}): {len(alive)} of {len(starts)} starts survive (maxlen {MAXLEN})")
for s in alive: print("  surviving start", s, "shortest length", lengths[s])
