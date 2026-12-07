"""Exact tests of the proposed R -> R-1 descent in the parity-free R0 automaton (two_scale_general, Rp = 0).

(1) Dead-end projection: an R-state whose top-two-level projection (levels R-1, R on both laps, with the lower state)
    equals that of some dead end at R-1 (failure-ok state with no failure-ok successor) need not be a dead end at R.
(2) Level-shift map (drop level j+1, re-anchor levels j+2..j+R as levels j'+1..j'+R-1 over the base (0,1)): the
    shifted columns are always failure-ok at R-1, but the map does not commute with the step: the R-system advances
    level j+2 by Delta mu_(j+2) = mu_(j+1) OR mu_j = mu_(j+1), the (R-1)-system advances level j'+1 by
    Delta mu'_(j'+1) = mu'_(j') OR y' = y'.  The first violated transition is printed.
(3) Drop-top map (truncate to levels j+1..j+R-1, the only base-preserving map): tested on the recurrent part only
    (states on failure-ok cycles), where any closed failing walk lives.
Usage: python r0_descent_test.py R      (R = 3 or 4; compares with R-1)"""
import sys, importlib
sys.path.insert(0, '.')
def load(R):
    sys.argv = ['x', str(R), '0']
    for m in ('gap_automaton', 'two_scale_general'):
        if m in sys.modules: del sys.modules[m]
    return importlib.import_module('two_scale_general')
def succ(TS, s):
    u1, u2, L = s; rho = (L >> 1) & 1; fl = L & 1; out = []
    for ell in ('.', 'T0', 'T1'):
        if fl == 1 and ell != 'T1': continue
        la = 'T0' if ell == 'T1' else '.'; lb = 'T1'
        l1 = la if rho == 0 else lb; l2 = la if rho == 1 else lb
        v1, _ = TS.upper_step(u1, l1)
        if v1 is None: continue
        v2, _ = TS.upper_step(u2, l2)
        if v2 is None: continue
        rho2 = rho if ell == '.' else rho ^ 1; fl2 = 1 if ell == 'T0' else 0
        out.append((ell, (v1, v2, (rho2 << 1) | fl2)))
    return out
def states(TS): return [(u1, u2, L) for u1 in range(TS.NC) for u2 in range(TS.NC) for L in range(TS.NL)]
def recurrent(TS):
    S = states(TS); index = {}; low = {}; onst = set(); st = []; comp = {}; nc = 0; cnt = 0
    for root in S:
        if root in index: continue
        work = [(root, iter([t for _, t in succ(TS, root)]))]
        index[root] = low[root] = cnt; cnt += 1; st.append(root); onst.add(root)
        while work:
            v, it = work[-1]; adv = False
            for w in it:
                if w not in index:
                    index[w] = low[w] = cnt; cnt += 1; st.append(w); onst.add(w)
                    work.append((w, iter([t for _, t in succ(TS, w)]))); adv = True; break
                elif w in onst: low[v] = min(low[v], index[w])
            if adv: continue
            work.pop()
            if work: u = work[-1][0]; low[u] = min(low[u], low[v])
            if low[v] == index[v]:
                while True:
                    w = st.pop(); onst.discard(w); comp[w] = nc
                    if w == v: break
                nc += 1
    size = {}
    for s in S: size[comp[s]] = size.get(comp[s], 0) + 1
    return S, comp, {s for s in S if size[comp[s]] > 1 or any(t == s for _, t in succ(TS, s))}
if __name__ == '__main__':
    R = int(sys.argv[1]); TH = load(R); TL = load(R - 1)
    b = lambda c, n: format(c, f'0{n}b')[::-1]
    fmt = lambda TS, s, n: f"lap1 (mu,nu)=({b(TS.cols[s[0]][0], n)},{b(TS.cols[s[0]][1], n)}) lap2=({b(TS.cols[s[1]][0], n)},{b(TS.cols[s[1]][1], n)}) rho'={(s[2]>>1)&1} flag={s[2]&1}"
    SH, compH, recH = recurrent(TH); SL, compL, recL = recurrent(TL)
    deadH = {s for s in SH if not succ(TH, s)}; deadL = {s for s in SL if not succ(TL, s)}
    print(f"R={R}: {len(SH)} states, {len(deadH)} dead ends, {len(recH)} recurrent;  R={R-1}: {len(SL)} states, {len(deadL)} dead ends, {len(recL)} recurrent")
    def top2(TS, s, n):
        (m1, n1), (m2, n2) = TS.cols[s[0]], TS.cols[s[1]]; f = lambda c: (c >> (n - 2)) & 3
        return (f(m1), f(n1), f(m2), f(n2), s[2])
    pd = {top2(TL, s, R - 1) for s in deadL}
    match = [s for s in SH if top2(TH, s, R) in pd]; bad = [s for s in match if s not in deadH]
    print(f"(1) R-states whose top-two projection is an (R-1) dead-end projection: {len(match)}; not dead ends at R: {len(bad)}")
    s = bad[0]; d = [t for t in deadL if top2(TL, t, R - 1) == top2(TH, s, R)][0]
    print("    witness R-state:", fmt(TH, s, R), "; successors:", [(e, fmt(TH, t, R)) for e, t in succ(TH, s)])
    print("    matching (R-1) dead end:", fmt(TL, d, R - 1))
    def shift(s):
        (m1, n1), (m2, n2) = TH.cols[s[0]], TH.cols[s[1]]; c = ((m1 >> 1, n1 >> 1), (m2 >> 1, n2 >> 1))
        return None if c[0] not in TL.cidx or c[1] not in TL.cidx else (TL.cidx[c[0]], TL.cidx[c[1]], s[2])
    def drop(s):
        (m1, n1), (m2, n2) = TH.cols[s[0]], TH.cols[s[1]]; M = (1 << (R - 1)) - 1; c = ((m1 & M, n1 & M), (m2 & M, n2 & M))
        return None if c[0] not in TL.cidx or c[1] not in TL.cidx else (TL.cidx[c[0]], TL.cidx[c[1]], s[2])
    for name, f, dom in (('(2) level-shift map on all states', shift, SH), ('(3) drop-top map on recurrent states', drop, recH)):
        nf = sum(1 for s in dom if f(s) is None); viol = 0; tot = 0; first = None
        for s in dom:
            t = f(s)
            if t is None: continue
            lo = dict(succ(TL, t))
            for e, s2 in succ(TH, s):
                if dom is recH and s2 not in recH: continue
                tot += 1
                if e not in lo or lo[e] != f(s2):
                    viol += 1
                    if first is None: first = (s, e, s2, lo.get(e))
        print(f"{name}: {nf}/{len(dom)} images not failure-ok at R-1; {viol}/{tot} transitions not simulated")
        if first:
            s, e, s2, lo_e = first
            print("    first violated transition:", fmt(TH, s, R), "letter", e, "-> R-successor", fmt(TH, s2, R), "| (R-1)-successor of the image:", None if lo_e is None else fmt(TL, lo_e, R - 1))
