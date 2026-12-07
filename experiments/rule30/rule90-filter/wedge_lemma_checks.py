#!/usr/bin/env python3
"""Which uniform wedge lemmas of route p1-wedge hold verbatim for the control rules.

Each check is run for Rule 30 and the controls 210, 90, 150 with the rule's own
pair-coded tables (see wedge_control_census.py).  Checks:

  A  right-permutivity of phi=CONE: CONE[l][.] is a bijection for every l
     (RESULTS-BINARY-WEDGE-HORIZON.md:19-21, "triangular right-permutivity
     uniquely forces endpoint symbols").
  B  H(phi(L,R)) = H(R) + f(L): the high bit of the output is affine in the
     right argument's high bit with an L-dependent constant
     (RESULTS-BINARY-WEDGE-HIGH-ELIMINATION.md:32-39, H_out = h + alpha), and
     the specific fold identities of RESULTS-PSI-ANCESTRY-LAW.md:49-51.
  C  BOUNDARY = INVERSE[3] is a bijection with E(BOUNDARY[e]) = 0 for binary e.
  D  the rotated shift identity G_(n+1)(sigma e) = sigma^2 G_n(e) on all
     four-state endpoints of length <= 8 (RESULTS-uniform-shift-inheritance.md:20).
  E  uniqueness of the binary high-bit forced continuation (same doc, section 1).
  F  the pair-coded left-permutivity identity used by the SEP -> PT2 bridge:
     D_y(t,i-2) is a fixed function of (D_y(t,i), D_y(t+1,i-1)) on real orbits.
  G  the Rule 30 facts used by the RW -> SEP bridge: I(2^inf) = (12)^inf and
     P fixes it; and the trace facts no-11 / no-00000 as stated for Rule 30 are
     not re-derived here, only the constant-endpoint cut is computed per rule.
"""
from __future__ import annotations

import sys
from itertools import product

sys.path.insert(0, "experiments/rule30/rule90-filter")
from wedge_control_census import RULES, tables  # noqa: E402

H = lambda s: s >> 1
LO = lambda s: s & 1
E = lambda s: 1 ^ H(s) ^ LO(s)


class EP:
    def __init__(self, cone, boundary):
        self.cone, self.boundary = cone, boundary
        self.column, self.diagonal, self.length = [], [], 0

    def peek(self, symbol):
        L = self.length
        col = [0] * (L + 1)
        col[L] = self.boundary[symbol]
        for i in range(L - 1, -1, -1):
            col[i] = self.cone[self.column[i + 1]][col[i + 1]]
        diag = [0] * (L + 1)
        diag[0] = col[0]
        for i in range(L):
            diag[i + 1] = self.cone[self.diagonal[i]][diag[i]]
        return col, diag

    def append(self, symbol):
        col, diag = self.peek(symbol)
        self.column = col + [symbol]
        self.diagonal = diag
        self.length += 1


def G(cone, boundary, endpoint, depth):
    """G_depth(endpoint) as the list of anti-diagonal cells exposed at depth."""
    ep = EP(cone, boundary)
    out = []
    for s in endpoint:
        ep.append(s)
        if ep.length > depth:
            out.append(ep.diagonal[depth])
    return out


def check(rule):
    g = RULES[rule]
    fwd, inv, bnd, cone = tables(g)
    rep = {}
    # A
    rep["A_right_permutive"] = all(sorted(cone[l]) == [0, 1, 2, 3] for l in range(4))
    # B
    ok = True
    fL = {}
    for l in range(4):
        consts = {H(cone[l][r]) ^ H(r) for r in range(4)}
        ok &= len(consts) == 1
        fL[l] = consts.pop()
    rep["B_H_affine_in_R"] = ok
    rep["B_H_constant_by_L"] = fL  # OR: [L!=0]; 210: [L==2]; 90: H(L); 150: H(L)+Lo(L)
    # low-bit law: Lo(out) = Lo(R) + g(H(out), Lo(L))
    rep["B_low_law_g(Hout,LoL)"] = all(
        LO(cone[l][r]) == (LO(r) ^ g(H(cone[l][r]), LO(l))) for l in range(4) for r in range(4))
    # C
    rep["C_boundary_bijective"] = sorted(bnd) == [0, 1, 2, 3]
    rep["C_boundary_table"] = bnd
    rep["C_E_boundary_binary_zero"] = all(E(bnd[e]) == 0 for e in (1, 2))
    # D
    okD = True
    for L in range(2, 9):
        for e in product(range(4), repeat=L):
            for n in range(0, L - 1):
                lhs = G(cone, bnd, e[1:], n + 1)
                rhs = G(cone, bnd, e, n)[2:]
                if lhs != rhs[: len(lhs)] or len(lhs) != len(rhs):
                    okD = False
                    break
            if not okD:
                break
        if not okD:
            break
    rep["D_shift_identity_len<=8"] = okD
    # E
    okE = True
    for n in range(1, 9):
        for w in product((1, 2), repeat=n):
            ep = EP(cone, bnd)
            for s in w:
                ep.append(s)
            for _ in range(n + 2):
                hs = [H(ep.peek(s)[1][n]) for s in (1, 2)]
                if hs[0] == hs[1]:
                    okE = False
                ep.append(2 if hs[1] == 1 else 1)
    rep["E_binary_high_forcing_unique"] = okE
    # F: pair coding on real orbits
    def step(row):
        return [row.get(i - 1, 0) ^ g(row.get(i, 0), row.get(i + 1, 0)) for i in range(-1, 0)]
    okF = True
    table = {}
    for bits in product((0, 1), repeat=5):
        # cells x_{i-3..i+1} at time t; compute x_{i-1}(t+1), x_{i-2}(t+1)
        x = dict(zip(range(-3, 2), bits))
        y = {j: x.get(j - 1, 0) ^ g(x.get(j, 0), x.get(j + 1, 0)) for j in (-1, -2)}
        Dy_t_i = 2 * x[0] + x[-1]
        Dy_t1_im1 = 2 * y[-1] + y[-2]
        Dy_t_im2 = 2 * x[-2] + x[-3]
        key = (Dy_t_i, Dy_t1_im1)
        if key in table and table[key] != Dy_t_im2:
            okF = False
        table[key] = Dy_t_im2
    rep["F_pair_left_permutivity_identity"] = okF and len(table) == 16
    # G
    ep = EP(cone, bnd)
    for _ in range(12):
        ep.append(2)
    I2 = ep.column[:12]
    rep["G_I(2^inf)_prefix"] = "".join(map(str, I2))
    ep = EP(cone, bnd)
    for _ in range(12):
        ep.append(1)
    rep["G_I(1^inf)_prefix"] = "".join(map(str, ep.column[:12]))
    return rep


if __name__ == "__main__":
    for rule in (30, 210, 90, 150):
        print(f"== rule {rule}")
        for k, v in check(rule).items():
            print(f"  {k}: {v}")
