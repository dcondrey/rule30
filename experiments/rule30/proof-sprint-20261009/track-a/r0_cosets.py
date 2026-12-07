"""Coset structure of freeze sets along R0 runs.  For each R0 run (length-0 predecessor) at period P = 4q and each
level k >= j, the freeze set Z_k = {d_k = d_(k-1) = 0} meets the quarter coset {t'+eps q : eps in Z/4} in a pattern
(subset of Z/4).  Tabulates, per run position, the distribution of pattern sizes and whether every coset pattern is
antipodal (eps -> eps+2 symmetric: the C' failure shape), plus the number of cosets with odd / antipodal / empty
patterns.  Usage: python r0_cosets.py E"""
import sys
from collections import defaultdict, Counter
from cascade_pairs import expand, succ
E = int(sys.argv[1]); cap = 1 << E
start = (1, 1, 0, 1); seen = {start}; stack = [start]; adj = defaultdict(list)
while stack:
    st = stack.pop(); A_, pa, B_, pb = st
    for d, p in succ(A_, pa, B_, pb):
        if p > cap: continue
        n = (d, p, A_, pa); adj[st].append(n)
        if n not in seen: seen.add(n); stack.append(n)
def word(x, P): return [(x >> t) & 1 for t in range(P)]
runs = []
for s in seen:
    A_, pa, B_, pb = s
    if pa < 8 or pb != pa // 2: continue
    preds = [(B_, pb, C_, pc) for (X, px, C_, pc) in seen if X == B_ and px == pb and pc == pb // 2 and s in adj.get((B_, pb, C_, pc), [])]
    if not preds: continue
    P = pa
    def walk(path):
        ext = [v for v in adj[path[-1]] if v[1] == P]
        if not ext: runs.append((preds[0], path)); return
        for v in ext: walk(path + [v])
    walk([s])
stats = defaultdict(Counter)
for pred, path in runs:
    P = path[0][1]; h = P // 2; q = h // 2
    levels = [word(expand(pred[0], pred[1], P), P)] + [word(expand(x[0], x[1], P), P) for x in path]
    for i in range(1, len(levels)):
        dk, dk1 = levels[i], levels[i - 1]
        Rpos = i - 1
        pats = []
        for tp in range(q):
            pat = tuple(eps for eps in range(4) if dk[tp + eps * q] == 0 and dk1[tp + eps * q] == 0)
            pats.append(pat)
        sizes = tuple(sorted(Counter(len(p) for p in pats).items()))
        nodd = sum(1 for p in pats if len(p) % 2)
        nanti = sum(1 for p in pats if all(((e + 2) % 4) in p for e in p))
        key = (P, Rpos)
        stats[key]['runs'] += 1
        stats[key][('sizes', sizes)] += 1
        stats[key][('odd cosets', nodd)] += 1
        stats[key][('antipodal cosets', nanti)] += 1
        if nodd == 0: stats[key]['H-fail (no odd coset)'] += 1
        if nanti == q: stats[key]["C'-fail"] += 1
for key in sorted(stats):
    c = stats[key]
    print(f"P={key[0]} position {key[1]} ({c['runs']} level instances): H-fail {c['H-fail (no odd coset)']}, C'-fail {c[chr(67)+chr(39)+'-fail']}")
    print("   size multisets:", {k[1]: v for k, v in c.items() if isinstance(k, tuple) and k[0] == 'sizes'})
    print("   #odd cosets:", dict(sorted((k[1], v) for k, v in c.items() if isinstance(k, tuple) and k[0] == 'odd cosets')))
    print("   #antipodal cosets:", dict(sorted((k[1], v) for k, v in c.items() if isinstance(k, tuple) and k[0] == 'antipodal cosets')))
