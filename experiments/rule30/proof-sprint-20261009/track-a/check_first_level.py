"""Independent brute-force check of the first-equal-level lemma in the UNCONSTRAINED domain (no reachability):
for P in {8,16,32}: all y with tau y = NOT y, all z with tau z = z and z <= Delta y, all v with Delta y = z OR v and
v <= Delta z; x determined by Delta x = y OR z (up to complement), kept only if P-periodic (|y OR z| even).
Claim: never x OR y == 1 (i.e. Z = {x=y=0} nonempty), hence period(d_(k+1)) >= P.  Also counts the cases."""
import sys
from itertools import product
for P in (8, 16):
    h = P // 2; M = (1 << P) - 1
    rot = lambda w, k: ((w >> (k % P)) | (w << (P - k % P))) & M
    delta = lambda w: w ^ rot(w, 1)
    def subsets(mask):
        bits = [i for i in range(P) if (mask >> i) & 1]
        for sub in product((0, 1), repeat=len(bits)):
            yield sum(1 << b for b, s in zip(bits, sub) if s)
    n_y = n_yz = n_yzv = n_per = viol = 0
    for ylo in range(1 << h):
        y = ylo | ((ylo ^ ((1 << h) - 1)) << h)          # complementary halves
        n_y += 1
        dy = delta(y)
        for zlo in range(1 << h):
            z = zlo | (zlo << h)                          # tau-invariant
            if z & ~dy & M: continue
            n_yz += 1
            dz = delta(z)
            forced = dy & ~z & M                          # v must be 1 here
            if forced & ~dz & M: continue
            free = dy & z & dz
            if not list(subsets(free)): continue
            n_yzv += 1                                    # at least one admissible v exists
            s = y | z
            if s.bit_count() & 1: continue                # x would double
            n_per += 1
            # x = prefix xor of s (either complement); x OR y == 1 iff x = 1 on zeros of y
            px = 0; x = 0
            for t in range(P):
                x |= px << t; px ^= (s >> t) & 1
            for xx in (x, x ^ M):
                if (xx | y) == M: viol += 1
    print(f"P={P}: y {n_y}, (y,z) {n_yz}, with admissible v {n_yzv}, x periodic {n_per}, violations {viol}", flush=True)
