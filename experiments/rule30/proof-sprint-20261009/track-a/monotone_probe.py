"""Along every reachable edge (y,x)->(x,x') with period(x)=period(x')=P>=8 (in-run step), test monotonicity of
candidate potentials of the pair.  Reports, per quantity, counts of (decrease, equal, increase)."""
import sys
sys.path.insert(0, '.')
from collections import Counter, defaultdict
from cascade_pairs import expand, minper, succ
E = int(sys.argv[1]); cap = 1 << E
start = (1, 1, 0, 1); seen = {start}; stack = [start]; adj = defaultdict(list)
while stack:
    st = stack.pop(); A_, pa, B_, pb = st
    for d, p in succ(A_, pa, B_, pb):
        if p > cap: continue
        n = (d, p, A_, pa); adj[st].append(n)
        if n not in seen: seen.add(n); stack.append(n)
def rot(x, P, k): M = (1 << P) - 1; k %= P; return ((x >> k) | (x << (P - k))) & M
def quantities(A_, pa, B_, pb):
    P = pa; h = P >> 1; M = (1 << P) - 1
    x = expand(A_, pa, P); y = expand(B_, pb, P)
    Z = ~x & ~y & M; U = Z & ~rot(Z, P, h)
    dx = x ^ rot(x, P, h); dy = y ^ rot(y, P, h)
    Vx = dx.bit_count() // 2; Vy = dy.bit_count() // 2
    Aset = (~dx & ~dy & M).bit_count() // 2
    tog_x = (x ^ rot(x, P, 1)).bit_count()     # toggles of x = |Z_prev|
    runs_dx = (dx ^ rot(dx, P, 1)).bit_count() // 2   # toggles of delta_x over h = |U_prev|
    ones_x = x.bit_count(); ones_y = y.bit_count()
    agree = (~(x ^ y) & M).bit_count()
    return dict(Z=Z.bit_count(), U=U.bit_count(), Vx=Vx, Vy=Vy, VxUVy=(dx | dy).bit_count() // 2, A=Aset, tog_x=tog_x,
                runs_dx=runs_dx, ones_x=ones_x, ones_y=ones_y, agree_xy=agree, ones_x_plus_y=ones_x + ones_y)
res = defaultdict(Counter); nedges = 0
for u in seen:
    if u[1] < 8 or u[3] != u[1]: continue
    qu = quantities(*u)
    for v in adj[u]:
        if v[1] != u[1]: continue
        nedges += 1
        qv = quantities(*v)
        for k in qu:
            d = qv[k] - qu[k]
            res[k]['dec' if d < 0 else 'eq' if d == 0 else 'inc'] += 1
print(f"in-run edges (P>=8, equal->equal): {nedges}")
for k, c in res.items(): print(f"  {k:14s} {dict(c)}")
