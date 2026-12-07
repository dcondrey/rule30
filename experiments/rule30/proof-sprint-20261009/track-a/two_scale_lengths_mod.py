"""Rigorous version of two_scale_lengths.py: BFS over (node, length mod 2^m) from every hit start of hits_R_Rp.txt
(the complete list of starts admitting a failing twisted closed walk, from two_scale.c).  If (goal, 0) is unreachable
from every start, no C'-failing walk has lower length divisible by 2^m, hence none at any q = 2^k with k >= m: C' holds
at upper run position R for every period P = 4q >= 2^(m+2) when the preceding run has length exactly Rp.
Usage: python two_scale_lengths_mod.py R Rp m"""
import sys
R = int(sys.argv[1]); Rp = int(sys.argv[2]); m = int(sys.argv[3]); MOD = 1 << m
sys.argv = [sys.argv[0], str(R), str(Rp)]
sys.path.insert(0, '.')
import two_scale_general as TS
enc, target = TS.enc, TS.target
starts = [tuple(map(int, line.split())) for line in open(f"hits_{R}_{Rp}.txt")]
cache = {}
def succs(n):
    if n not in cache: cache[n] = TS.succs(n)
    return cache[n]
reach = 0; visited_total = 0
for (a, b, c, d, L) in starts:
    s0 = enc(TS.cidx[(a, b)], TS.cidx[(c, d)], L, 0)
    goal = enc(TS.cidx[(c, d)], TS.cidx[(a, b)], L ^ 2, target)
    seen = {(s0, 0)}; frontier = [(s0, 0)]
    while frontier:
        nxt = []
        for (n, k) in frontier:
            for w in succs(n):
                st = (w, (k + 1) % MOD)
                if st not in seen: seen.add(st); nxt.append(st)
        frontier = nxt
    visited_total += len(seen)
    if (goal, 0) in seen: reach += 1
print(f"R={R} Rp={Rp} mod 2^{m}: starts {len(starts)}, lifted states visited {visited_total}, starts reaching the goal at length = 0 mod {MOD}: {reach}" +
      ("" if reach else f"  => no failing walk of lower length divisible by {MOD}: C' holds at position {R} for every period P >= {4*MOD} after a run of length {Rp}"))
