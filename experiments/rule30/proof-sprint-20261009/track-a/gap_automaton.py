"""C' at run position R, for every period at once, as a cycle search.

Run at period P = 2h from level j (tau d_j = NOT d_j).  Track coordinates on Z/h: mu (row where d_j = 0), nu (row where
d_j = 1); mu_j = 0, nu_j = 1; d_(j-1) = d_(j-2) = 0 off the toggle set T of d_j, and at t in T the tracks are swapped.
State = the two columns (mu_(j+1..j+R), nu_(j+1..j+R)) at a position.  A step is a non-T position (advance both tracks
with background 0) or a T position with bit beta = d_(j-1)(t) (advance with background beta at level j+1, then swap).
Constraints on a closed walk of length h: |T| odd; |{beta = 1}| even (no doubling at j+1); a beta = 0 T-point is
followed by a T-point with beta = 1 (from d_(j-2) <= Delta d_(j-1)); |Z_i| even for i = j+1..j+R-1 (no doubling at
j+2..j+R); walk length even.  C' FAILS at position R iff at every position the two tracks agree on whether level
(j+R-1, j+R) is frozen.  The search looks for a closed walk all of whose positions satisfy the failure condition and
whose accumulated parities match; none means C' holds at run position R for every h (even h suffices; h is a power of 2).
Usage: uv run --no-project python gap_automaton.py R
"""
import sys
from collections import deque
R = int(sys.argv[1])
MASK = (1 << R) - 1

def advance(col, base, bg):
    """col: R bits, bit i-1 = level j+i (i=1..R); base = value at level j (0 for mu, 1 for nu); bg = level j-1 value."""
    new = 0
    prev2, prev1 = bg, base           # levels j-1, j
    for i in range(R):
        cur = (col >> i) & 1
        nxt = cur ^ (prev1 | prev2)
        new |= nxt << i
        prev2, prev1 = prev1, cur
    return new

def frozen(col, base, lvl):
    """is level j+lvl frozen with level j+lvl-1 (lvl=1..R)?  level j+0 = base."""
    a = (col >> (lvl - 1)) & 1
    b = base if lvl == 1 else (col >> (lvl - 2)) & 1
    return int(a == 0 and b == 0)

def failure_ok(mu, nu):
    return frozen(mu, 0, R) == frozen(nu, 1, R)

def freeze_par(mu, nu):
    """parity vector of freeze contributions at levels j+1..j+R-1 (bit i-1 for level j+i)."""
    v = 0
    for i in range(1, R):
        v |= (frozen(mu, 0, i) ^ frozen(nu, 1, i)) << (i - 1)
    return v

# state: (mu, nu, flag) ; parity: (len&1, swaps&1, beta1&1, freeze parities R-1 bits)
NP = 3 + (R - 1)
target = 0b010  # len even(0), swaps odd(1), beta1 even(0) -> bits: len=bit0, swaps=bit1, beta1=bit2
def steps(mu, nu, flag):
    """yield (mu', nu', flag', parity delta) for every allowed step from a position whose columns are (mu,nu)."""
    fp = freeze_par(mu, nu) << 3
    if flag == 0:
        yield advance(mu, 0, 0), advance(nu, 1, 0), 0, 1 | fp
    for beta in (0, 1):
        if flag == 1 and beta == 0: continue
        am, an = advance(mu, 0, beta), advance(nu, 1, beta)
        yield an, am, (1 if beta == 0 else 0), 1 | 2 | (4 if beta else 0) | fp

found = None
cols = [(mu, nu) for mu in range(1 << R) for nu in range(1 << R) if failure_ok(mu, nu)]
print(f"R={R}: {len(cols)} of {1 << (2*R)} column pairs satisfy the pointwise failure condition")
for (mu0, nu0) in cols:
    start = (mu0, nu0, 0, 0)
    seen = {start}; q = deque([start])
    while q and found is None:
        mu, nu, flag, par = q.popleft()
        for mu2, nu2, flag2, dp in steps(mu, nu, flag):
            if not failure_ok(mu2, nu2): continue
            par2 = par ^ dp
            st = (mu2, nu2, flag2, par2)
            if (mu2, nu2, flag2) == (mu0, nu0, 0) and par2 == target:
                found = (mu0, nu0); break
            if st not in seen:
                seen.add(st); q.append(st)
    if found: break
print("C' FAILURE WITNESS (start columns):" if found else "no closed walk: C' holds at run position", found if found else R, "for every period")
