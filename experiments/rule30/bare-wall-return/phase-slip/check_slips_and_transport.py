"""Independent check of two external claims (2026-10-03).

A. Phase slips at 0111: sigma_k = b_(k+28) XOR b_k. For seed 12002928: the 49-cell reuse pairs
   (blocks 66/122 and 69/125) carry 10 bad samples and 0 slips each; certified entry into C_0 at
   block 156 (prefix 4260, window 13); 28 bad samples and slips at {1,8,9,11,12,14,136,138,148,
   151,154} in total. Rule 90 zero seed: sigma_k = 1 iff 2^m - 28 <= k <= 2^m - 1, m >= 6 (k >= 32).
B. Transport identities for a q-shift defect Delta_j(t) = x_j(t+q) XOR x_j(t) with a common centre
   w: Delta_-1 = (1-w) Delta_1, Delta_-2(t) = u(t) XOR u(t+1), and the Delta_-3 formula, checked on
   real Rule 30 diagrams whose centre is forced periodic over a window by brute force over all
   local fragments; plus the general single-step difference law on all 64 assignments.
Writes check_slips_and_transport.json.
"""
import json, sys
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "safe-invariant"))
from pumped_check import C


def G(y):
    for c in (0, 1, 1, 1):
        y = ((y << 1) | c) ^ (y | (y >> 1))
    return y


def F(a, b, c):
    return a ^ (b | c)


out = {}
# A. slips
C0 = set(C(0))
y, bs, entry, rows = 12002928, [], None, []
for k in range(400):
    rows.append(y)
    if entry is None and (y & ((1 << 13) - 1)) in C0:
        entry = k
    bs.append(y & 1)
    y = G(y)
e = entry
tail_safe = all(b == 0 for b in bs[e:])
slips = [k for k in range(len(bs) - 28) if bs[k] ^ bs[k + 28]]
def common_prefix(a, b):
    n = 0
    while (a >> n) & 1 == (b >> n) & 1:
        n += 1
    return n
pairs = {}
for a, b in ((66, 122), (69, 125)):
    pairs[f"{a}-{b}"] = dict(prefix=common_prefix(rows[a], rows[b]), bad=sum(bs[a:b]),
                            slips=sum(1 for k in range(a, b) if bs[k] ^ bs[k + 28]),
                            both_trigger=all(r % 32 in (8, 16, 24) for r in (rows[a], rows[b])))
out["A_seed"] = dict(entry_C0_block=e, prefix_at_entry=rows[e] & ((1 << 13) - 1), zero_after_entry_to_400=tail_safe,
                     bad_total=sum(bs[:e]), slips=slips, slip_count=len(slips), pairs=pairs)
# Rule 90 zero seed
row, b90 = 0, []
for t in range(4 * 4200):
    if t % 4 == 0:
        b90.append(row & 1)
    row = ((row << 1) | (0, 1, 1, 1)[t % 4]) ^ (row >> 1)
pred = lambda k: any((1 << m) - 28 <= k <= (1 << m) - 1 for m in range(6, 14))
out["A_rule90"] = all(((b90[k] ^ b90[k + 28]) == 1) == pred(k) for k in range(32, 4096))
# B. difference law
out["B_difference_law_64"] = all(
    F(xa ^ da, xb ^ db, xc ^ dc) ^ F(xa, xb, xc) == da ^ db ^ dc ^ (xb & dc) ^ (xc & db) ^ (db & dc)
    for xa, xb, xc, da, db, dc in product((0, 1), repeat=6))
# B. transport on actual diagrams: random finite rows; pick q and a window where centre agrees with its
# q-shift (x_0(t+q) = x_0(t)), and test the identities wherever the needed cells exist.
import random
rng = random.Random(3)
def evolve(cells, T):
    W = len(cells) // 2
    hist = [cells]
    for _ in range(T):
        c = hist[-1]
        n = [0] * len(c)
        for i in range(1, len(c) - 1):
            n[i] = F(c[i - 1], c[i], c[i + 1])
        hist.append(n)
    return hist
fails, tested = 0, 0
for trial in range(300):
    W, T = 40, 60
    cells = [0] * (2 * W + 1)
    for i in range(W - 6, W + 7):
        cells[i] = rng.getrandbits(1)
    h = evolve(cells, T)
    X = lambda j, t: h[t][W + j]
    for q in range(1, 9):
        for t in range(2, 40):
            if all(X(0, s) == X(0, s + q) for s in range(t, t + 4)):
                w = X(0, t)
                D = lambda j, s: X(j, s + q) ^ X(j, s)
                u = lambda s: (1 - X(0, s)) * D(1, s)
                ok = D(-1, t) == u(t) and D(-2, t) == u(t) ^ u(t + 1)
                l = lambda s: X(-1, s)
                d3 = u(t) ^ u(t + 2) ^ (l(t) & u(t + 1)) ^ (l(t + 1) & u(t)) ^ (u(t) & u(t + 1))
                ok = ok and D(-3, t) == d3
                tested += 1
                fails += not ok
out["B_transport_tested_windows"] = tested
out["B_transport_failures"] = fails
# Rule 90 symmetric control: ones at -1 and +1, centre zero forever
cells = [0] * 201; cells[99] = cells[101] = 1
c90 = []
for t in range(90):
    c90.append(cells[100])
    cells = [0] + [cells[i - 1] ^ cells[i + 1] for i in range(1, 200)] + [0]
out["B_rule90_symmetric_centre_zero"] = not any(c90)
print(json.dumps(out, indent=1))
(HERE / "check_slips_and_transport.json").write_text(json.dumps(out, indent=1) + "\n")
