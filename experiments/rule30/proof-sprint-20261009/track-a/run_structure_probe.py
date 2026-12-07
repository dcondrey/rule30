"""Structure of actual runs: (1+x)-adic orders of every level, and the gap word of the lower run on its two tracks.
Reachable pair graph with periods <= 2^E (cascade_pairs.py).  For every run at period P = 2h >= 8 (levels j..j+R with
p = P, p_(j-1) = h), prints ord_(A_P)(d_k) for k = j..j+R and checks hypothesis H: ord(d_k) <= P/4 - 2 for k >= j+1.
For every doubling pair (d_(j-2), d_(j-1)) at period h (|s| odd, p_(j-1) = h), tabulates |'.'| and max '.'-stretch of
the gap word on Z/h, and the same per lower track.  Usage: python run_structure_probe.py E"""
import sys
from collections import defaultdict, Counter
from cascade_pairs import expand, succ, minper
E = int(sys.argv[1]); cap = 1 << E
start = (1, 1, 0, 1); seen = {start}; stack = [start]; adj = defaultdict(list)
while stack:
    st = stack.pop(); A_, pa, B_, pb = st
    for d, p in succ(A_, pa, B_, pb):
        if p > cap: continue
        n = (d, p, A_, pa); adj[st].append(n)
        if n not in seen: seen.add(n); stack.append(n)
def sierp(d, P):
    """Sierpinski support of the P-periodic word d (P-bit int): c_m = parity of d over {t ⊇ m}."""
    E_ = P.bit_length() - 1
    c = [(d >> t) & 1 for t in range(P)]
    for b in range(E_):
        for m in range(P):
            if not (m >> b) & 1: c[m] ^= c[m | (1 << b)]
    return [m for m in range(P) if c[m]]
def ordp(d, P):
    s = sierp(d, P); return s[0] if s else P
# runs
Hviol = 0; runs = 0; maxord = Counter(); ordseq = Counter()
for s in seen:
    A_, pa, B_, pb = s
    if pa < 8 or pb != pa // 2: continue   # first level of a run at P = pa
    P = pa
    def walk(path):
        global Hviol, runs
        ext = [v for v in adj[path[-1]] if v[1] == P]
        if not ext:
            runs += 1
            ords = [ordp(expand(x[0], x[1], P), P) for x in path]
            ordseq[(P, tuple(ords))] += 1
            for o in ords[1:]:
                maxord[P] = max(maxord[P], o)
                if o > P // 4 - 2: Hviol += 1; print(f"H VIOLATION at P={P}: ords {ords}")
            return
        for v in ext: walk(path + [v])
    walk([s])
print(f"E={E}: runs {runs}, H violations {Hviol}, max in-run ord by P: {dict(maxord)}")
for (P, o), n in sorted(ordseq.items()):
    if P >= 32: print(f"  P={P} ord sequence {o} x{n}")
# gap words of doubling pairs
gw = Counter()
for s in seen:
    A_, pa, B_, pb = s          # A_ = d_(j-1) at period pa = h, B_ = d_(j-2)
    h = pa
    if h < 4: continue
    sA = expand(A_, pa, h); sB = expand(B_, pb, h)
    if ((sA | sB).bit_count() & 1) == 0: continue   # no doubling at j
    word = ''.join('1' if (sA >> t) & 1 else ('0' if (sB >> t) & 1 else '.') for t in range(h))
    dots = word.count('.')
    ww = word + word; best = 0; cur = 0
    for ch in ww:
        cur = cur + 1 if ch == '.' else 0; best = max(best, cur)
    best = min(best, h)
    gw[(h, dots, best)] += 1
print("gap words of doubling pairs: (h, |'.'|, max '.'-stretch) -> count")
for k, n in sorted(gw.items()): print("  ", k, n)
