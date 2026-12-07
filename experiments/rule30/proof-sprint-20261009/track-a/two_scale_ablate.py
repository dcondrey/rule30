"""Ablation of the lower constraints in the (R, 0) two-scale cell: which of them the closure at position R needs.
variant 'noflag': drop T'0 -> T'1; 'nopar': drop |T'1| odd (target bit cleared and both parities accepted);
'both'.  SCC search as in two_scale_general.py.  Usage: python two_scale_ablate.py R variant"""
import sys
R = int(sys.argv[1]); variant = sys.argv[2]
sys.argv = [sys.argv[0], str(R), '0']
sys.path.insert(0, '.')
import two_scale_general as TS
enc, dec, NC, NL = TS.enc, TS.dec, TS.NC, TS.NL
NOFLAG = variant in ('noflag', 'both'); NOPAR = variant in ('nopar', 'both')
def succs(node):
    u1, u2, acol, bcol, rho, fl, par = dec(node)
    out = []
    for ell in ('.', 'T0', 'T1'):
        if not NOFLAG and fl == 1 and ell != 'T1': continue
        la = 'T0' if ell == 'T1' else '.'; lb = 'T1'
        l1 = la if rho == 0 else lb; l2 = la if rho == 1 else lb
        v1, fp1 = TS.upper_step(u1, l1)
        if v1 is None: continue
        v2, fp2 = TS.upper_step(u2, l2)
        if v2 is None: continue
        dpar = fp1 ^ fp2
        if l1 == 'T1': dpar ^= 1 << TS.B_UT1
        if l2 == 'T1': dpar ^= 1 << TS.B_UT1
        if ell != '.': dpar ^= 1 << TS.B_LT
        if ell == 'T1' and not NOPAR: dpar ^= 1 << TS.B_LT1
        rho2 = rho if ell == '.' else rho ^ 1
        fl2 = 0 if NOFLAG else (1 if ell == 'T0' else 0)
        out.append(enc(v1, v2, TS.encL(0, 0, rho2, fl2), par ^ dpar))
    return out
target = TS.target & ~((1 << TS.B_LT1) if NOPAR else 0)
N = TS.N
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
hits = sum(1 for u1 in range(NC) for u2 in range(NC) for L in range(NL) if comp[enc(u1, u2, L, 0)] == comp[enc(u2, u1, L ^ 2, target)])
print(f"(R={R}, R'=0) variant {variant}: " + (f"FAILING WALK EXISTS ({hits} starts)" if hits else "closed: C' holds"))
