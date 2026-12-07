#!/usr/bin/env python
"""Independent cross-check of the degree measures (axiom floor, ns_mult, ns_full,
polynomial-calculus degree) for the Rule 30 centre-column alternation refutations.

Usage: uv run --no-project --with numpy python pt2_pc_degree_crosscheck.py WMAX OUT.json

Chosen representation and algorithms, deliberately different from pt2_pc_degree.py:
  * c_t truth tables come from simulating every one of the 2^n seeds individually,
    one Python-int bitmask row per seed, reading the centre bit at each time step.
  * Polynomials are numpy uint8 coefficient vectors indexed by monomial bitmask
    (ANF). The truth table -> ANF step is the subset-sum butterfly on that array,
    and every polynomial is re-evaluated term by term at all 2^n points against the
    simulated truth table.
  * All linear algebra runs on bit-packed numpy GF(2) matrices with a vectorised
    row reduction (np.packbits layout: column c is bit 7-(c&7) of byte c>>3).
  * V intersect M_i(d) is computed by Zassenhaus: stack [V|V] over [E_M|0],
    eliminate the left block, read the intersection off the rows whose left block
    became zero. Multiplication by x_i then acts on that intersection, never on a
    basis of V alone.
"""

import json
import sys
import time

import numpy as np

HORIZON = 48
REQUIRED_WMAX = 11
SOFT_BUDGET_S = 600.0
HARD_BUDGET_S = 900.0
EXPECTED_STAIRCASE = [0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3]
EXPECTED_HSTAR = (15, 9, -9)
EXPECTED_PLACEMENTS_W11 = 88
DIRECT_CL_N_MAX_N = 12
PC_SEARCH_FROM_ZERO_MAX_N = 9
MIN_WIDTH_GROWTH = 3.0
IND_RANGE = range(2, 13)

T0 = time.perf_counter()


def elapsed():
    return time.perf_counter() - T0


def log(msg=""):
    print(msg, flush=True)


# ------------------------------------------------------------ packed GF(2) rows


def pack_rows(rows):
    return np.packbits(np.ascontiguousarray(rows, dtype=np.uint8), axis=1)


