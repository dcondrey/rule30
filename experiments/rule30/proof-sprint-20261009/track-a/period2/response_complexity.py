"""Factor complexity of the response h_R(s) = x_1(2s) of every seed of width w to the alternating drive (phase 0),
after a transient, and the k-kernel size of h_0.
Part 1: for all seeds of width w, horizon S even-time samples, p(n) over the last S - burn samples at n = 8, 12, 16,
20, compared with 3n and with the no-11 maximum F(n+2); classification: periodic (p(n) <= n at n = 20),
linear-like (p(20) <= 120), other.
Part 2: k-kernel of h_0 for k = 2, 3, 5, 7: number of distinct subsequences h(k^d n + r), r < k^d, compared on their
first M terms, for d = 1..D. A finite 2-kernel would make h_0 2-automatic.
Usage: response_complexity.py w S burn N0 D"""
import sys, math
from cone import step
w, S, burn, N0, D = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
def response(y, S):
    R = (y << 1) | 0; h = []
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
fib = [1, 1]
for _ in range(30): fib.append(fib[-1] + fib[-2])
cls = {}; examples = {}
prof = {}
for y in range(1 << w):
    h = response(y, S)[burn:]
    ps = tuple(pn(h, n) for n in (8, 12, 16, 20))
    if ps[3] <= 20: c = "periodic"
    elif ps[3] <= 120: c = "linear-like"
    elif ps[3] <= 2000: c = "intermediate"
    else: c = "high"
    cls[c] = cls.get(c, 0) + 1
    prof.setdefault(c, {})
    prof[c][ps] = prof[c].get(ps, 0) + 1
print(f"width {w}, {1 << w} seeds, horizon {S} even-time samples, first {burn} discarded: classes {cls}")
for c in prof:
    top = sorted(prof[c].items(), key=lambda kv: -kv[1])[:6]
    print(f"  {c}: most common (p(8), p(12), p(16), p(20)) profiles -> count: {top}")
print(f"  reference: 3n = (24, 36, 48, 60); no-11 maximum F(n+2) = ({fib[10]}, {fib[14]}, {fib[18]}, {fib[22]})")
h0 = response(0, N0)
print(f"h_0 to {N0} samples; k-kernel sizes (distinct subsequences h(k^d n + r) compared on their first {N0 // 7**D} terms):")
for k in (2, 3, 5, 7):
    sizes = []
    for d in range(1, D + 1):
        q = k ** d; M = N0 // q
        if M < 50: break
        subs = {tuple(h0[r::q][:M]) for r in range(q)}
        sizes.append(len(subs))
    print(f"  k = {k}: kernel sizes by depth d = 1..{len(sizes)}: {sizes} (q = k^d residues: {[k**d for d in range(1, len(sizes)+1)]})", flush=True)
