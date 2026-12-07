"""Reachable consecutive-diagonal pairs (d_(k-1), d_k) of the right-edge cascade, exact, with periods capped at 2^E.

Cascade: d_(-1) = 0, d_0 = 1, d_k(t+1) = d_k(t) XOR (d_(k-1)(t) OR d_(k-2)(t)), d_k(0) free.  A sequence of period
P is stored as a P-bit integer, bit t = value at time t.  Every reachable pair with both periods at most 2^E is
visited once (hash set).  For each pair with pa = period(d_k) >= 4 the script tests conjecture C':
period(d_k OR d_(k-1)) = pa, and in the equal case pa = pb whether d_k is of complementary-halves type.
Usage: uv run --no-project python cascade_pairs.py E
"""
import sys, time
from collections import Counter


def expand(x, p, L):
    while p < L:
        x |= x << p; p <<= 1
    return x


def minper(x, P):
    p = P
    while p > 1:
        h = p >> 1
        if (x & ((1 << h) - 1)) != (x >> h) & ((1 << h) - 1):
            break
        p = h
    return p


def succ(A, pa, B, pb):
    """(d_k, d_(k-1)) -> both candidates for d_(k+1) at the common period (returns list of (d, period))."""
    L = max(pa, pb)
    s = expand(A, pa, L) | expand(B, pb, L)
    sigma = s.bit_count() & 1
    P = L << 1 if sigma else L
    s = expand(s, L, P); M = (1 << P) - 1
    px = s; sh = 1
    while sh < P:
        px ^= (px << sh) & M; sh <<= 1
    d0 = (px << 1) & M
    out = []
    for d in (d0, d0 ^ M):
        p = minper(d, P)
        out.append((d & ((1 << p) - 1), p))
    return out


def main():
    E = int(sys.argv[1]); cap = 1 << E
    t0 = time.time()
    start = (1, 1, 0, 1)  # A=d_0=1 (period 1), B=d_(-1)=0 (period 1)
    seen = {start}; stack = [start]
    cprime_fail = 0; comp_halves_equal = 0; equal_pairs = 0; drops = 0
    perpairs = Counter(); Lstats = Counter()
    while stack:
        A, pa, B, pb = stack.pop()
        perpairs[(pb, pa)] += 1
        if pa >= 4:
            P = max(pa, pb)
            s = expand(A, pa, P) | expand(B, pb, P)
            L = minper(s, P)
            Lstats[(pb, pa, L)] += 1
            if L != pa:
                cprime_fail += 1
                if cprime_fail <= 5:
                    print(f"  C' fails: pb={pb} pa={pa} L={L} a={A:0{pa}b} b={B:0{pb}b}")
            if pa == pb:
                equal_pairs += 1
                h = pa >> 1
                if (A & ((1 << h) - 1)) == ((A >> h) ^ ((1 << h) - 1)):
                    comp_halves_equal += 1
        for d, p in succ(A, pa, B, pb):
            if p > cap:
                continue
            if p < pa:
                drops += 1
            st = (d, p, A, pa)
            if st not in seen:
                seen.add(st); stack.append(st)
    print(f"E={E}: {len(seen)} reachable pairs, {time.time()-t0:.1f} s; period drops {drops}; "
          f"equal-period pairs {equal_pairs}, complementary-halves among them {comp_halves_equal}; C' failures {cprime_fail}")
    print("  (pb, pa) counts:", sorted(perpairs.items()))
    print("  (pb, pa, L=per(a|b)) counts:", sorted(Lstats.items()))


if __name__ == "__main__":
    main()
