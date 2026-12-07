"""One-defect alternating family W = (12)^a 2 (12)^b: is the endpoint state still a window of a periodic sequence,
is the prepend law intact after the defect, and how large is the forced-step cut run k_E?"""
import sys
sys.path.insert(0, "experiments/rule30/p1-period2-invariant")
from psi_kernel import Endpoint, psi

def s(t): return "".join(map(str, t))

def state(W):
    e = Endpoint()
    for x in W: e.append(x)
    return tuple(e.column), tuple(e.diagonal)

# the two period-28 sequences of the pure families, as strings repeated
def infinite_D(pat, reps=12):
    D = {}
    for k in range(2, 40):
        col, dia = state(pat * k)
        for i, v in enumerate(dia):
            D[2 * k - 4 + i] = v
    seq = [D[i] for i in range(min(D), max(D) + 1)]
    per = 28
    base = seq[:per]
    return s(base * reps), s(base)

D12, base12 = infinite_D((1, 2))
D21, base21 = infinite_D((2, 1))
print("D12 period block", base12, "| D21 period block", base21)
print("D21 is a rotation of D12:", s(base21) in s(base12 * 2))

def window_phase(dia, Dstr):
    """position of dia inside the doubled period string (phase mod 28), or None"""
    t = s(dia)
    i = Dstr.find(t)
    return None if i < 0 else i % 28

def kE(d):
    return (next((j for j, x in enumerate(d) if x != 0), len(d)), next((j for j, x in enumerate(d) if x != 1), len(d)))

pairs12 = "03 03 03 00 13 02 13 11 32 00 23 23 21 00".split()

print("\n=== W = (12)^a 2 (12)^b : diagonal in D12? phase; column prepend law after the defect; kE")
maxkE = {}
rows = []
for a in range(2, 25):
    for b in range(0, 25):
        W = (1, 2) * a + (2,) + (1, 2) * b
        col, dia = state(W)
        ph = window_phase(dia, D12)
        ph21 = window_phase(dia, D21)
        n = len(W)
        q, d = psi(W)
        k2, k3 = kE(d)
        # prepend law after the defect: compare with the state one period earlier (b-1)
        law = ""
        if b >= 1:
            colp, _ = state((1, 2) * a + (2,) + (1, 2) * (b - 1))
            law = "prepend" if col[2:] == colp else "BREAK"
        rows.append((a, b, n, ph, ph21, k2, k3, law, s(col[:6])))
        key = (a, b)
        maxkE[key] = max(k2, k3)
# summary
in12 = sum(1 for r in rows if r[3] is not None); in21 = sum(1 for r in rows if r[4] is not None)
print(f"{len(rows)} words; diagonal is a factor of D12 in {in12}, of D21 in {in21}")
brk = [(r[0], r[1]) for r in rows if r[7] == "BREAK"]
print("prepend-law breaks (a,b):", brk[:30], "..." if len(brk) > 30 else "", "count", len(brk))
print("max kE over family:", max(maxkE.values()), "argmax", [k for k, v in maxkE.items() if v == max(maxkE.values())][:10])
print("kE histogram:", sorted(__import__('collections').Counter(maxkE.values()).items()))
print("\nsample rows a,b,n,phase12,phase21,kE2,kE3,law,col[:6]:")
for r in rows:
    if r[0] in (2, 5, 10, 20) and r[1] in (0, 1, 2, 3, 5, 10, 20, 24):
        print(r)
# does the phase after the defect depend only on (a mod 14, b mod 14)?
from collections import defaultdict
ph_by = defaultdict(set)
for r in rows:
    ph_by[(r[0] % 14, r[1] % 14)].add((r[3], r[4]))
print("\nphase determined by (a mod 14, b mod 14):", all(len(v) == 1 for v in ph_by.values()), "| classes with >1 phase:", sum(1 for v in ph_by.values() if len(v) > 1))
kE_by = defaultdict(set)
for r in rows:
    kE_by[(r[0] % 14, r[1] % 14)].add((r[5], r[6]))
print("kE determined by (a mod 14, b mod 14):", all(len(v) == 1 for v in kE_by.values()), "| classes with >1 value:", sum(1 for v in kE_by.values() if len(v) > 1))
kE_by28 = defaultdict(set)
for r in rows:
    kE_by28[(r[0] % 28, r[1] % 28)].add((r[5], r[6]))
print("kE determined by (a mod 28, b mod 28):", all(len(v) == 1 for v in kE_by28.values()))
