"""Two-scale gap automaton with an explicit lower run of length Rp (Rp = 0 reproduces two_scale_automaton.py).

Lower run at period h from level j' (tracks a', b' on Z/(h/2), a'_j' = 0, b'_j' = 1, levels j'+1..j'+Rp = j-1 as
Rp-bit columns), driven by the free lowest gap word G_(h/2) (letters '.', T'0, T'1 with T'0 -> T'1).  Lower
constraints: |T'| odd; |T'1| even when Rp >= 1 (no doubling at j'+1), odd when Rp = 0; lower freeze parities even at
levels j'+1..j'+Rp-1 and ODD at level j-1 (doubling at j).  Upper run at 2h: tracks (mu, nu) on Z/h, columns of R
levels; a position t = t' + eps*h/2 lies on lower track a' iff eps = rho'(t') and reads the letter of
(d_(j-2), d_(j-1)) on that track.  Upper constraints: freeze parities even at j+1..j+R-1 and |T1| even (no doubling at
j+1).  A run at 2h is two laps over Z/(h/2) with the same lower walk; search a twisted closed walk (U1,U2,L,0) ->
(U2,U1,L~,target) through upper failure_ok states, where L~ is L with rho' flipped: rho'(t') = d_j'(t') on [0, h/2) and
d_j' has complementary halves at period h, so one lap of Z/(h/2) flips rho' once more than the |T'| (odd) toggles do.
Repeating the lower word from (U2,U1,L~) returns to (U1,U2,L), so such a walk exists iff the two lifted nodes share a
strongly connected component.  Usage: python two_scale_general.py R Rp"""
import sys
R = int(sys.argv[1]); Rp = int(sys.argv[2])
sys.argv = [sys.argv[0], str(R)]
import gap_automaton as G

def advance(col, n, base, bg):
    new = 0; prev2, prev1 = bg, base
    for i in range(n):
        cur = (col >> i) & 1; new |= (cur ^ (prev1 | prev2)) << i; prev2, prev1 = prev1, cur
    return new
def frozen(col, base, lvl):
    a = (col >> (lvl - 1)) & 1; b = base if lvl == 1 else (col >> (lvl - 2)) & 1
    return int(a == 0 and b == 0)
def letter_of(top, second):
    return 'T1' if top else ('T0' if second else '.')
def lower_letter(col, base):
    """letter of (d_(j-2), d_(j-1)) on a lower track with column col (Rp bits) and level-j' value base."""
    if Rp == 0: raise RuntimeError
    top = (col >> (Rp - 1)) & 1
    second = base if Rp == 1 else (col >> (Rp - 2)) & 1
    return letter_of(top, second)

cols = [(mu, nu) for mu in range(1 << R) for nu in range(1 << R) if G.failure_ok(mu, nu)]
cidx = {c: i for i, c in enumerate(cols)}; NC = len(cols)
def upper_step(c, letter):
    mu, nu = cols[c]; fp = G.freeze_par(mu, nu)
    if letter == '.': m2, n2 = G.advance(mu, 0, 0), G.advance(nu, 1, 0)
    else:
        beta = 1 if letter == 'T1' else 0
        m2, n2 = G.advance(nu, 1, beta), G.advance(mu, 0, beta)
    if not G.failure_ok(m2, n2): return None, fp
    return cidx[(m2, n2)], fp

# parity layout: upper freeze (R-1 bits) | upper T1 (1) | lower T' (1) | lower T'1 (1) | lower freeze (Rp bits)
UF = R - 1; B_UT1 = UF; B_LT = UF + 1; B_LT1 = UF + 2; LF0 = UF + 3; NPAR = LF0 + Rp
target = (1 << B_LT) | ((1 << B_LT1) if Rp == 0 else 0) | ((1 << (LF0 + Rp - 1)) if Rp >= 1 else 0)
NL = (1 << (2 * Rp)) * 4          # lower states: (acol, bcol, rho', flag')
N = NC * NC * NL << NPAR
def enc(u1, u2, L, par): return (((u1 * NC + u2) * NL + L) << NPAR) | par
def dec(node):
    par = node & ((1 << NPAR) - 1); rest = node >> NPAR
    L = rest % NL; rest //= NL; u2 = rest % NC; u1 = rest // NC
    fl = L & 1; rho = (L >> 1) & 1; cc = L >> 2; acol = cc & ((1 << Rp) - 1); bcol = cc >> Rp
    return u1, u2, acol, bcol, rho, fl, par
