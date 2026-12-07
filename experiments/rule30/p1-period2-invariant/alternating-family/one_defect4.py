import sys
sys.path.insert(0, "experiments/rule30/p1-period2-invariant")
from psi_kernel import Endpoint
def s(t): return "".join(map(str, t))
def state(W):
    e = Endpoint()
    for x in W: e.append(x)
    return tuple(e.column), tuple(e.diagonal)
for a in (5, 10, 20):
    dias = {b: state((1, 2) * a + (2,) + (1, 2) * b)[1] for b in range(0, a + 40)}
    print(f"a={a}: for b>=a, shift sigma with dia(b+1)[:L-sigma]==dia(b)[sigma:] (L=len dia(b)); 'stable' = prefix-stable")
    out = []
    for b in range(a, a + 36):
        L = len(dias[b])
        found = [sig for sig in range(0, 7) if dias[b + 1][: L - sig] == dias[b][sig:]]
        out.append(f"b={b}:{found if found else '-'}")
    print("  " + " ".join(out))
    # how many leading symbols of dia(b) are preserved (as a prefix) in dia(b+1), and how many trailing symbols of dia(b) reappear shifted by 2?
    pres = []
    for b in range(a, a + 36):
        L = len(dias[b]); nxt = dias[b + 1]
        p = 0
        while p < L and nxt[p] == dias[b][p]: p += 1
        q = 0
        while q < L - 2 and nxt[L - 2 - 1 - q + 2] == dias[b][L - 1 - q]: q += 1   # tail of dia(b) at positions shifted by +2 in dia(b+1)? (young end)
        pres.append(f"{b}:{p}/{L}")
    print("  preserved prefix length / L: " + " ".join(pres))
a = 5
for b in range(4, 10):
    col, dia = state((1, 2) * a + (2,) + (1, 2) * b)
    print(f"a=5 b={b} dia={s(dia)}")
for k in range(9, 12):
    col, dia = state((1, 2) * k)
    print(f"pure k={k} dia={s(dia)}")