def unit_rows(col_idx, ncols):
    col_idx = np.asarray(col_idx, dtype=np.int64)
    E = np.zeros((col_idx.size, (ncols + 7) // 8), dtype=np.uint8)
    E[np.arange(col_idx.size), col_idx >> 3] = (1 << (7 - (col_idx & 7))).astype(np.uint8)
    return E


def gf2_rref(M, ncols):
    """Reduce packed rows over columns 0..ncols-1.

    Returns (M', rank, pivots). M'[:rank] is in reduced echelon form on those
    columns, M'[rank:] is zero on those columns. Whole rows are XORed, so bytes
    past ncols travel with their row (this is what Zassenhaus relies on).
    """
    M = np.array(M, dtype=np.uint8, copy=True, order="C")
    R = M.shape[0]
    r = 0
    pivots = []
    if R == 0:
        return M, 0, pivots
    for c in range(ncols):
        if r == R:
            break
        byte = c >> 3
        sh = 7 - (c & 7)
        col = (M[:, byte] >> sh) & 1
        nz = np.flatnonzero(col[r:])
        if nz.size == 0:
            continue
        p = r + int(nz[0])
        if p != r:
            M[[r, p]] = M[[p, r]]
            col[p] = 0
        col[r] = 0
        rows = np.flatnonzero(col)
        if rows.size:
            M[rows] ^= M[r]
        pivots.append(c)
        r += 1
    return M, r, pivots


def in_span(basis, pivots, v):
    v = v.copy()
    for j, c in enumerate(pivots):
        if (int(v[c >> 3]) >> (7 - (c & 7))) & 1:
            v ^= basis[j]
    return not v.any()


# ------------------------------------------------------------ polynomial context


def popcount_table(n):
    N = 1 << n
    pc = np.zeros(N, dtype=np.int64)
    ar = np.arange(N, dtype=np.int64)
    for i in range(n):
        pc += (ar >> i) & 1
    return pc


def poly_deg(vec, popcnt):
    nz = np.flatnonzero(vec)
    return int(popcnt[nz].max()) if nz.size else -1


class DegreeCtx:
    """Column layout for B_(<=d) and the per-variable index sets of M_i(d)."""

    def __init__(self, n, d, popcnt):
        N = 1 << n
        cols = np.flatnonzero(popcnt <= d).astype(np.int64)
        self.d = d
        self.cols = cols
        self.C = C = int(cols.size)
        self.B = (C + 7) // 8
        col_index = np.full(N, -1, dtype=np.int64)
        col_index[cols] = np.arange(C)
        self.col_index = col_index
        self.e0 = unit_rows([0], C)[0]
        pcs = popcnt[cols]
        self.var = []
        for i in range(n):
            bit = 1 << i
            has = (cols & bit) != 0
            fixed = np.flatnonzero(has)
            src = np.flatnonzero(~has & (pcs < d))
            dst = col_index[cols[src] | bit]
            if src.size and (dst < 0).any():
                raise AssertionError("x_i times a degree<d monomial left B_(<=d)")
            top = np.flatnonzero(~has & (pcs == d))
            keep = np.ones(C, dtype=bool)
            keep[top] = False
            E = unit_rows(np.flatnonzero(keep), C) if top.size else None
            self.var.append((fixed, src, dst, top, E))


class Ctx:
    def __init__(self, n):
        self.n = n
        self.N = 1 << n
        self.popcnt = popcount_table(n)
        self._deg = {}

    def deg(self, d):
        if d not in self._deg:
            self._deg[d] = DegreeCtx(self.n, d, self.popcnt)
        return self._deg[d]


_CTX = {}


def get_ctx(n):
    if n not in _CTX:
        _CTX[n] = Ctx(n)
    return _CTX[n]


# ------------------------------------------------------------ closure Cl_d(S)


def zassenhaus_intersect(V, E, D):
    """Basis rows spanning V intersect span(E); both given as packed rows over D.C columns."""
    B = D.B
    top = np.concatenate([V, V], axis=1)
    bot = np.concatenate([E, np.zeros_like(E)], axis=1)
    M, r, _ = gf2_rref(np.vstack([top, bot]), D.C)
    tail = M[r:, B:]
    return tail[tail.any(axis=1)]


def times_xi(W, D, i):
    fixed, src, dst, top, _ = D.var[i]
    Wu = np.unpackbits(W, axis=1, count=D.C)
    if top.size and Wu[:, top].any():
        raise AssertionError("element of V cap M_i(d) has a degree-d term free of x_i")
    P = np.zeros_like(Wu)
    P[:, fixed] = Wu[:, fixed]
    if src.size:
        P[:, dst] ^= Wu[:, src]
    return pack_rows(P)


def closure(S_vecs, n, d, ctx):
    """Cl_d(S): returns (basis, pivots, contains_one)."""
    D = ctx.deg(d)
    ax = [v[D.cols] for v in S_vecs if poly_deg(v, ctx.popcnt) <= d]
    if ax:
        V, r, piv = gf2_rref(pack_rows(np.stack(ax)), D.C)
        V = V[:r]
    else:
        V, piv = np.zeros((0, D.B), dtype=np.uint8), []
    if in_span(V, piv, D.e0):
        return V, piv, True
    while True:
        grew = False
        for i in range(n):
            if V.shape[0] == 0:
                break
            E = D.var[i][4]
            W = V if E is None else zassenhaus_intersect(V, E, D)
            if W.shape[0] == 0:
                continue
            P = times_xi(W, D, i)
            V2, r2, piv2 = gf2_rref(np.vstack([V, P]), D.C)
            if r2 > V.shape[0]:
                V, piv, grew = V2[:r2], piv2, True
                if in_span(V, piv, D.e0):
                    return V, piv, True
        if not grew:
            return V, piv, False


# ------------------------------------------------------------ Nullstellensatz measures


def product_rows(T, ms, N):
    """ml(m*g) for each monomial m in ms, g given by its term masks T; rows over all N monomials."""
    out = np.zeros((ms.size, N), dtype=np.uint8)
    for j, m in enumerate(ms):
        out[j] = np.bincount(T | int(m), minlength=N) & 1
    return out


def ns_full_degrees(S_terms, n, ctx):
    """(ns_full, ns_full_nc).

    ns_full is the brief's literal definition: products ml(m*g) admitted when the
    degree of the reduced product is <= d. Top-degree terms of m*g can cancel, so
    an axiom of degree > d may contribute a product of degree <= d.
    ns_full_nc admits ml(m*g) only when max over terms t of g of |t union m| <= d
    (pre-cancellation degree, always >= deg g); this is the variant for which
    axiom_floor <= pc_deg <= ns_full is a theorem.
    """
    N = 1 << n
    lit = nc = None
    for d in range(n + 1):
        D = ctx.deg(d)
        rows_lit, rows_nc = [], []
        for T in S_terms:
            if T.size == 0:
                continue
            prods = product_rows(T, D.cols, N)
            deg_lit = np.where(prods != 0, ctx.popcnt[None, :], -1).max(axis=1)
            deg_nc = ctx.popcnt[T[None, :] | D.cols[:, None]].max(axis=1)
            if (deg_nc < deg_lit).any():
                raise AssertionError("pre-cancellation degree below reduced degree")
            k_lit = deg_lit <= d
            k_nc = deg_nc <= d
            if k_nc.any():
                rows_nc.append(prods[k_nc][:, D.cols])
            if (k_lit & ~k_nc).any():
                rows_lit.append(prods[k_lit & ~k_nc][:, D.cols])
        V = np.zeros((0, D.B), dtype=np.uint8)
        piv = []
        if rows_nc:
            V, r, piv = gf2_rref(pack_rows(np.unique(np.vstack(rows_nc), axis=0)), D.C)
            V = V[:r]
        if nc is None and in_span(V, piv, D.e0):
            nc = d
        if lit is None:
            if rows_lit:
                extra = pack_rows(np.unique(np.vstack(rows_lit), axis=0))
                V, r, piv = gf2_rref(np.vstack([V, extra]), D.C)
                V = V[:r]
            if in_span(V, piv, D.e0):
                lit = d
        if lit is not None and nc is not None:
            return lit, nc
    raise AssertionError("ns_full certificate not found up to degree n")


def ns_mult_degree(S_terms, n, ctx):
    N = 1 << n
    e0 = unit_rows([0], N)[0]
    V = np.zeros((0, (N + 7) // 8), dtype=np.uint8)
    piv = []
    for d in range(n + 1):
        ms = np.flatnonzero(ctx.popcnt == d).astype(np.int64)
        blocks = [pack_rows(product_rows(T, ms, N)) for T in S_terms if T.size]
        if blocks:
            V, r, piv = gf2_rref(np.vstack([V, np.unique(np.vstack(blocks), axis=0)]), N)
            V = V[:r]
        if in_span(V, piv, e0):
            return d
    raise AssertionError("ns_mult certificate not found up to degree n")


def axiom_floor(S_vecs, S_tt, n, popcnt):
    degs = [poly_deg(v, popcnt) for v in S_vecs]
    for d in range(n + 1):
        acc = np.zeros(1 << n, dtype=np.uint8)
        for tt, dg in zip(S_tt, degs):
            if dg <= d:
                acc |= tt
        if acc.all():
            return d
    raise AssertionError("system has a common zero")


def measures(S_vecs, S_tt, n, ctx):
    popcnt = ctx.popcnt
    af = axiom_floor(S_vecs, S_tt, n, popcnt)
    S_terms = [np.flatnonzero(v).astype(np.int64) for v in S_vecs]
    # Below axiom_floor the closure lives inside the ideal of the degree<=d axioms,
    # which have a common zero, so 1 cannot appear; searching from 0 for small n
    # keeps that as a check, from axiom_floor for large n saves the biggest closures.
    pc_from = 0 if n <= PC_SEARCH_FROM_ZERO_MAX_N else af
    pc = None
    for d in range(pc_from, n + 1):
        if closure(S_vecs, n, d, ctx)[2]:
            pc = d
            break
    if pc is None:
        raise AssertionError("1 not in Cl_n(S)")
    nsf, nsf_nc = ns_full_degrees(S_terms, n, ctx)
    nsm = ns_mult_degree(S_terms, n, ctx)
    if n <= DIRECT_CL_N_MAX_N:
        cl_n = bool(closure(S_vecs, n, n, ctx)[2])
        cl_n_mode = "direct"
    else:
        cl_n = pc <= n
        cl_n_mode = "implied_by_monotonicity"
    viol = []
    if not (af <= pc):
        viol.append(f"axiom_floor<=pc violated: {af},{pc}")
    if not (nsm <= nsf):
        viol.append(f"ns_mult<=ns_full violated: {nsm},{nsf}")
    if not cl_n:
        viol.append("1 not in Cl_n(S)")
    if n == 0 and not (af == pc == nsf == nsm == 0):
        viol.append(f"n=0 measures not all zero: {af},{pc},{nsf},{nsm}")
    nc_viol = []
    if not (af <= pc <= nsf_nc):
        nc_viol.append(f"axiom_floor<=pc<=ns_full_nc violated: {af},{pc},{nsf_nc}")
    if not (nsm <= nsf <= nsf_nc):
        nc_viol.append(f"ns_mult<=ns_full<=ns_full_nc violated: {nsm},{nsf},{nsf_nc}")
    return dict(axiom_floor=af, ns_mult=nsm, ns_full=nsf, ns_full_nc=nsf_nc, pc=pc,
                pc_from=pc_from, cl_n=cl_n, cl_n_mode=cl_n_mode,
                violations=viol, nc_violations=nc_viol)


# ------------------------------------------------------------ Rule 30 placements


def simulate_centre(w, a, horizon):
    """Truth table tt[t, k] = centre cell at time t for free-bit assignment k."""
    b = a + w - 1
    n = max(w - 2, 0)
    N = 1 << n
    base = a - horizon - 2
    centre_bit = -base
    tt = np.zeros((horizon + 1, N), dtype=np.uint8)
    for k in range(N):
        row = (1 << (a - base)) | (1 << (b - base))
        for i in range(n):
            if (k >> i) & 1:
                row |= 1 << (a + 1 + i - base)
        for t in range(horizon + 1):
            tt[t, k] = (row >> centre_bit) & 1
            row = (row << 1) ^ (row | (row >> 1))
    return tt, n


def anf_from_tt(tt, n):
    v = tt.copy()
    for i in range(n):
        h = 1 << i
        v = v.reshape(-1, 2, h)
        v[:, 1, :] ^= v[:, 0, :]
        v = v.reshape(-1)
    return v


def tt_from_terms(T, n):
    N = 1 << n
    out = np.zeros(N, dtype=np.uint8)
    if T.size == 0:
        return out
    step = 512
    for s in range(0, N, step):
        K = np.arange(s, min(N, s + step), dtype=np.int64)
        out[s:s + K.size] = (((T[None, :] & ~K[:, None]) == 0).sum(axis=1) & 1).astype(np.uint8)
    return out


def check_anf(vec, tt, n):
    T = np.flatnonzero(vec).astype(np.int64)
    return np.array_equal(tt_from_terms(T, n), tt)


def build_placement(w, a):
    tt, n = simulate_centre(w, a, HORIZON)
    acc = np.zeros(1 << n, dtype=np.uint8)
    hstar = None
    for h in range(HORIZON + 1):
        acc |= tt[h] ^ (h & 1)
        if acc.all():
            hstar = h
            break
    if hstar is None:
        raise RuntimeError(f"h* not found within horizon {HORIZON} at (w,a)=({w},{a})")
    c_vecs = []
    for t in range(max(hstar, 1) + 1):
        v = anf_from_tt(tt[t], n)
        if not check_anf(v, tt[t], n):
            raise AssertionError(f"ANF of c_{t} disagrees with simulated truth table at ({w},{a})")
        c_vecs.append(v)
    g_vecs, g_tt = [], []
    for t in range(hstar + 1):
        v = c_vecs[t].copy()
        v[0] ^= t & 1
        g_vecs.append(v)
        g_tt.append(tt[t] ^ (t & 1))
    c1p1 = c_vecs[1].copy()
    c1p1[0] ^= 1
    D_vecs = [c_vecs[0], c1p1] + [c_vecs[t] ^ c_vecs[t + 2] for t in range(hstar - 1)]
    D_tt = [tt[0], tt[1] ^ 1] + [tt[t] ^ tt[t + 2] for t in range(hstar - 1)]
    return n, hstar, g_vecs, g_tt, D_vecs, D_tt


# ------------------------------------------------------------ controls


def poly_from_masks(masks, n):
    v = np.zeros(1 << n, dtype=np.uint8)
    for m in masks:
        v[m] ^= 1
    return v


def control_fixture():
    """C1: Cl_2 must contain x1x3+x1x4 = ml(x1*(p+q)); basis-only multiplication misses it."""
    n, d = 4, 2
    ctx = get_ctx(n)
    p = poly_from_masks([0b0011, 0b1100, 0b0010], n)
    q = poly_from_masks([0b0101, 0b1100, 0b1000], n)
    target = poly_from_masks([0b0101, 0b1001], n)
    fails = []
    x1 = np.int64(1)
    for name, v in (("p", p), ("q", q)):
        T = np.flatnonzero(v).astype(np.int64)
        prod = np.bincount(T | x1, minlength=1 << n) & 1
        if poly_deg(prod, ctx.popcnt) != 3:
            fails.append(f"C1: ml(x1*{name}) expected degree 3, got {poly_deg(prod, ctx.popcnt)}")
    D = ctx.deg(d)
    V, piv, _ = closure([p, q], n, d, ctx)
    tgt = pack_rows(target[D.cols][None, :])[0]
    if not in_span(V, piv, tgt):
        fails.append("C1: x1x3+x1x4 not in Cl_2(S)")
    S0, r0, piv0 = gf2_rref(pack_rows(np.stack([p[D.cols], q[D.cols]])), D.C)
    if in_span(S0[:r0], piv0, tgt):
        fails.append("C1: x1x3+x1x4 unexpectedly in span(S)")
    log(f"C1 fixture: dim Cl_2(S) = {V.shape[0]}, target in Cl_2: {in_span(V, piv, tgt)}, "
        f"target in span(S): {in_span(S0[:r0], piv0, tgt)}")
    return not fails, fails


def literal_ns_full_counterexample():
    """S = {x1x2 + x2 + 1, x1 + 1}: ml(x1*(x1x2+x2+1)) = x1, so 1 = x1 + (x1+1) with both
    products of degree 1, while axiom_floor = pc_deg = 2. Shows pc <= ns_full fails for
    the literal (post-cancellation) product degree and holds for the pre-cancellation one."""
    n = 2
    g = poly_from_masks([0b11, 0b10, 0b00], n)
    h = poly_from_masks([0b01, 0b00], n)
    vecs = [g, h]
    tts = [tt_from_terms(np.flatnonzero(v).astype(np.int64), n) for v in vecs]
    r = measures(vecs, tts, n, get_ctx(n))
    log(f"literal ns_full counterexample S={{x1x2+x2+1, x1+1}}: axiom_floor={r['axiom_floor']} "
        f"pc={r['pc']} ns_full={r['ns_full']} ns_full_nc={r['ns_full_nc']} ns_mult={r['ns_mult']}")
    return {k: r[k] for k in ("axiom_floor", "pc", "ns_full", "ns_full_nc", "ns_mult")}


def ind_system(m):
    n = m
    vecs = [poly_from_masks([1, 0], n)]
    for i in range(1, m):
        vecs.append(poly_from_masks([(1 << (i - 1)) | (1 << i), 1 << (i - 1)], n))
    vecs.append(poly_from_masks([1 << (m - 1)], n))
    tts = [tt_from_terms(np.flatnonzero(v).astype(np.int64), n) for v in vecs]
    return vecs, tts, n


def control_induction():
    fails = []
    rows = []
    for m in IND_RANGE:
        t = time.perf_counter()
        vecs, tts, n = ind_system(m)
        r = measures(vecs, tts, n, get_ctx(n))
        r["m"] = m
        r["seconds"] = round(time.perf_counter() - t, 3)
        rows.append(r)
        log(f"C2 IND_{m:2d}: axiom_floor={r['axiom_floor']} ns_mult={r['ns_mult']} "
            f"ns_full={r['ns_full']} ns_full_nc={r['ns_full_nc']} pc={r['pc']} "
            f"cl_n={r['cl_n']}({r['cl_n_mode']}) [{r['seconds']:.2f}s]")
        for v in r["violations"] + r["nc_violations"]:
            fails.append(f"C2 IND_{m}: {v}")
    pcs = [r["pc"] for r in rows]
    nsf = [r["ns_full"] for r in rows]
    if any(p != 2 for p in pcs):
        fails.append(f"C2: pc_deg(IND_m) != 2 somewhere: {pcs}")
    if any(nsf[i] > nsf[i + 1] for i in range(len(nsf) - 1)):
        fails.append(f"C2: ns_full(IND_m) not non-decreasing: {nsf}")
    m8 = nsf[list(IND_RANGE).index(8)]
    if m8 <= 2:
        fails.append(f"C2: ns_full(IND_8) = {m8}, expected > 2 (values {nsf})")
    return rows, fails


# ------------------------------------------------------------ main


def main():
    if len(sys.argv) != 3:
        log("usage: pt2_pc_degree_crosscheck.py WMAX OUT.json")
        return 2
    wmax = int(sys.argv[1])
    out_path = sys.argv[2]
    result = dict(script="pt2_pc_degree_crosscheck.py", wmax_requested=wmax, horizon=HORIZON)
    control_failures = []

    log("== C1 fixture ==")
    fixture_ok, f1 = control_fixture()
    control_failures += f1
    log(f"C1 ok: {fixture_ok}  [{elapsed():.1f}s]")
    result["literal_ns_full_counterexample"] = literal_ns_full_counterexample()

    log("== C2 induction principle IND_m, m = 2..12 ==")
    ind_rows, f2 = control_induction()
    control_failures += f2
    log(f"C2 ok: {not f2}  [{elapsed():.1f}s]")

    log("== placements ==")
    placements = []
    per_width = []
    per_width_seconds = {}
    invariant_failures = []
    nc_invariant_failures = []
    wmax_done = 0
    aborted = False
    for w in range(1, wmax + 1):
        if w > REQUIRED_WMAX:
            if elapsed() > SOFT_BUDGET_S:
                log(f"soft budget {SOFT_BUDGET_S:.0f}s reached before w={w}; stopping")
                break
            last = per_width_seconds.get(str(w - 1), 0.0)
            prev = per_width_seconds.get(str(w - 2), 0.0)
            growth = max(MIN_WIDTH_GROWTH, last / prev if prev > 0 else MIN_WIDTH_GROWTH)
            projected = elapsed() + growth * last
            if projected > HARD_BUDGET_S:
                log(f"w={w} projected to end at {projected:.0f}s (> {HARD_BUDGET_S:.0f}s hard budget, "
                    f"growth x{growth:.1f} on {last:.0f}s); not started")
                break
        tw = time.perf_counter()
        rows_w = []
        for a in range(-w, 2):
            if w > REQUIRED_WMAX and elapsed() > HARD_BUDGET_S:
                log(f"hard budget {HARD_BUDGET_S:.0f}s reached inside w={w}; abandoning width")
                aborted = True
                break
            n, hstar, g_vecs, g_tt, D_vecs, D_tt = build_placement(w, a)
            ctx = get_ctx(n)
            mg = measures(g_vecs, g_tt, n, ctx)
            mD = measures(D_vecs, D_tt, n, ctx)
            rec = dict(w=w, a=a, n_free=n, hstar=hstar,
                       axiom_floor_g=mg["axiom_floor"], ns_mult_g=mg["ns_mult"],
                       ns_full_g=mg["ns_full"], pc_g=mg["pc"],
                       axiom_floor_D=mD["axiom_floor"], ns_mult_D=mD["ns_mult"],
                       ns_full_D=mD["ns_full"], pc_D=mD["pc"],
                       ns_full_nc_g=mg["ns_full_nc"], ns_full_nc_D=mD["ns_full_nc"],
                       pc_from_g=mg["pc_from"], pc_from_D=mD["pc_from"],
                       cl_n_mode_g=mg["cl_n_mode"], cl_n_mode_D=mD["cl_n_mode"],
                       n_gens_g=len(g_vecs), n_gens_D=len(D_vecs))
            for tag, mm in (("S_g", mg), ("S_D", mD)):
                for v in mm["violations"]:
                    invariant_failures.append(f"({w},{a}) {tag}: {v}")
                for v in mm["nc_violations"]:
                    nc_invariant_failures.append(f"({w},{a}) {tag}: {v}")
            rows_w.append(rec)
            log(f"  w={w:2d} a={a:3d} n={n:2d} h*={hstar:2d} | g: af={mg['axiom_floor']} "
                f"nsm={mg['ns_mult']} nsf={mg['ns_full']}/{mg['ns_full_nc']} pc={mg['pc']} "
                f"| D: af={mD['axiom_floor']} nsm={mD['ns_mult']} nsf={mD['ns_full']}/{mD['ns_full_nc']} "
                f"pc={mD['pc']}  [{elapsed():.1f}s]")
        if aborted:
            break
        placements += rows_w
        keys = ["pc_g", "pc_D", "ns_full_g", "ns_full_D", "ns_mult_g", "ns_mult_D",
                "axiom_floor_g", "axiom_floor_D", "ns_full_nc_g", "ns_full_nc_D"]
        pw = {"w": w}
        for k in keys:
            pw[k] = max(r[k] for r in rows_w)
        pw["hstar_max"] = max(r["hstar"] for r in rows_w)
        per_width.append(pw)
        per_width_seconds[str(w)] = round(time.perf_counter() - tw, 2)
        wmax_done = w
        log(f"w={w} done in {per_width_seconds[str(w)]}s, cumulative {elapsed():.1f}s")

    log("== per-width maxima (nsf = literal ns_full, nsfnc = pre-cancellation variant) ==")
    log(" w | pc_g pc_D | nsf_g nsf_D | nsfnc_g nsfnc_D | nsm_g nsm_D | af_g af_D | h*max | seconds")
    for pw in per_width:
        log(f"{pw['w']:2d} | {pw['pc_g']:4d} {pw['pc_D']:4d} | {pw['ns_full_g']:5d} {pw['ns_full_D']:5d} "
            f"| {pw['ns_full_nc_g']:7d} {pw['ns_full_nc_D']:7d} | {pw['ns_mult_g']:5d} {pw['ns_mult_D']:5d} "
            f"| {pw['axiom_floor_g']:4d} {pw['axiom_floor_D']:4d} | {pw['hstar_max']:5d} "
            f"| {per_width_seconds[str(pw['w'])]}")

    panel_ok = True
    if wmax_done >= REQUIRED_WMAX:
        got = [pw["ns_mult_g"] for pw in per_width[:REQUIRED_WMAX]]
        if got != EXPECTED_STAIRCASE:
            panel_ok = False
            control_failures.append(f"C3: ns_mult(S_g) staircase {got} != {EXPECTED_STAIRCASE}")
        p11 = [r for r in placements if r["w"] <= REQUIRED_WMAX]
        if len(p11) != EXPECTED_PLACEMENTS_W11:
            panel_ok = False
            control_failures.append(f"C3: {len(p11)} placements for w<=11, expected {EXPECTED_PLACEMENTS_W11}")
        hmax = max(p11, key=lambda r: r["hstar"])
        if (hmax["hstar"], hmax["w"], hmax["a"]) != EXPECTED_HSTAR:
            panel_ok = False
            control_failures.append(
                f"C3: h* max {hmax['hstar']} at ({hmax['w']},{hmax['a']}), expected {EXPECTED_HSTAR}")
        argmax = [(r["w"], r["a"]) for r in p11 if r["hstar"] == hmax["hstar"]]
        if argmax != [(EXPECTED_HSTAR[1], EXPECTED_HSTAR[2])]:
            panel_ok = False
            control_failures.append(f"C3: h* maximum attained at {argmax}, expected unique (9,-9)")
    else:
        panel_ok = False
        control_failures.append(f"C3: required range w<=11 not completed (wmax_done={wmax_done})")
    log(f"C3 panel staircase ok: {panel_ok}")

    invariants_ok = not invariant_failures
    nc_invariants_ok = not nc_invariant_failures
    lit_below_pc = [(r["w"], r["a"], tag, r[f"pc_{tag}"], r[f"ns_full_{tag}"])
                    for r in placements for tag in ("g", "D") if r[f"ns_full_{tag}"] < r[f"pc_{tag}"]]
    result.update(
        wmax_done=wmax_done,
        seconds=round(elapsed(), 2),
        per_width_seconds=per_width_seconds,
        controls=dict(
            fixture_ok=fixture_ok,
            ind_m=list(IND_RANGE),
            ind_pc=[r["pc"] for r in ind_rows],
            ind_ns_full=[r["ns_full"] for r in ind_rows],
            ind_ns_full_nc=[r["ns_full_nc"] for r in ind_rows],
            ind_ns_mult=[r["ns_mult"] for r in ind_rows],
            ind_axiom_floor=[r["axiom_floor"] for r in ind_rows],
            panel_staircase_ok=panel_ok,
            invariants_ok=invariants_ok,
            nc_invariants_ok=nc_invariants_ok,
        ),
        control_failures=control_failures,
        invariant_failures=invariant_failures,
        nc_invariant_failures=nc_invariant_failures,
        literal_ns_full_below_pc=lit_below_pc,
        placements=placements,
        per_width_max=per_width,
    )
    with open(out_path, "w") as fh:
        json.dump(result, fh, indent=1)
    log(f"wrote {out_path}")
    log(f"control_failures ({len(control_failures)}): {control_failures}")
    log(f"invariant_failures, brief's literal invariants ({len(invariant_failures)}): {invariant_failures}")
    log(f"nc_invariant_failures, pre-cancellation variant ({len(nc_invariant_failures)}): {nc_invariant_failures}")
    log(f"total {elapsed():.1f}s")
    return 0 if (not control_failures and invariants_ok and nc_invariants_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