def encL(acol, bcol, rho, fl): return ((((bcol << Rp) | acol) << 1 | rho) << 1) | fl
print(f"R={R} Rp={Rp}: {NC} failure-ok upper column pairs, {NL} lower states, {NPAR} parity bits, lifted graph {N} nodes", flush=True)

def succs(node):
    u1, u2, acol, bcol, rho, fl, par = dec(node)
    out = []
    for ell in ('.', 'T0', 'T1'):
        if fl == 1 and ell != 'T1': continue
        # lower letters seen by the upper laps: lap eps reads track a' if eps == rho else b'
        if Rp == 0:
            la = 'T0' if ell == 'T1' else '.'; lb = 'T1'
        else:
            la = lower_letter(acol, 0); lb = lower_letter(bcol, 1)
        l1 = la if rho == 0 else lb; l2 = la if rho == 1 else lb
        v1, fp1 = upper_step(u1, l1)
        if v1 is None: continue
        v2, fp2 = upper_step(u2, l2)
        if v2 is None: continue
        dpar = fp1 ^ fp2
        if l1 == 'T1': dpar ^= 1 << B_UT1
        if l2 == 'T1': dpar ^= 1 << B_UT1
        if ell != '.': dpar ^= 1 << B_LT
        if ell == 'T1': dpar ^= 1 << B_LT1
        for i in range(1, Rp + 1):
            dpar ^= (frozen(acol, 0, i) ^ frozen(bcol, 1, i)) << (LF0 + i - 1)
        # lower step
        if ell == '.':
            a2, b2 = advance(acol, Rp, 0, 0), advance(bcol, Rp, 1, 0); rho2 = rho
        else:
            beta = 1 if ell == 'T1' else 0
            a2, b2 = advance(bcol, Rp, 1, beta), advance(acol, Rp, 0, beta); rho2 = rho ^ 1
        fl2 = 1 if ell == 'T0' else 0
        out.append(enc(v1, v2, encL(a2, b2, rho2, fl2), par ^ dpar))
    return out

if __name__ == "__main__":
    index = {}; low = {}; onstack = set(); stack = []; comp = {}; ncomp = 0; counter = 0
    for root in range(N):
        if root in index: continue
        work = [(root, iter(succs(root)))]
        index[root] = low[root] = counter; counter += 1; stack.append(root); onstack.add(root)
        while work:
            v, it = work[-1]; advanced = False
            for w in it:
                if w not in index:
                    index[w] = low[w] = counter; counter += 1; stack.append(w); onstack.add(w)
                    work.append((w, iter(succs(w)))); advanced = True; break
                elif w in onstack: low[v] = min(low[v], index[w])
            if advanced: continue
            work.pop()
            if work: u = work[-1][0]; low[u] = min(low[u], low[v])
            if low[v] == index[v]:
                while True:
                    w = stack.pop(); onstack.discard(w); comp[w] = ncomp
                    if w == v: break
                ncomp += 1
    hits = []
    for u1 in range(NC):
        for u2 in range(NC):
            for L in range(NL):
                if comp[enc(u1, u2, L, 0)] == comp[enc(u2, u1, L ^ 2, target)]: hits.append((cols[u1], cols[u2], L))
    print(f"  SCCs {ncomp}; " + (f"C' FAILURE WALK EXISTS at upper position {R} with lower run length {Rp}: {len(hits)} starts, e.g. {hits[:3]}" if hits else f"no failing walk: C' holds at upper run position {R} for every period when the preceding run has length exactly {Rp}"), flush=True)
