"""Structure of runs with a length-0 predecessor (R0 runs) in the (e, mu) coordinates of LEMMA_M_NOTES.md section 7.
For every R0 run at period P (p_(j-2) = q, p_(j-1) = h = 2q, p_j = P = 2h, p_(j-1) exact with complementary halves at h),
prints per level k >= j-1: the gap word, e_k = d_k + tau d_k, mu_k = d_k on the d_j = 0 track, Phi_k = Delta e_(k+1),
S_k = e_k + tau' e_k (quarter-coset sum), ord(d_k).  Usage: python r0_structure.py E [maxprint]"""
import sys
from collections import defaultdict, Counter
from cascade_pairs import expand, succ, minper
from run_structure_probe_lib import ord_div
E = int(sys.argv[1]); cap = 1 << E; maxprint = int(sys.argv[2]) if len(sys.argv) > 2 else 4
start = (1, 1, 0, 1); seen = {start}; stack = [start]; adj = defaultdict(list)
while stack:
    st = stack.pop(); A_, pa, B_, pb = st
    for d, p in succ(A_, pa, B_, pb):
        if p > cap: continue
        n = (d, p, A_, pa); adj[st].append(n)
        if n not in seen: seen.add(n); stack.append(n)
def bits(x, L): return ''.join('1' if (x >> t) & 1 else '0' for t in range(L))
def word(x, P): return [(x >> t) & 1 for t in range(P)]
runs = []
for s in seen:
    A_, pa, B_, pb = s                      # (d_j, p_j, d_(j-1), p_(j-1))
    if pa < 8 or pb != pa // 2: continue
    # need the level below: find predecessor states (d_(j-1), p, d_(j-2), p') with p_(j-2) = pa/4 (length-0 predecessor)
    preds = [(B_, pb, C_, pc) for (X, px, C_, pc) in seen if X == B_ and px == pb and pc == pb // 2 and (B_, pb, C_, pc) in adj and s in adj[(B_, pb, C_, pc)]]
    if not preds: continue
    P = pa
    def walk(path):
        ext = [v for v in adj[path[-1]] if v[1] == P]
        if not ext: runs.append((preds[0], path)); return
        for v in ext: walk(path + [v])
    walk([s])
print(f"E={E}: {len(runs)} R0 runs (period >= 8, length-0 predecessor)")
lens = Counter((r[1][0][1], len(r[1])) for r in runs)
print("  (P, run length incl. level j) counts:", sorted(lens.items()))
shown = Counter()
for pred, path in runs:
    P = path[0][1]; h = P // 2; q = h // 2
    if shown[P] >= maxprint: continue
    shown[P] += 1
    dj1 = word(expand(pred[0], pred[1], P), P); dj2 = word(expand(pred[2], pred[3], P), P)
    levels = [dj2, dj1] + [word(expand(x[0], x[1], P), P) for x in path]
    # gap word on Z/h
    y, z = dj1, dj2
    gap = ''.join('1' if y[t] else ('0' if z[t] else '.') for t in range(h))
    lowgap = ''.join('1' if z[t] else ('0' if (y[t] ^ y[(t + 1) % P]) else '.') for t in range(q))
    rho = [levels[2][t] for t in range(h)]
    print(f"\nP={P} run length {len(path)}  lower word G (Z/q): {lowgap}   gap word (Z/h): {gap}")
    for i, d in enumerate(levels):
        k = i - 2  # level relative to j
        e = [d[t] ^ d[t + h] for t in range(h)]
        mu = [d[t + rho[t] * h] for t in range(h)]
        S = [e[t] ^ e[(t + q) % h] for t in range(q)]
        dint = sum(b << t for t, b in enumerate(d))
        print(f"  k=j{k:+d}: e={''.join(map(str, e))} mu={''.join(map(str, mu))} S={''.join(map(str, S))} ord={ord_div(dint, P)} |e|={sum(e)} |mu|={sum(mu)}")
