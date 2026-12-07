"""All lower lengths q <= Lmax at which a C'-failing twisted closed walk of two_scale_general.py exists, from the hit
starts dumped by two_scale.c (hits_R_Rp.txt).  Upper period P = 4q; only q a power of two is realisable.
Usage: python two_scale_lengths.py R Rp Lmax"""
import sys
R = int(sys.argv[1]); Rp = int(sys.argv[2]); Lmax = int(sys.argv[3])
sys.argv = [sys.argv[0], str(R), str(Rp)]
sys.path.insert(0, '.')
import two_scale_general as TS
enc, dec, target = TS.enc, TS.dec, TS.target
starts = [tuple(map(int, line.split())) for line in open(f"hits_{R}_{Rp}.txt")]
lengths = set(); cache = {}
def succs(n):
    if n not in cache: cache[n] = TS.succs(n)
    return cache[n]
for (a, b, c, d, L) in starts:
    s0 = enc(TS.cidx[(a, b)], TS.cidx[(c, d)], L, 0)
    goal = enc(TS.cidx[(c, d)], TS.cidx[(a, b)], L ^ 2, target)
    layer = {s0}
    for q in range(1, Lmax + 1):
        layer = {m for n in layer for m in succs(n)}
        if goal in layer: lengths.add(q)
        if not layer: break
ls = sorted(lengths)
print(f"R={R} Rp={Rp}: failing-walk lower lengths q <= {Lmax}: {ls[:40]}{' ...' if len(ls) > 40 else ''}; powers of two among them: {[q for q in ls if q & (q-1) == 0]}")
