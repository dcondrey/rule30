#!/usr/bin/env python3
"""Table-level facts the p1-wedge support cites, evaluated for Rule 30 and the controls.

  1  phi(0,0)=0 and phi(c,c)=0 for c in {2,3}  (RESULTS-BACKWARD-TAIL-PROFILES.md:44-46,
     "The local table gives B_P(0)=0 and B_P(c)=0 for both constants c=2,3").
  2  the unary zero-cut map x -> unphi(x,0) reaches a fixed symbol in {0,2,3} after one
     step, and label normalisation 3->1 (CONE rows 1 and 3 coincide)
     (RESULTS-formalize-the-reduction-chain.md:347-349, 313-316).
  3  the actual-right five-zero fact: under centre drive 0101..., column +1 has no 00000
     (RESULTS-PERIODIC-SOURCE-INVERSE-ORBIT.md:186-189).  Brute force over right
     half-lines of width w with zeros beyond, T steps, both drive phases.
  4  the number of sources with b_2(W) >= n+2 (constant Psi), the quantity the
     independence heuristic of RESULTS-PSI-ANCESTRY-LAW.md:213 models as ~1/2 per n.
  5  algebraic normal form degree of the defect coordinates Psi_j and Delta_j over the
     source bits (RESULTS-PSI-ANCESTRY-LAW.md:238-256), via the Moebius transform of the
     bit-sliced Psi planes, for n <= 12.
"""
from __future__ import annotations
import sys
from itertools import product
sys.path.insert(0, "experiments/rule30/rule90-filter")
from wedge_control_census import RULES, tables, Sliced, Endpoint  # noqa: E402


def zero_map(cone):
    return {x: [r for r in range(4) if cone[x][r] == 0][0] for x in range(4)}


def five_zero(g, w=10, T=24):
    hits = 0
    for phase in (0, 1):
        for bits in product((0, 1), repeat=w):
            row = [0] * (w + T + 2)
            row[1:w + 1] = bits
            trace = []
            for t in range(T):
                row[0] = (t + phase) & 1
                new = row[:]
                for i in range(1, w + T):
                    new[i] = row[i - 1] ^ g(row[i], row[i + 1])
                new[0] = (t + 1 + phase) & 1
                row = new
                trace.append(row[1])
            s = "".join(map(str, trace))
            if "00000" in s:
                hits += 1
    return hits


def psi_planes(rule, n):
    g = RULES[rule]
    _, _, boundary, cone = tables(g)
    N = 1 << n
    full = (1 << N) - 1
    ops = Sliced(cone, boundary, full)
    ep = Endpoint(ops)
    for j in range(n):
        plane = 0
        for s in range(N):
            if (s >> j) & 1:
                plane |= 1 << s
        sym = (plane, full ^ plane)
        col, diag = ep.peek(sym)
        ep.commit(sym, col, diag)
    one, two = (0, full), (full, 0)
    planes = []
    for _ in range(n + 2):
        col1, diag1 = ep.peek(one)
        col2, diag2 = ep.peek(two)
        h2 = diag2[n][0]
        sel2, sel1 = h2, full ^ h2
        col = [((a[0] & sel1) | (b[0] & sel2), (a[1] & sel1) | (b[1] & sel2)) for a, b in zip(col1, col2)]
        diag = [((a[0] & sel1) | (b[0] & sel2), (a[1] & sel1) | (b[1] & sel2)) for a, b in zip(diag1, diag2)]
        planes.append(diag[n][1])
        ep.commit((sel2, sel1), col, diag)
    return planes, N


def anf_degree(plane, n):
    N = 1 << n
    f = [(plane >> s) & 1 for s in range(N)]
    for i in range(n):
        bit = 1 << i
        for s in range(N):
            if s & bit:
                f[s] ^= f[s ^ bit]
    return max((bin(s).count("1") for s in range(N) if f[s]), default=-1)


if __name__ == "__main__":
    for rule in (30, 210, 90, 150):
        g = RULES[rule]
        _, _, bnd, cone = tables(g)
        print(f"== rule {rule}")
        print(f"  1 phi(0,0)={cone[0][0]} phi(2,2)={cone[2][2]} phi(3,3)={cone[3][3]}")
        zm = zero_map(cone)
        print(f"  2 unphi(.,0)={zm}; fixed points {[x for x in zm if zm[x]==x]}; rows1==3: {cone[1]==cone[3]}")
        print(f"  3 right half-lines (w=10,T=24, both phases) whose column +1 trace contains 00000: {five_zero(g)} of {2*2**10}")
        for n in range(4, 13):
            planes, N = psi_planes(rule, n)
            const2 = bin(planes[0] ^ ((1 << N) - 1)).count("1")
            alive2 = (1 << N) - 1
            alive3 = (1 << N) - 1
            for p in planes:
                alive2 &= ((1 << N) - 1) ^ p
                alive3 &= p
            degs = [anf_degree(p, n) for p in planes]
            ddeg = [anf_degree(planes[j] ^ planes[j + 1], n) for j in range(n + 1)]
            print(f"  n={n:2d} #b_2>=n+2: {bin(alive2).count('1'):5d}  #b_3>=n+2: {bin(alive3).count('1'):5d}  deg(Psi_j): {min(degs)}..{max(degs)}  max deg(Delta_j): {max(ddeg)}")
