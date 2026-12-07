"""Check three external claims (2026-10-03): Rule 210 left half-plane driven by (10)^inf from the empty
seed keeps its one-time pin l(t) = w(t+1) forever; the sheared defect D_k(t) = E_{k+p}(t+p) XOR E_k(t)
obeys D_k(t+1) = D_{k-2} XOR (1-E_k)D_{k-1} XOR (1-E_{k-1})D_k XOR D_{k-1}D_k (all 64 assignments), with
the singleton example at times 1 and 5; and fixed left diagonals of a driven LHP are eventually periodic
with power-of-two period under a random (nonperiodic) drive. Writes reset_audit_check.json."""
import json, random
from itertools import product
import numpy as np
def lhp(rule, drive, L, T):
    W = len(L); off = T + W + 4; x = np.zeros(off + 2, dtype=np.uint8)
    for i, b in enumerate(L): x[off - W + i] = b
    rows = []
    for t in range(T):
        x[off] = drive[t]; rows.append(x.copy())
        n = x.copy()
        for j in range(1, off):
            a, b, c = int(x[j-1]), int(x[j]), int(x[j+1])
            n[j] = a ^ (b | c) if rule == 30 else a ^ ((1 - b) & c) if False else (a ^ ((1-b) * c)) if rule == 210 else 0
        n[off] = 0; x = n
    return rows, off
# Rule 210: f(a,b,c) = a XOR ((1-b) c)? check against rule number 210 = 11010010: 111->1,110->1,101->0,100->1,011->0,010->0,001->1,000->0
f210 = lambda a, b, c: (210 >> (4*a + 2*b + c)) & 1
ok210 = all(f210(a, b, c) == (a ^ ((1 - b) * c)) for a, b, c in product((0, 1), repeat=3))
T = 400; w = [(1, 0)[t % 2] for t in range(T + 1)]
rows, off = lhp(210, w, [0], T)
pin_holds = all(int(rows[t][off - 1]) == w[t + 1] for t in range(T) if w[t] == 1)
# sheared defect identity on all 64 assignments (E_{k-2},E_{k-1},E_k and their shifted partners)
F = lambda a, b, z: a ^ (b | z)
ok_sheared = True
for a, b, z, a2, b2, z2 in product((0, 1), repeat=6):
    Dm2, Dm1, D0 = a ^ a2, b ^ b2, z ^ z2
    lhs = F(a, b, z) ^ F(a2, b2, z2)
    ok_sheared &= lhs == (Dm2 ^ ((1 - z) * Dm1) ^ ((1 - b) * D0) ^ (Dm1 * D0))
# singleton rows at t=1 and t=5, cells (-2,-1,0) and updated cell at -1
x = {0: 1}; snap = {}
for t in range(7):
    if t in (1, 5): snap[t] = (x.get(-2, 0), x.get(-1, 0), x.get(0, 0))
    if t in (2, 6): snap[f"upd{t}"] = x.get(-1, 0)
    lo, hi = min(x), max(x); x = {j: v for j in range(lo - 1, hi + 2) if (v := x.get(j - 1, 0) ^ (x.get(j, 0) | x.get(j + 1, 0)))}
# fixed diagonals under random drive: E_k(t) = x_{k-t}(t) (physical), W=0 left row {-1}, k fixed, periodic?
rng = random.Random(2); T2 = 3000; drive = [rng.getrandbits(1) for _ in range(T2 + 1)]
rows, off = lhp(30, drive, [1], T2)
def eventual(seq):
    s = np.array(seq, dtype=np.uint8); n = len(s); p = 1
    while p <= 256 and 4 * p + 256 <= n:
        bad = np.nonzero(s[p:] != s[:-p])[0]; rho = 0 if len(bad) == 0 else int(bad[-1]) + 1
        if n - rho >= max(4 * p, 256): return (rho, p)
        p *= 2
    return None
per = {k: eventual([int(rows[t][off + k - t - 1]) for t in range(max(k + 1, 0), T2)]) for k in (5, 20, 50, 100, 200)}
out = dict(rule210_formula=ok210, rule210_pin_holds_to_400=pin_holds, sheared_identity_64=ok_sheared,
           singleton_t1=snap[1], singleton_t5=snap[5], updated_minus1_at_2_and_6=(snap["upd2"], snap["upd6"]),
           fixed_diagonals_random_drive={k: v for k, v in per.items()})
print(out); json.dump(out, open("reset_audit_check.json", "w"), default=str)
