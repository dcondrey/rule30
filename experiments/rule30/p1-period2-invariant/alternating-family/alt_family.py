"""Endpoint state and forced pair along (12)^k and (21)^k: is the state a window of a periodic sequence?"""
import sys
sys.path.insert(0, "experiments/rule30/p1-period2-invariant")
from psi_kernel import Endpoint, psi

def s(t): return "".join(map(str, t))

def least_period(seq):
    for p in range(1, len(seq) // 2 + 1):
        if all(seq[i] == seq[i + p] for i in range(len(seq) - p)):
            return p
    return None

for pat in ((1, 2), (2, 1)):
    print(f"=== source ({s(pat)})^k")
    D = {}        # reconstructed infinite diagonal sequence, if the window law holds
    prev_col = None
    pairs = []
    ok_diag = True
    for k in range(2, 61):
        W = pat * k
        e = Endpoint()
        for x in W: e.append(x)
        col, dia = tuple(e.column), tuple(e.diagonal)
        n = 2 * k
        # window hypothesis: dia == D[2k-4 : 4k-4]
        for i, v in enumerate(dia):
            idx = 2 * k - 4 + i
            if idx in D and D[idx] != v:
                ok_diag = False
            D[idx] = v
        if prev_col is not None:
            if col[2:] == prev_col:
                pairs.append(s(col[:2]))
            else:
                pairs.append("BREAK")
        prev_col = col
        if k <= 60 and k % 1 == 0:
            q, d = psi(W)
            kE2 = next((j for j, x in enumerate(d) if x != 0), len(d))
            kE3 = next((j for j, x in enumerate(d) if x != 1), len(d))
            print(f"k={k:2d} n={n:2d} kE(c2)={kE2:2d} kE(c3)={kE3:2d} Q={s(q)}")
    Dseq = [D[i] for i in range(min(D), max(D) + 1)]
    print("diagonal window law holds:", ok_diag, "| D length", len(Dseq), "least period", least_period(Dseq))
    print("D head:", " ".join(s(Dseq[i:i+4]) for i in range(0, 64, 4)))
    print("column prepend pairs (k=2->3 ...):", " ".join(pairs))
    print("pair sequence least period:", least_period(pairs), "| preperiod scan:", [least_period(pairs[t:]) for t in range(0, 8)])
