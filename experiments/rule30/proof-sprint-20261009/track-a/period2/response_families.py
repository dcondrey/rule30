"""Are all responses shifts of one sequence? Complexity to n = 60, densities, and factor membership in h_0.
For every seed of width w: response to horizon S (even-time samples), burn-in discarded; p(n) for n in (20, 40, 60);
density; whether its window [burn, burn + 400) occurs as a factor of h_0 (first N0 samples); 2-kernel of h_0 after a
burn-in of 2000 (automaticity test without transient contamination). Usage: response_families.py w S burn N0"""
import sys
from cone import step
w, S, burn, N0 = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
def response(y, S):
    R = (y << 1); h = []
    for t in range(2 * S):
        if t % 2 == 0: h.append((R >> 1) & 1)
        R = step(R, (t + 1) % 2)
    return h
def pn(seq, n):
    seen = set(); v = 0; m = (1 << n) - 1
    for i, b in enumerate(seq):
        v = ((v << 1) | b) & m
        if i >= n - 1: seen.add(v)
    return len(seen)
h0 = response(0, N0)
Wn = 400
fac = set()
v = 0; m = (1 << Wn) - 1
for i, b in enumerate(h0):
    v = ((v << 1) | b) & m
    if i >= Wn - 1: fac.add(v)
print(f"h_0: {N0} samples, {len(fac)} distinct factors of length {Wn}; p(n) for n = 20, 40, 60 after burn-in 2000: "
      f"{[pn(h0[2000:], n) for n in (20, 40, 60)]}; density {sum(h0)/len(h0):.5f}")
hb = h0[2000:]
for k in (2, 3):
    sizes = []
    for d in range(1, 7):
        q = k ** d; M = (len(hb) // q) - 1
        if M < 100: break
        sizes.append(len({tuple(hb[r::q][:M]) for r in range(q)}))
    print(f"  k = {k} kernel sizes after burn-in, depth 1..{len(sizes)}: {sizes}")
groups = {}
for y in range(1 << w):
    h = response(y, S)
    tail = h[burn:]
    ps = tuple(pn(tail, n) for n in (20, 40, 60))
    win = 0
    for b in tail[:Wn]: win = (win << 1) | b
    inh0 = win in fac
    dens = round(sum(tail) / len(tail), 3)
    key = (ps, inh0, dens)
    groups[key] = groups.get(key, 0) + 1
print(f"width {w}, horizon {S}, burn-in {burn}: groups by (p(20), p(40), p(60)), window-of-{Wn} occurs in h_0, density -> count")
for key, n in sorted(groups.items(), key=lambda kv: -kv[1])[:14]:
    print(f"  {key}: {n}")
