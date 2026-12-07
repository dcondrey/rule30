"""Actual admissible gap words at half-period h: reachable pairs (z, y) = (d_(j-2), d_(j-1)) with period(y) = h that
double at j (|{y = z = 0}| odd over a period).  Gap word on Z/h: '.' off T = {y OR z = 1}, 'T1' where y = 1, 'T0' where
y = 0, z = 1.  Also decodes an exact-length witness of gap_exact_h.py at R, h for comparison."""
import sys
sys.path.insert(0, '.')
from collections import Counter
from cascade_pairs import expand, minper, succ
h = int(sys.argv[1]); E = h.bit_length() - 1
start = (1, 1, 0, 1); seen = {start}; stack = [start]
while stack:
    st = stack.pop(); A_, pa, B_, pb = st
    for d, p in succ(A_, pa, B_, pb):
        if p > h: continue
        n = (d, p, A_, pa)
        if n not in seen: seen.add(n); stack.append(n)
M = (1 << h) - 1
def canon(word):   # rotation-canonical
    return min(word[i:] + word[:i] for i in range(len(word)))
words = set()
for (A_, pa, B_, pb) in seen:
    if pa != h: continue
    y = expand(A_, pa, h); z = expand(B_, pb, h)
    Z = ~y & ~z & M
    if Z.bit_count() % 2 == 0: continue
    w = tuple('.' if not ((y | z) >> t) & 1 else ('T1' if (y >> t) & 1 else 'T0') for t in range(h))
    words.add(canon(w))
print(f"h={h}: {len(words)} admissible gap words up to rotation")
runs = Counter()
for w in sorted(words):
    s = ' '.join(w)
    print("  ", s)
    # gap-length multiset
    idx = [i for i, c in enumerate(w) if c != '.']
    gaps = tuple(sorted(((idx[(k+1) % len(idx)] - idx[k]) % h) or h for k in range(len(idx))))
    runs[gaps] += 1
print("gap-length multisets:", sorted(runs.items()))
