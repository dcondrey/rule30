"""Depth-D window abstraction of two_scale_window.c (same state, steps, parities, closure), reimplemented for
witness extraction, with optional inductive-hypothesis flags.

IH flags (C' at the lower run, the induction hypothesis on the exponent): e'_i = a'_i + b'_i (the half-shift
difference of lower level i on Z/q) is nonconstant for every lower level above j'.  Mode 1 imposes it on the top
window level j-1 only (valid whenever R' >= 1); mode 2 on levels j-1 and j-2 (valid whenever R' >= 2); mode 0 none.
Each imposed level costs two monotone flag bits (seen e'=0, seen e'=1); the closure requires all set.

Usage: python window_ih.py R D m ih [maxlen]   -- BFS from every start of hits_win_R_D_m.txt (written by
two_scale_window R D m) for a twisted closed walk of length = 0 mod 2^m through failure-ok upper states; prints the
number of starts still admitting a walk and the shortest witness in full."""
import sys
R = int(sys.argv[1]); D = int(sys.argv[2]); M = int(sys.argv[3]); IH = int(sys.argv[4])
MAXLEN = int(sys.argv[5]) if len(sys.argv) > 5 else 400
CTR = 1 << M
W1 = (0, 0, 1); O = (0, 1, 1)
def frozen(col, base, lvl):
    a = (col >> (lvl - 1)) & 1; b = base if lvl == 1 else (col >> (lvl - 2)) & 1
    return int(a == 0 and b == 0)
def advance(col, n, base, bg):
    nw = 0; p2, p1 = bg, base
    for i in range(n):
        cur = (col >> i) & 1; nw |= (cur ^ (p1 | p2)) << i; p2, p1 = p1, cur
    return nw
def failure_ok(mu, nu): return frozen(mu, 0, R) == frozen(nu, 1, R)
def freeze_par(mu, nu):
    v = 0
    for i in range(1, R): v |= (frozen(mu, 0, i) ^ frozen(nu, 1, i)) << (i - 1)
    return v
def win_step(win, w1, o):
    nw = 0; p2, p1 = o, w1
    for i in range(D):
        cur = (win >> i) & 1; nxt = cur ^ o if i == 0 else cur ^ (p1 | p2); nw |= nxt << i; p2, p1 = p1, cur
    return nw
def win_letter(win):
    top = (win >> (D - 1)) & 1; second = (win >> (D - 2)) & 1
    return 2 if top else (1 if second else 0)
def win_freeze_par(win, w1):
    v = 0
    for i in range(D):
        a = (win >> i) & 1; b = w1 if i == 0 else (win >> (i - 1)) & 1
        v |= int(a == 0 and b == 0) << i
    return v
B_UT1 = R - 1; B_LT = R; LF0 = R + 1; NPAR = LF0 + D
target = (1 << B_LT) | (1 << (LF0 + D - 1))
LNAME = ('.', 'T0', 'T1')
def eprime(aw, bw, lvl):   # lvl = D-1 top (j-1), D-2 (j-2)
    return ((aw >> lvl) & 1) ^ ((bw >> lvl) & 1)
NFLAG = 2 * IH; ALLF = (1 << NFLAG) - 1
def flag_bits(aw, bw):
    f = 0
    for k in range(IH):
        e = eprime(aw, bw, D - 1 - k)
        f |= 1 << (2 * k + e)
    return f
def succs(state):
    u1, u2, aw, bw, rho, ctr, par, fl = state
    fl |= flag_bits(aw, bw)
    la, lb = win_letter(aw), win_letter(bw)
    l1 = la if rho == 0 else lb; l2 = lb if rho == 0 else la
    out = []
    mu1, nu1 = u1; fp1 = freeze_par(mu1, nu1)
    if l1 == 0: v1 = (advance(mu1, R, 0, 0), advance(nu1, R, 1, 0))
    else: b = int(l1 == 2); v1 = (advance(nu1, R, 1, b), advance(mu1, R, 0, b))
    if not failure_ok(*v1): return out
    mu2, nu2 = u2; fp2 = freeze_par(mu2, nu2)
    if l2 == 0: v2 = (advance(mu2, R, 0, 0), advance(nu2, R, 1, 0))
    else: b = int(l2 == 2); v2 = (advance(nu2, R, 1, b), advance(mu2, R, 0, b))
    if not failure_ok(*v2): return out
    base = fp1 ^ fp2
    if l1 == 2: base ^= 1 << B_UT1
    if l2 == 2: base ^= 1 << B_UT1
    for swap in (0, 1):
        for fa in range(3):
            for fb in range(3):
                dpar = base
                if swap: dpar ^= 1 << B_LT
                dpar ^= (win_freeze_par(aw, W1[fa]) ^ win_freeze_par(bw, W1[fb])) << LF0
                a2 = win_step(aw, W1[fa], O[fa]); b2 = win_step(bw, W1[fb], O[fb])
                if swap: a2, b2 = b2, a2
                out.append(((v1, v2, a2, b2, rho ^ swap, (ctr + 1) % CTR, par ^ dpar, fl), (swap, fa, fb, l1, l2)))
    return out
starts = [tuple(map(int, line.split())) for line in open(f"hits_win_{R}_{D}_{M}.txt")]
alive = 0; best = None
for (m1, n1, m2, n2, aw, bw, rho) in starts:
    s0 = ((m1, n1), (m2, n2), aw, bw, rho, 0, 0, 0)
    goal = ((m2, n2), (m1, n1), aw, bw, rho ^ 1, 0, target, ALLF)
    prev = {s0: None}; layer = [s0]; found = None
    for depth in range(1, MAXLEN + 1):
        nxt = []
        for s in layer:
            for (w, lab) in succs(s):
                if w not in prev:
                    prev[w] = (s, lab); nxt.append(w)
                    if w == goal: found = depth
        layer = nxt
        if found or not layer: break
    if found:
        alive += 1
        if best is None or found < best[0]:
            path = [goal]
            while prev[path[-1]] is not None: path.append(prev[path[-1]][0])
            path.reverse()
            best = (found, s0, path, prev)
print(f"R={R} D={D} m={M} IH={IH}: {alive} of {len(starts)} starts admit a failing walk (maxlen {MAXLEN})")
if best:
    q, s0, path, prev = best
    print(f"shortest witness: lower length q={q}, start {s0[:5]}")
    print("t'  swap  a'(w1,o)  b'(w1,o) | a'(j-2,j-1) b'(j-2,j-1) e'(j-2) e'(j-1) rho | l1 l2 | U1=(mu,nu) U2=(mu,nu)")
    swaps = []
    for t, (s, s2) in enumerate(zip(path, path[1:])):
        u1, u2, aw, bw, rho, ctr, par, fl = s
        swap, fa, fb, l1, l2 = prev[s2][1]
        if swap: swaps.append(t)
        print(f"{t:2d}  {swap}    ({W1[fa]},{O[fa]})     ({W1[fb]},{O[fb]})    |   {(aw>>0)&1},{(aw>>1)&1}       {(bw>>0)&1},{(bw>>1)&1}       {eprime(aw,bw,0)}       {eprime(aw,bw,1)}     {rho} | {LNAME[l1]:2s} {LNAME[l2]:2s} | {u1}  {u2}")
    print(f"swap set T' = {swaps} (|T'|={len(swaps)})")
    etop = [eprime(s[2], s[3], D-1) for s in path[:-1]]; esec = [eprime(s[2], s[3], D-2) for s in path[:-1]]
    print(f"e'(j-1) word: {''.join(map(str, etop))}   e'(j-2) word: {''.join(map(str, esec))}")
