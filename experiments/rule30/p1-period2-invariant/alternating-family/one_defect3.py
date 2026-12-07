"""Settled regime of (12)^a 2 (12)^b: shift law failures, D12 factor test, column pair sequence, per-a periodicity of kE in b."""
import sys
from collections import Counter
sys.path.insert(0, "experiments/rule30/p1-period2-invariant")
from psi_kernel import Endpoint, psi
def s(t): return "".join(map(str, t))
def state(W):
    e = Endpoint()
    for x in W: e.append(x)
    return tuple(e.column), tuple(e.diagonal)
def kE(d):
    return (next((j for j, x in enumerate(d) if x != 0), len(d)), next((j for j, x in enumerate(d) if x != 1), len(d)))
def least_period(seq, maxp=None):
    for p in range(1, (maxp or len(seq) // 2) + 1):
        if all(seq[i] == seq[i + p] for i in range(len(seq) - p)):
            return p
    return None
D12 = "0303030003120311123003232120" * 20
pairs12 = "03 03 03 00 13 02 13 11 32 00 23 23 21 00".split()
A_MAX, B_MAX = 40, 95
print("a | shift-law failures at b>=a | first b with dia a factor of D12 | settled col pairs match pure sequence (rotation) | kE(b>=a) period in b | max kE over b | max kE b>=a")
for a in range(2, A_MAX + 1):
    dias, cols, kes = {}, {}, {}
    for b in range(0, B_MAX + 1):
        W = (1, 2) * a + (2,) + (1, 2) * b
        cols[b], dias[b] = state(W)
        kes[b] = max(kE(psi(W)[1]))
    fails = [b for b in range(a, B_MAX) if dias[b + 1][: len(dias[b]) - 2] != dias[b][2:]]
    first_factor = next((b for b in range(0, B_MAX + 1) if s(dias[b]) in D12), None)
    pairs = [s(cols[b][:2]) for b in range(a + 1, B_MAX + 1)]
    pp = least_period(pairs, 28)
    rot = None
    if pp == 14:
        for r in range(14):
            if pairs[:14] == (pairs12[r:] + pairs12[:r]):
                rot = r
    kseq = [kes[b] for b in range(a, B_MAX + 1)]
    kper = least_period(kseq, 40)
    print(f"{a:2d} | {fails[:6]}{'...' if len(fails) > 6 else ''} ({len(fails)}) | {first_factor} | period {pp}, rotation {rot} | {kper} | {max(kes.values())} | {max(kseq)}")
