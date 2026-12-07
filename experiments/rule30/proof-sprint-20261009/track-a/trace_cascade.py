"""Print a cascade from a seed integer (bit j-1 = x_j(0)): each diagonal d_k at its period, plus delta (half shift
XOR), freeze set Z_k = {d_k = d_(k-1) = 0} and unaligned part U_k = Z_k \ (Z_k + h), with |U_k|."""
import sys
sys.path.insert(0, '.')
from cascade_pairs import expand, minper, succ
def rot(x, P, k): M = (1 << P) - 1; k %= P; return ((x >> k) | (x << (P - k))) & M
def s(x, P): return f"{x:0{P}b}"[::-1]
def trace(seed, maxk=None, Pmax=256):
    w = seed.bit_length()
    bits = [(seed >> (w - 1 - k)) & 1 for k in range(w)]   # d_k(0) = x_(w-k)(0) = bit (w-k-1)
    assert bits[0] == 1
    A, pa, B, pb = 1, 1, 0, 1
    rows = [(0, 1, 1), ( -1, 0, 1)]
    print(f"seed {seed} width {w}")
    for k in range(1, w if maxk is None else maxk):
        bit = bits[k] if k < w else 0
        cands = succ(A, pa, B, pb)
        d, p = cands[bit]  # cands[0] has d(0)=0, cands[1] has d(0)=1
        assert (d & 1) == bit
        if p > Pmax: break
        P = max(p, pa); h = P >> 1
        x = expand(d, p, P); y = expand(A, pa, P); M = (1 << P) - 1
        Z = ~x & ~y & M; U = Z & ~rot(Z, P, h)
        dl = x ^ rot(x, P, h)
        print(f" k={k:2d} p={p:3d} (prev {pa:3d})  d={s(x,P)}")
        print(f"              delta={s(dl,P)}  Z={s(Z,P)}  U={s(U,P)} |Z|={Z.bit_count()} |U|={U.bit_count()}")
        B, pb, A, pa = A, pa, d, p
for seed in [int(a) for a in sys.argv[1:]]:
    trace(seed)
