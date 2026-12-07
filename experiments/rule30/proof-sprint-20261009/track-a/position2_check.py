"""Mechanical check of the hand proof of C' at run position 2 (LEMMA_M_NOTES.md section 8): a closed walk of the
single-scale gap automaton at R = 2 through pointwise-failing states, with T0 -> T1 and at least one position with
mu_(j+1) = 0, does not exist -- with EVERY parity constraint dropped (|T| odd, |T1| even, freeze parity).
Also reports the walks that exist when the mu != 1 requirement is dropped (these are the mu == 1 walks excluded by
section 2).  State: (mu, nu, flag, seen_mu0)."""
import sys
sys.argv = [sys.argv[0], '2']
sys.path.insert(0, '.')
import gap_automaton as G
R = 2
cols = [(mu, nu) for mu in range(4) for nu in range(4) if G.failure_ok(mu, nu)]
def closed_walk_exists(require_mu0):
    for (mu0, nu0) in cols:
        start = (mu0, nu0, 0, int((mu0 & 1) == 0)); seen = {start}; q = [start]
        while q:
            mu, nu, flag, s0 = q.pop(0)
            for mu2, nu2, flag2, dp in G.steps(mu, nu, flag):
                if not G.failure_ok(mu2, nu2): continue
                s2 = s0 | int((mu2 & 1) == 0)
                if (mu2, nu2, flag2) == (mu0, nu0, 0) and (s2 or not require_mu0): return (mu0, nu0)
                st = (mu2, nu2, flag2, s2)
                if st not in seen: seen.add(st); q.append(st)
    return None
print("position 2, no parities, T0->T1 only, require some mu_(j+1)=0:", closed_walk_exists(True) or "no closed walk")
print("position 2, no parities, T0->T1 only, mu==1 allowed:", closed_walk_exists(False) or "no closed walk")
