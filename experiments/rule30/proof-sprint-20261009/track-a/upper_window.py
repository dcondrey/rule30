"""Upper-window abstraction of the (R, 0) two-scale cell: the upper columns on both laps are replaced by windows of
their top D levels (bit D-1 = level j+R, bit 0 = level j+R-D+1) with the two levels below free at every step per
track ((w1, o) in {(0,0), (0,1), (1,1)}); the lower run of length 0 is exact (rho', flag', |T'| odd, |T'1| odd,
T'0 -> T'1).  Over-approximates every run position R >= D after a length-0 predecessor.  Parities: window freeze at
levels 1..D-1 even, |T1| even, |T'| odd, |T'1| odd.  Twisted closure via SCCs as in two_scale_general.py.
No failing walk => C' at every position R >= D of every run whose preceding run has length 0, every period.
Usage: python upper_window.py D"""
import sys
D = int(sys.argv[1]); NW = 1 << D
W1 = (0, 0, 1); O = (0, 1, 1)
def win_step(win, w1, o):
    nw = 0; p2, p1 = o, w1
    for i in range(D):
        cur = (win >> i) & 1; nxt = cur ^ o if i == 0 else cur ^ (p1 | p2); nw |= nxt << i; p2, p1 = p1, cur
    return nw
def frozen_top(win): return int(((win >> (D - 1)) & 1) == 0 and ((win >> (D - 2)) & 1) == 0)
def win_freeze_par(win, w1):
    v = 0
    for i in range(D - 1):
        a = (win >> i) & 1; b = w1 if i == 0 else (win >> (i - 1)) & 1
        v |= int(a == 0 and b == 0) << i
    return v
def failure_ok(mw, nw): return frozen_top(mw) == frozen_top(nw)
pairs = [(m, n) for m in range(NW) for n in range(NW) if failure_ok(m, n)]
pidx = {p: i for i, p in enumerate(pairs)}; NP = len(pairs)
NL = 4   # (rho', flag')
B_UT1 = D - 1; B_LT = D; B_LT1 = D + 1; NPAR = D + 2
target = (1 << B_LT) | (1 << B_LT1)
N = NP * NP * NL << NPAR
def enc(u1, u2, L, par): return (((u1 * NP + u2) * NL + L) << NPAR) | par
def dec(node):
    par = node & ((1 << NPAR) - 1); rest = node >> NPAR
    L = rest % NL; rest //= NL; u2 = rest % NP; u1 = rest // NP
    return u1, u2, L & 1, (L >> 1) & 1, par       # fl, rho
print(f"D={D}: {NP} failure-ok window pairs, lifted graph {N} nodes", flush=True)
def upper_steps(u, letter):
    """all successors (pair index, freeze parity delta) of window pair u under the letter, over free bits."""
    mw, nw = pairs[u]; out = []
    for fa in range(3):
        for fb in range(3):
            fp = win_freeze_par(mw, W1[fa]) ^ win_freeze_par(nw, W1[fb])
            if letter == '.': m2, n2 = win_step(mw, W1[fa], O[fa]), win_step(nw, W1[fb], O[fb])
            else: m2, n2 = win_step(nw, W1[fb], O[fb]), win_step(mw, W1[fa], O[fa])
            if failure_ok(m2, n2): out.append((pidx[(m2, n2)], fp))
    return out
cacheU = {}
def U(u, letter):
    k = (u, letter)
    if k not in cacheU: cacheU[k] = upper_steps(u, letter)
    return cacheU[k]
def succs(node):
    u1, u2, fl, rho, par = dec(node)
    out = []
    for ell in ('.', 'T0', 'T1'):
        if fl == 1 and ell != 'T1': continue
        la = 'T0' if ell == 'T1' else '.'; lb = 'T1'
        l1 = la if rho == 0 else lb; l2 = la if rho == 1 else lb
        base = 0
        if l1 == 'T1': base ^= 1 << B_UT1
        if l2 == 'T1': base ^= 1 << B_UT1
        if ell != '.': base ^= 1 << B_LT
        if ell == 'T1': base ^= 1 << B_LT1
        rho2 = rho if ell == '.' else rho ^ 1; fl2 = 1 if ell == 'T0' else 0
        L2 = (rho2 << 1) | fl2
        for (v1, fp1) in U(u1, l1):
            for (v2, fp2) in U(u2, l2):
                out.append(enc(v1, v2, L2, par ^ base ^ fp1 ^ fp2))
    return out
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
hits = [(pairs[u1], pairs[u2], L) for u1 in range(NP) for u2 in range(NP) for L in range(NL) if comp[enc(u1, u2, L, 0)] == comp[enc(u2, u1, L ^ 2, target)]]
print(f"D={D}: SCCs {ncomp}; " + (f"FAILING WALK EXISTS: {len(hits)} starts, e.g. {hits[:3]}" if hits else f"no failing walk: C' holds at every position R >= {D} after a length-0 predecessor, every period"), flush=True)
