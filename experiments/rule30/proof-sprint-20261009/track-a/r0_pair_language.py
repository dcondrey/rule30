"""Abstract R0 system on Z/h (h = 2q): gap word of two-lap type (y complementary under the quarter shift, z q-periodic,
T'0 -> T'1, |T'| odd), (mu, nu) tracks with mu_j = 0, nu_j = 1, mu_(j-1) = nu_(j-1) = y, mu_(j-2) = nu_(j-2) = z.
Enumerates every admissible lower word G of length q and every h-periodic solution level by level, and records the
projected pair word at levels (k-1, k): the cyclic word over Z/h with letters (gap letter, mu_(k-1), nu_(k-1), mu_k, nu_k).
Reports |L_k|, whether L_(k+1) is contained in M_k = union of L_(k') for k' <= k, and C' failures.
Usage: python r0_pair_language.py q RMAX [both]   (both: also admit |T'1| even)"""
import sys, itertools
from collections import defaultdict
q = int(sys.argv[1]); RMAX = int(sys.argv[2]); BOTH = len(sys.argv) > 3
h = 2 * q
def admissible(G):
    nT = sum(1 for c in G if c != '.')
    if nT % 2 == 0: return False
    if not BOTH and sum(1 for c in G if c == '1') % 2 == 0: return False
    return all(not (G[i] == '0' and G[(i + 1) % q] != '1') for i in range(q))
words = [''.join(w) for w in itertools.product('.01', repeat=q) if admissible(''.join(w))]
# canonical rotation of a cyclic word (tuple of letters)
def canon(w):
    return min(w[i:] + w[:i] for i in range(len(w)))
def gapword(G, rho0=0):
    """gap word on Z/h from the lower word: rho'(t') toggles on T'; lap 1 reads T1 where rho'=1 else (T0 if z else .)"""
    rho = rho0; y = []
    for t in range(q):
        y.append(rho)
        if G[t] != '.': rho ^= 1
    assert rho == rho0 ^ 1
    y = y + [1 - v for v in y]
    z = [1 if G[t % q] == '1' else 0 for t in range(h)]
    return ''.join('1' if y[t] else ('0' if z[t] else '.') for t in range(h)), y, z
def advance(col, base, bg, R):
    new = 0; prev2, prev1 = bg, base
    for i in range(R):
        cur = (col >> i) & 1; new |= (cur ^ (prev1 | prev2)) << i; prev2, prev1 = prev1, cur
    return new
def run_level(gap, mus, nus, R):
    """given h-periodic solutions (lists over t in Z/h of (mu col, nu col) with R-1 levels), return the solutions with R levels."""
    out = []
    for (mu0, nu0) in ((a, b) for a in range(2) for b in range(2)):
        # integrate level R along Z/h using the lower columns
        mu = [0] * h; nu = [0] * h
        mu[0] = mus[0] | (mu0 << (R - 1)); nu[0] = nus[0] | (nu0 << (R - 1))
        ok = True
        for t in range(h):
            letter = gap[t]
            m, n = mu[t], nu[t]
            if letter == '.': m2, n2 = advance(m, 0, 0, R), advance(n, 1, 0, R)
            else:
                beta = 1 if letter == '1' else 0
                m2, n2 = advance(n, 1, beta, R), advance(m, 0, beta, R)
            if t + 1 < h:
                # lower levels must agree with the given solution
                if (m2 & ((1 << (R - 1)) - 1)) != mus[t + 1] or (n2 & ((1 << (R - 1)) - 1)) != nus[t + 1]: ok = False; break
                mu[t + 1], nu[t + 1] = m2, n2
            else:
                if m2 != mu[0] or n2 != nu[0]: ok = False
        if ok: out.append((mu, nu))
    return out
def frozen(col, base, lvl):
    a = (col >> (lvl - 1)) & 1; b = base if lvl == 1 else (col >> (lvl - 2)) & 1
    return int(a == 0 and b == 0)
L = defaultdict(set); fails = defaultdict(int); nsol = defaultdict(int)
for G in words:
    gap, y, z = gapword(G)
    sols = [([0] * h, [0] * h)]   # R = 0: empty columns
    for R in range(1, RMAX + 1):
        new = []
        for (mus, nus) in sols:
            new.extend(run_level(gap, mus, nus, R))
        sols = new
        nsol[R] += len(sols)
        for (mu, nu) in sols:
            # pair word at levels (j+R-1, j+R): per t: (gap letter, mu_(R-1), nu_(R-1), mu_R, nu_R); level j values 0/1
            w = []
            for t in range(h):
                a = (mu[t] >> (R - 2)) & 1 if R >= 2 else 0
                b = (nu[t] >> (R - 2)) & 1 if R >= 2 else 1
                w.append((gap[t], a, b, (mu[t] >> (R - 1)) & 1, (nu[t] >> (R - 1)) & 1))
            L[R].add(canon(tuple(w)))
            if all(frozen(mu[t], 0, R) == frozen(nu[t], 1, R) for t in range(h)): fails[R] += 1
print(f"q={q} h={h}: {len(words)} admissible lower words" + (" (|T'1| both parities)" if BOTH else ""))
M = set()
for R in range(1, RMAX + 1):
    newin = len(L[R] - M)
    print(f"  position R={R}: solutions {nsol[R]}, distinct pair words {len(L[R])}, not in M_(R-1): {newin}, C' failures {fails[R]}")
    M |= L[R]
