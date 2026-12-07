import sys
sys.path.insert(0, '.')
from collections import defaultdict
from cascade_pairs import expand, succ
from run_structure_probe_lib import sierp, ordp, ord_div
E = 6; cap = 1 << E
start = (1, 1, 0, 1); seen = {start}; stack = [start]; adj = defaultdict(list)
while stack:
    st = stack.pop(); A_, pa, B_, pb = st
    for d, p in succ(A_, pa, B_, pb):
        if p > cap: continue
        n = (d, p, A_, pa); adj[st].append(n)
        if n not in seen: seen.add(n); stack.append(n)
shown = 0
for s in seen:
    A_, pa, B_, pb = s
    if pa != 64 or pb != 32: continue
    ext = [v for v in adj[s] if v[1] == 64]
    if not ext: continue
    dj = expand(A_, 64, 64); djm1 = expand(B_, 32, 64); dj1 = expand(ext[0][0], 64, 64)
    print("d_j     ", f"{dj:064b}")
    print("d_(j-1) ", f"{djm1:064b}", "ord_A64", ordp(djm1, 64), ord_div(djm1, 64), "ord_A32", ordp(B_ if pb == 32 else expand(B_, pb, 32), 32), ord_div(expand(B_, pb, 32), 32))
    print("d_(j+1) ", f"{dj1:064b}", "ord", ordp(dj1, 64), ord_div(dj1, 64), "weight", dj1.bit_count())
    # e_{j+1} on Z/32
    e = [((dj1 >> t) & 1) ^ ((dj1 >> (t + 32)) & 1) for t in range(32)]
    eint = sum(b << t for t, b in enumerate(e))
    print("e_(j+1) ", ''.join(map(str, e)), "ord_A32", ordp(eint, 32), ord_div(eint, 32))
    phi = [e[(t + 1) % 32] ^ e[t] for t in range(32)]
    one_plus = [1 ^ ((djm1 >> t) & 1) for t in range(32)]
    print("Delta e ", ''.join(map(str, phi)))
    print("1+d_j-1 ", ''.join(map(str, one_plus)), "equal:", phi == one_plus)
    shown += 1
    if shown >= 2: break
