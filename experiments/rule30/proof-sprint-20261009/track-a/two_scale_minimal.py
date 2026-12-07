"""Minimal-constraint check of the (R, 0) cell: drop every parity (upper freeze parities, |T1| even, |T'1| odd) and
keep only the two-lap structure of a length-0 predecessor (complementary y, q-periodic z, rho' toggling at T' with the
twisted closure, T'0 -> T'1).  A dropped parity bit is accepted at any value at closure.  Usage: python two_scale_minimal.py R"""
import sys, itertools
R = int(sys.argv[1]); sys.argv = [sys.argv[0], str(R), '0']; sys.path.insert(0, '.')
import two_scale_general as TS
enc, NC, NL, target = TS.enc, TS.NC, TS.NL, TS.target
N = TS.N
print(f"R={R}: {N} nodes", flush=True)
index = {}; low = {}; onstack = set(); stack = []; comp = {}; ncomp = 0; counter = 0
for root in range(N):
    if root in index: continue
    work = [(root, iter(TS.succs(root)))]
    index[root] = low[root] = counter; counter += 1; stack.append(root); onstack.add(root)
    while work:
        v, it = work[-1]; advanced = False
        for w in it:
            if w not in index:
                index[w] = low[w] = counter; counter += 1; stack.append(w); onstack.add(w)
                work.append((w, iter(TS.succs(w)))); advanced = True; break
            elif w in onstack: low[v] = min(low[v], index[w])
        if advanced: continue
        work.pop()
        if work: u = work[-1][0]; low[u] = min(low[u], low[v])
        if low[v] == index[v]:
            while True:
                w = stack.pop(); onstack.discard(w); comp[w] = ncomp
                if w == v: break
            ncomp += 1
free = [b for b in range(TS.NPAR) if b != TS.B_LT]     # keep only |T'| odd (the twisted closure itself)
n = 0
for u1 in range(NC):
    for u2 in range(NC):
        for L in range(NL):
            c0 = comp[enc(u1, u2, L, 0)]
            for vals in itertools.product((0, 1), repeat=len(free)):
                t = target
                for b, v in zip(free, vals): t = (t & ~(1 << b)) | (v << b)
                if comp[enc(u2, u1, L ^ 2, t)] == c0: n += 1; break
print(f"(R={R}, R'=0) with every parity dropped: " + ("closed: C' holds at position %d after a length-0 predecessor from the two-lap structure alone" % R if n == 0 else f"FAILING WALK EXISTS ({n} starts)"), flush=True)
