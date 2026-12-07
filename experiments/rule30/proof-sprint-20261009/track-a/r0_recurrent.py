"""Recurrent part of the parity-free R0 failure-ok graph at position R (states on failure-ok cycles), its SCC structure,
the T1-reading lap's state, intra-SCC toggle transitions (untwisted failure-ok cycles with toggles), the longest
failure-ok path through transient states, and the shortest toggle-containing cycle of each toggle-containing SCC with
its lower word.  A closed failing history is a failure-ok cycle s -> J(s) -> s whose lower word has a toggle; if no SCC
contains a toggle transition the certificate at R is twist-free.  Usage: python r0_recurrent.py R [print]"""
import sys
from collections import Counter, deque
sys.path.insert(0, '.')
from r0_descent_test import load, succ, recurrent
R = int(sys.argv[1]); PRINT = len(sys.argv) > 2
TS = load(R); S, comp, rec = recurrent(TS)
J = lambda s: (s[1], s[0], s[2] ^ 2)
b = lambda c: format(c, f'0{R}b')[::-1]
fmt = lambda s: f"[lap1 mu={b(TS.cols[s[0]][0])} nu={b(TS.cols[s[0]][1])} | lap2 mu={b(TS.cols[s[1]][0])} nu={b(TS.cols[s[1]][1])} | rho'={(s[2]>>1)&1} fl={s[2]&1}]"
ids = sorted({comp[s] for s in rec}); rid = {c: i for i, c in enumerate(ids)}
sizes = Counter(comp[s] for s in rec)
intra = [(e, s, t) for s in rec for e, t in succ(TS, s) if t in rec and comp[t] == comp[s] and e != '.']
Fmu = int(''.join('10'[i % 2] for i in range(R))[::-1], 2); Fnu = int(''.join('01'[i % 2] for i in range(R))[::-1], 2)
t1lap = lambda s: s[1] if ((s[2] >> 1) & 1) == 0 else s[0]
atF = sum(1 for s in rec if TS.cols[t1lap(s)] == (Fmu, Fnu))
print(f"R={R}: {len(S)} states, {len(rec)} recurrent in {len(ids)} SCCs (sizes {dict(Counter(sizes.values()))}); J fixes no SCC: {all(comp[J(s)] != comp[s] for s in rec)}")
print(f"   T1-reading lap at the checkerboard (mu={b(Fmu)}, nu={b(Fnu)}) in {atF}/{len(rec)} recurrent states; intra-SCC toggle transitions: {len(intra)}; recurrent letters: {dict(Counter(e for s in rec for e, t in succ(TS, s) if t in rec and comp[t] == comp[s]))}")
sys.setrecursionlimit(1000000); memo = {}
def lp(s):
    if s in memo: return memo[s]
    if s in rec: memo[s] = 0; return 0
    best = 0
    for _, t in succ(TS, s): best = max(best, 1 + lp(t))
    memo[s] = best; return best
print(f"   longest failure-ok path through transient states: {max(lp(s) for s in S)} steps")
if PRINT and not intra:
    for c in ids:
        print(f" SCC {rid[c]}:")
        for s in sorted(s for s in rec if comp[s] == c): print("   ", fmt(s), "->", [(e, rid[comp[t]] if t in rec else 'transient') for e, t in succ(TS, s)])
L = {'.': '.', 'T0': '0', 'T1': '1'}
for c in sorted({comp[s] for _, s, _ in intra}, key=lambda c: sizes[c]):
    mem = [s for s in rec if comp[s] == c]; best = None
    for s in mem:
        for e, t in succ(TS, s):
            if e == '.' or comp[t] != c: continue
            prev = {t: None}; dq = deque([t])
            while dq:
                x = dq.popleft()
                if x == s: break
                for e2, y in succ(TS, x):
                    if comp[y] == c and y not in prev: prev[y] = (x, e2); dq.append(y)
            if s in prev:
                path = []; x = s
                while prev[x] is not None: px, e2 = prev[x]; path.append((e2, x)); x = px
                path.reverse(); cyc = [(e, t)] + path
                if best is None or len(cyc) < len(best): best = cyc
    print(f" SCC of size {sizes[c]}: shortest toggle cycle has length {len(best)}, lower word {''.join(L[e] for e, _ in best)}")
    if PRINT:
        cur = best[-1][1]
        for i, (e, t) in enumerate(best): print(f"   t={i:2d} {e:3s} {fmt(cur)}"); cur = t
    words = set()
    def dfs(x, w, start, depth):
        for e, y in succ(TS, x):
            if comp[y] != c: continue
            w2 = w + L[e]
            if y == start and any(ch != '.' for ch in w2): words.add(min(w2[i:] + w2[:i] for i in range(len(w2))))
            if depth < 12: dfs(y, w2, start, depth + 1)
    for s in mem: dfs(s, '', s, 1)
    print(f"   lower words of its toggle cycles of length <= 12: {sorted(words, key=lambda w: (len(w), w))}")
