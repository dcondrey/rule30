import sys
sys.path.insert(0, '.')
from cascade_pairs import expand, minper, succ
E = 5; cap = 1 << E
start = (1, 1, 0, 1)
seen = {start}; stack = [start]; parent = {start: None}
while stack:
    st = stack.pop(); A, pa, B, pb = st
    for d, p in succ(A, pa, B, pb):
        if p > cap: continue
        n = (d, p, A, pa)
        if n not in seen:
            seen.add(n); parent[n] = st; stack.append(n)
def w(x, p, P): return f"{expand(x,p,P):0{P}b}"[::-1]   # time runs left to right
for P in (2, 4, 8):
    print(f"=== pairs with pa={P} (b above, a below, time left->right) ===")
    for (A, pa, B, pb) in sorted(seen):
        if pa == P:
            s = expand(A, pa, P) | expand(B, pb, P)
            Da = expand(A,pa,P) ^ ((expand(A,pa,P) >> (P//2)) | ((expand(A,pa,P) & ((1<<(P//2))-1)) << (P//2)))
            print(f"pb={pb}  b={w(B,pb,P)}  a={w(A,pa,P)}  a|b={w(s,P,P)} per={minper(s,P)}  da={w(expand(A,pa,P)^((expand(A,pa,P)>>1)|((expand(A,pa,P)&1)<<(P-1))),P,P)}")
