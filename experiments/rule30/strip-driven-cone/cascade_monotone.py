"""Period monotonicity along the diagonal cascade, checked on every seed of width at most WMAX with uncapped periods.

The cascade d_k(t+1) = d_k(t) XOR (d_(k-1)(t) OR d_(k-2)(t)), d_0 = 1, d_(-1) = 0, d_k(0) = x_(w-k)(0), is walked
as a binary tree of depth WMAX - 1 (one node per seed prefix), each diagonal held as its minimal period as an
integer.  At every edge the child's exact minimal period is compared with the parent's; the number of edges on
which it decreases is reported, with the largest period met at each depth and the number of distinct (period of
d_k, period of d_(k-1)) pairs.  Section 7 of RESULTS.md uses "periods never decrease along the cascade" to identify
the automaton's reachable set R_E with the strips of exponent at most E; this is the uncapped per-seed check of
that statement, complementary to the transition count of bfs_exponent_int.py (every cascade whose periods stay at
most 2^E, at every width).
Usage: uv run --no-project python cascade_monotone.py WMAX   -> prints, writes cascade_monotone.json
"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))


def expand(x, p, L):
    while p < L:
        x |= x << p; p <<= 1
    return x


def successor(A, pa, B, pb, bit):
    """(d_k, d_(k-1)) = (A, B) with minimal periods pa, pb -> (d_(k+1), its minimal period)"""
    L = pa if pa > pb else pb
    s = expand(A, pa, L) | expand(B, pb, L)
    sigma = s.bit_count() & 1
    P = L << 1 if sigma else L
    s = expand(s, L, P); M = (1 << P) - 1
    px = s; sh = 1
    while sh < P:
        px ^= (px << sh) & M; sh <<= 1
    d = ((px << 1) & M) ^ (M if bit else 0)
    p = P
    while p > 1:
        h = p >> 1
        if (d & ((1 << h) - 1)) != (d >> h) & ((1 << h) - 1):
            break
        p = h
    return d & ((1 << p) - 1), p


def main():
    WMAX = int(sys.argv[1])
    drops = 0; maxper = [1] * WMAX; pairs = set(); nodes = 0
    t0 = time.time()
    stack = [(1, 1, 0, 1, 0)]                      # A, pa, B, pb, depth k (strip of a width-(k+1) seed)
    while stack:
        A, pa, B, pb, k = stack.pop()
        nodes += 1
        pairs.add((pa, pb))
        if k + 1 >= WMAX:
            continue
        for bit in (0, 1):
            d, p = successor(A, pa, B, pb, bit)
            if p < pa:
                drops += 1
                print(f"  DROP at depth {k + 1}: period {pa} -> {p}", flush=True)
            if p > maxper[k + 1]: maxper[k + 1] = p
            stack.append((d, p, A, pa, k + 1))
    print(f"widths <= {WMAX}: {nodes} seeds, period decreases {drops}, {time.time() - t0:.0f} s", flush=True)
    print("  largest period by width: " + " ".join(f"{k + 1}:{m}" for k, m in enumerate(maxper)), flush=True)
    print("  distinct (period(d_k), period(d_(k-1))) pairs: " + " ".join(f"{a}/{b}" for a, b in sorted(pairs)), flush=True)
    json.dump(dict(wmax=WMAX, seeds=nodes, period_drops=drops, max_period_by_width={str(k + 1): m for k, m in enumerate(maxper)},
                   period_pairs=sorted(pairs)), open(f"{HERE}/cascade_monotone.json", "w"), indent=1)


if __name__ == "__main__":
    main()
