"""gap_automaton with one extra regularity: at most D consecutive non-swap positions (the light-cone bound on
stretches where d_(j-1) = d_(j-2) = 0).  Usage: python gap_automaton_stretch.py R D"""
import sys
sys.path.insert(0, '.')
from collections import deque
import gap_automaton as G
R = G.R; D = int(sys.argv[2])
cols = [(mu, nu) for mu in range(1 << R) for nu in range(1 << R) if G.failure_ok(mu, nu)]
found = None
for (mu0, nu0) in cols:
    for run0 in range(D + 1):
        start = (mu0, nu0, 0, 0, run0)
        seen = {start}; q = deque([start])
        while q and found is None:
            mu, nu, flag, par, run = q.popleft()
            for mu2, nu2, flag2, dp in G.steps(mu, nu, flag):
                if not G.failure_ok(mu2, nu2): continue
                swap = (dp >> 1) & 1
                run2 = 0 if swap else run + 1
                if run2 > D: continue
                st = (mu2, nu2, flag2, par ^ dp, run2)
                if (mu2, nu2, flag2, run2) == (mu0, nu0, 0, run0) and (par ^ dp) == G.target:
                    found = (mu0, nu0, run0); break
                if st not in seen: seen.add(st); q.append(st)
            # note: cyclic consistency of the dot-run counter is enforced by returning to the same run0
        if found: break
    if found: break
print(f"R={R} D={D}: {'FAILING WALK EXISTS' if found else 'no failing walk: C holds at this position for every period given stretches <= D'}")
