"""Controls for reusing period3_fiber_probe's frontier on arbitrary words.

1. The rotated centre identity l = c' XOR (c OR r) holds on all 8 cells.
2. frontier_left == direct_left for every primitive word |u|<=8 and every
   column-minus-one input of length <= 8 (prior code checked only 001, 011).
3. End to end: every real finite row with support in [-d, d] (d<=5) whose
   centre trace matches a primitive rotation u^inf through time M keeps a
   nonempty certify_depth tree through time M, i.e. first_empty > M."""
import sys
from itertools import product

sys.path.insert(0, "..")
from eventual_period_probe import direct_center_trace
from period3_fiber_probe import certify_depth, direct_left, frontier_left

for l, c, r in product((0, 1), repeat=3):
    nxt = l ^ (c | r)
    assert l == nxt ^ (c | r)
print("control1 rotated identity: 8/8")

def primitive(w):
    p = len(w)
    return all(w[k:] + w[:k] != w for k in range(1, p) if p % k == 0)

words = [w for p in range(2, 9) for w in product((0, 1), repeat=p) if primitive(w) and 0 < sum(w) < p]
n = 0
for w in words:
    for length in range(1, 9):
        for vals in product((0, 1), repeat=length):
            assert frontier_left(w, vals) == direct_left(w, vals), (w, vals)
            n += 1
print(f"control2 frontier==direct: {len(words)} words, {n} inputs")

cache, checked = {}, 0
for d in range(0, 6):
    for s in range(1, 1 << (2 * d + 1)):
        y = [i - d for i in range(2 * d + 1) if s >> i & 1]
        c = direct_center_trace(30, y, 40)
        for p in range(2, 9):
            u = tuple(c[:p])
            if not primitive(u) or sum(u) in (0, p):
                continue
            M = next((t for t in range(len(c)) if c[t] != u[t % p]), len(c)) - 1
            if M < p:
                continue
            key = (u, d)
            if key not in cache:
                cache[key] = certify_depth(u, d, 512).first_empty_time
            fe = cache[key]
            assert fe is None or fe > M, (y, u, d, M, fe)
            checked += 1
print(f"control3 real rows never killed early: {checked} (row, p) pairs")
