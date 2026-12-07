"""Two-lap level profiles of the abstract R0 system and their windows.
Profile of level k (k = j+R): the cyclic word over Z/q whose letter at t' is
  (lower letter in {.,0,1}, rho'(t') [1 iff lap 1 carries T1 at t'], lap-1 tuple, lap-2 tuple)
with lap tuple = (mu_k, nu_k, fmu_k, fnu_k) at the Z/h position t' (lap 1) or t'+q (lap 2); f = frozen at level k.
Reports, per level, the number of distinct width-w windows and of the cumulative union, then tests closure of the
cumulative window set W under the level step: for each window in W and each choice of the four start bits (e, mu on
each lap at the window start) integrate level k+1 across the window and check that the new (k+1)-profile window is in W.
Usage: python r0_profile_windows.py q RMAX w"""
import sys
q = int(sys.argv[1]); RMAX = int(sys.argv[2]); w = int(sys.argv[3])
sys.argv = [sys.argv[0], str(q), '0']
import r0_pair_language as PL
h = 2 * q
def profile(gap, G, mu, nu, R):
    rho = [1 if gap[t] == '1' else 0 for t in range(q)]
    word = []
    for t in range(q):
        tup = []
        for L in (0, 1):
            tt = t + L * q
            tup.append(((mu[tt] >> (R - 1)) & 1, (nu[tt] >> (R - 1)) & 1, PL.frozen(mu[tt], 0, R), PL.frozen(nu[tt], 1, R)))
        word.append((G[t], rho[t], tup[0], tup[1]))
    return word
def windows(word):
    n = len(word); return {tuple(word[(i + d) % n] for d in range(w)) for i in range(n)}
Wk = {}; W = set()
for G in PL.words:
    gap, y, z = PL.gapword(G)
    sols = [([0] * h, [0] * h)]
    for R in range(1, RMAX + 1):
        new = []
        for (mus, nus) in sols: new.extend(PL.run_level(gap, mus, nus, R))
        sols = new
        for (mu, nu) in sols:
            Wk.setdefault(R, set()).update(windows(profile(gap, G, mu, nu, R)))
for R in range(1, RMAX + 1):
    newn = len(Wk[R] - W); W |= Wk[R]
    print(f"R={R}: windows {len(Wk[R])}, new {newn}, cumulative {len(W)}")
# closure test
def letter_T(lw, rho, L):
    """is the Z/h position (t', lap L) a T point? lap with T1: yes; other lap: yes iff z=1 (lower letter '1')."""
    return True if (rho == 1) == (L == 0) else (lw == '1')
bad = set(); tested = 0
for win in W:
    for bits in range(16):
        e0 = [(bits >> 0) & 1, (bits >> 2) & 1]; m0 = [(bits >> 1) & 1, (bits >> 3) & 1]
        newwin = []
        e = e0[:]; m = m0[:]
        ok = True
        for i in range(w):
            lw, rho, lap1, lap2 = win[i]
            tups = (lap1, lap2); newt = []
            for L in (0, 1):
                mu_k, nu_k, fmu, fnu = tups[L]
                mu1, nu1 = m[L], m[L] ^ e[L]
                fmu1 = int(mu1 == 0 and mu_k == 0); fnu1 = int(nu1 == 0 and nu_k == 0)
                newt.append((mu1, nu1, fmu1, fnu1))
                # step
                T = letter_T(lw, rho, L)
                e2 = e[L] ^ fmu ^ fnu
                m2 = m[L] ^ 1 ^ fmu ^ (e2 if T else 0)
                e[L], m[L] = e2, m2
            newwin.append((lw, rho, newt[0], newt[1]))
        tested += 1
        if tuple(newwin) not in W: bad.add(tuple(newwin))
print(f"closure test (width {w}): {len(W)} windows x 16 start choices = {tested}; new windows not in W: {len(bad)}")
if w == 1:
    print("unseen generated letters (lower, rho', lap1 (mu,nu,fmu,fnu), lap2):")
    for b in sorted(bad): print("   ", b[0])
    # which generated letters are impossible for a simple local reason?  (none expected); count letters by lower letter
    from collections import Counter
    print("seen letters by lower letter:", Counter(x[0] for x in W), " bad by lower letter:", Counter(x[0][0] for x in bad))
