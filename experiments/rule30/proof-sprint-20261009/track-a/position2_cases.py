"""Case check for the hand proof of C' at position 2.  Case N (mu_(j+1) non-constant): no parity constraint at all,
T0 -> T1 only, require both mu = 0 and mu = 1 somewhere.  Case Z (mu_(j+1) == 0): require mu = 0 throughout,
with |T| odd, |T1| even, T0 -> T1 (freeze parity automatic).  Case O (mu == 1) is section 2."""
import sys
sys.argv = [sys.argv[0], '2']; sys.path.insert(0, '.')
import gap_automaton as G
cols = [(mu, nu) for mu in range(4) for nu in range(4) if G.failure_ok(mu, nu)]
def search(case):
    for (mu0, nu0) in cols:
        if case == 'Z' and (mu0 & 1): continue
        f0 = (int((mu0 & 1) == 0), int((mu0 & 1) == 1))
        start = (mu0, nu0, 0, f0, 0); seen = {start}; q = [start]
        while q:
            mu, nu, flag, fl, par = q.pop(0)
            for mu2, nu2, flag2, dp in G.steps(mu, nu, flag):
                if not G.failure_ok(mu2, nu2): continue
                if case == 'Z' and (mu2 & 1): continue
                fl2 = (fl[0] | int((mu2 & 1) == 0), fl[1] | int((mu2 & 1) == 1)); par2 = par ^ (dp & 7)
                if (mu2, nu2, flag2) == (mu0, nu0, 0):
                    if case == 'N' and fl2 == (1, 1): return (mu0, nu0)
                    if case == 'Z' and (par2 & 6) == 2: return (mu0, nu0)   # swaps odd, T1 even
                st = (mu2, nu2, flag2, fl2, par2)
                if st not in seen: seen.add(st); q.append(st)
    return None
print("case N (mu non-constant, no parities):", search('N') or "no closed walk")
print("case Z (mu == 0, |T| odd, |T1| even):", search('Z') or "no closed walk")
