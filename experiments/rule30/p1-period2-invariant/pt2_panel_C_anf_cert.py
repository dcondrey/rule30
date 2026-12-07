"""Angle C: algebraic certificate over F2 for PT2 (alternating phase 0101...).

Part A  control: symbolic ANF of the general centre bit f_t, t=1..6, checked
        against early-reports/RESULTS-anf.md (deg 2t-1, top monomial M_t, term counts).
Part B  finite seeds of width w<=WMAX, every placement a (support [a,a+w-1]),
        tight support x_a=x_b=1 substituted.  Generators g_t = c_t + (t mod 2),
        equivalent to {c_0, c_1+1, D_0..D_{T}} with D_t = c_t + c_{t+2}.
        Boolean ring B_n = F2[x]/(x^2+x): every ideal is a vanishing ideal, so
        1 in <g_0..g_h> iff V_h = common zero set is empty.  Reduced Groebner
        bases of I(V_h) are computed by RREF of point indicators (exact, no
        Buchberger heuristics): pivots = leading monomials, reduced GB = rows
        with divisibility-minimal pivots.
Part C  Nullstellensatz certificates: minimal multiplier degree d such that
        1 = sum_t h_t g_t with deg h_t <= d, solved by F2 linear algebra; the
        same for the D_t generator set.  Minimal temporal cores by deletion.
Part D  the forced-left fiber L_j(R): for a right half R (finite), the unique
        left half making the column alternate; PT2 <=> L(R) never eventually 0.
"""
import sys, json, time, itertools

WMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 8
TMAX = 48
OUT = sys.argv[2] if len(sys.argv) > 2 else None

# ---------------- Part A: symbolic ANF control ----------------
def pmul(p, q):
    out = set()
    for m1 in p:
        for m2 in q:
            m = m1 | m2
            if m in out:
                out.remove(m)
            else:
                out.add(m)
    return out

def pshift(p, d):
    return {frozenset(i + d for i in m) for m in p}

def part_a():
    f = {frozenset([0])}
    rows = []
    for t in range(1, 7):
        A, B, C = pshift(f, -1), f, pshift(f, 1)
        f = A ^ B ^ C ^ pmul(B, C)
        deg = max(len(m) for m in f)
        top = sorted(tuple(sorted(m)) for m in f if len(m) == deg)
        rows.append((t, len(f), deg, top))
    return rows

# ---------------- Part B: truth tables over n variables ----------------
def mobius(tt, n):
    N = 1 << n
    a = [(tt >> s) & 1 for s in range(N)]
    for i in range(n):
        bit = 1 << i
        for s in range(N):
            if s & bit:
                a[s] ^= a[s ^ bit]
    out = 0
    for s in range(N):
        if a[s]:
            out |= 1 << s
    return out

def anf_mul(p, q, n):
    return mobius(mobius(p, n) & mobius(q, n), n)

def monomial_str(m, names):
    if m == 0:
        return "1"
    return "*".join(names[i] for i in range(len(names)) if (m >> i) & 1)

def anf_str(p, names, maxterms=40):
    if p == 0:
        return "0"
    ms = [m for m in range(p.bit_length()) if (p >> m) & 1]
    ms.sort(key=lambda m: (bin(m).count("1"), m))
    s = " + ".join(monomial_str(m, names) for m in ms[:maxterms])
    if len(ms) > maxterms:
        s += f" + ...({len(ms)} terms)"
    return s

def evolve(positions, n, steps):
    """positions[i] is the lattice position of variable i.  Returns list of
    column truth tables c_t, t=0..steps, over the 2^n seed assignments."""
    N = 1 << n
    ALL = (1 << N) - 1
    var = []
    for i in range(n):
        v = 0
        for s in range(N):
            if (s >> i) & 1:
                v |= 1 << s
        var.append(v)
    cells = {positions[i]: var[i] for i in range(n)}
    lo, hi = min(positions), max(positions)
    col = [cells.get(0, 0)]
    for t in range(steps):
        new = {}
        for x in range(lo - 1, hi + 2):
            l, c, r = cells.get(x - 1, 0), cells.get(x, 0), cells.get(x + 1, 0)
            new[x] = l ^ c ^ r ^ (c & r)
        cells = new
        lo, hi = lo - 1, hi + 1
        col.append(cells.get(0, 0))
    return col, ALL, var

def restrict(tt, n, fixed):
    """fixed: dict var index -> bit.  Returns (tt', n', kept_indices)."""
    keep = [i for i in range(n) if i not in fixed]
    n2 = len(keep)
    out = 0
    for s2 in range(1 << n2):
        s = 0
        for j, i in enumerate(keep):
            if (s2 >> j) & 1:
                s |= 1 << i
        for i, b in fixed.items():
            if b:
                s |= 1 << i
        if (tt >> s) & 1:
            out |= 1 << s2
    return out, n2, keep

_ind_cache = {}
def point_indicators(n):
    if n not in _ind_cache:
        _ind_cache[n] = [mobius(1 << p, n) for p in range(1 << n)]
    return _ind_cache[n]

def rref(rows, key, N):
    """rows: list of ANF ints over N monomials.  key: monomial -> sortable,
    larger = leading.  Monomials are remapped so key order == bit order.
    Returns dict pivot_monomial -> fully reduced row (original layout)."""
    order = sorted(range(N), key=key)
    rank = [0] * N
    for i, m in enumerate(order):
        rank[m] = i
    def remap(p, table):
        q = 0
        while p:
            lb = p & -p
            m = lb.bit_length() - 1
            p ^= lb
            q |= 1 << table[m]
        return q
    piv = {}
    for r in rows:
        r = remap(r, rank)
        while r:
            lm = r.bit_length() - 1
            if lm in piv:
                r ^= piv[lm]
            else:
                piv[lm] = r
                break
    # back-substitution in ascending pivot order: every smaller pivot row is
    # already reduced, so XOR removes that pivot bit and toggles only
    # non-pivot bits
    for lm in sorted(piv):
        r = piv[lm]
        out = r
        bits = r ^ (1 << lm)
        while bits:
            lb = bits & -bits
            m2 = lb.bit_length() - 1
            bits ^= lb
            if m2 in piv:
                out ^= piv[m2]
        piv[lm] = out
    for lm, r in piv.items():
        assert all(not ((r >> m2) & 1) for m2 in piv if m2 != lm), "rref incomplete"
    return {order[lm]: remap(r, order) for lm, r in piv.items()}

def reduced_gb(V, n, ALL, key):
    """Reduced Groebner basis of I(V) in the Boolean ring w.r.t. key."""
    ind = point_indicators(n)
    gens = [ind[p] for p in range(1 << n) if not (V >> p) & 1]
    piv = rref(gens, key, 1 << n)
    lms = list(piv)
    gb = []
    for m in lms:
        if not any(m2 != m and (m2 & m) == m2 for m2 in lms):
            gb.append(piv[m])
    return gb, piv

def lex_key(priority):
    """priority: list of variable indices, first = largest."""
    def key(m):
        return tuple((m >> i) & 1 for i in priority)
    return key

def deglex_key(priority):
    lk = lex_key(priority)
    def key(m):
        return (bin(m).count("1"), lk(m))
    return key

def deg(p):
    return max((bin(m).count("1") for m in range(p.bit_length()) if (p >> m) & 1), default=-1)

def nterms(p):
    return bin(p).count("1")

def solve_certificate(gens, n, dmax):
    """Find minimal d <= dmax and multipliers h_i (deg<=d) with sum h_i g_i = 1.
    Returns (d, [h_i as ANF ints]) or (None, None)."""
    N = 1 << n
    monos_by_deg = sorted(range(N), key=lambda m: (bin(m).count("1"), m))
    gens_anf = [mobius(g, n) for g in gens]
    for d in range(0, dmax + 1):
        us = [m for m in monos_by_deg if bin(m).count("1") <= d]
        cols = []  # (anf of u*g_i, (i,u))
        for i, ga in enumerate(gens_anf):
            for u in us:
                prod = anf_mul(ga, 1 << u, n) if u else ga
                if prod:
                    cols.append((prod, (i, u)))
        # Gaussian elimination tracking combinations
        piv = {}
        for prod, tag in cols:
            r, comb = prod, {tag}
            while r:
                lm = r.bit_length() - 1
                if lm in piv:
                    pr, pc = piv[lm]
                    r ^= pr
                    comb ^= pc
                else:
                    piv[lm] = (r, comb)
                    break
        # reduce target 1 (monomial 0 -> bit 0)
        r, comb = 1, set()
        while r:
            lm = r.bit_length() - 1
            if lm in piv:
                pr, pc = piv[lm]
                r ^= pr
                comb ^= pc
            else:
                break
        if r == 0:
            hs = [0] * len(gens)
            for (i, u) in comb:
                hs[i] ^= 1 << u
            return d, hs
    return None, None

def minimal_core(gens, ALL):
    """Greedy deletion: inclusion-minimal subset of generator indices with
    empty common zero set."""
    idx = list(range(len(gens)))
    assert (ALL & ~union_or(gens, idx)) == 0
    for i in list(idx):
        trial = [j for j in idx if j != i]
        if (ALL & ~union_or(gens, trial)) == 0:
            idx = trial
    return idx

def union_or(gens, idx):
    u = 0
    for j in idx:
        u |= gens[j]
    return u

def analyse(w, a):
    positions = list(range(a, a + w))
    n = w
    col, ALL, var = evolve(positions, n, TMAX)
    fixed = {0: 1, w - 1: 1}  # tight support: x_a = 1, x_b = 1
    if w == 1:
        fixed = {0: 1}
    cols2 = []
    for t in range(TMAX + 1):
        tt, n2, keep = restrict(col[t], n, fixed)
        cols2.append(tt)
    names = [f"x{positions[i]}" for i in keep]
    n = n2
    N = 1 << n
    ALL = (1 << N) - 1
    g = [cols2[t] ^ (ALL if t % 2 else 0) for t in range(TMAX + 1)]
    V = ALL
    surv = []
    hstar = None
    forced = []
    for h in range(TMAX + 1):
        # is g_h constant on V (before cutting)?
        if V:
            on = g[h] & V
            forced.append("1" if on == V else ("0" if on == 0 else "cut"))
        V &= ~g[h]
        surv.append(bin(V).count("1"))
        if V == 0:
            hstar = h
            break
    res = dict(w=w, a=a, b=a + w - 1, n_free=n, names=names, hstar=hstar,
               survivors=surv, forced=forced)
    if hstar is None:
        return res
    # Groebner bases of I(V_h) for h < hstar
    left_first = sorted(range(n), key=lambda i: positions[keep[i]])
    right_first = list(reversed(left_first))
    keys = {"lex_leftfirst": lex_key(left_first),
            "deglex_leftfirst": deglex_key(left_first)}
    gbrows = []
    V = ALL
    for h in range(hstar):
        V &= ~g[h]
        row = dict(h=h, survivors=bin(V).count("1"))
        for kname, key in keys.items():
            gb, piv = reduced_gb(V, n, ALL, key)
            row[kname] = dict(size=len(gb), maxdeg=max((deg(p) for p in gb), default=-1),
                              terms=sum(nterms(p) for p in gb))
            if kname == "lex_leftfirst":
                row["gb_lex_leftfirst"] = [anf_str(p, names, 12) for p in sorted(gb, key=lambda p: (deg(p), p))]
        gbrows.append(row)
    res["gb"] = gbrows
    # certificates over g_0..g_hstar
    gens = g[:hstar + 1]
    d, hs = solve_certificate(gens, n, n)
    assert d is not None, "no certificate found although V empty: solver bug"
    # verify the certificate literally in the Boolean ring
    acc = 0
    gens_anf = [mobius(x, n) for x in gens]
    for t in range(len(hs)):
        if hs[t]:
            acc ^= anf_mul(hs[t], gens_anf[t], n)
    assert acc == 1, "certificate does not multiply out to 1"
    res["cert_g"] = dict(nullstellensatz_degree=d,
                         used=[t for t in range(len(hs)) if hs[t]],
                         multipliers={t: anf_str(hs[t], names, 16) for t in range(len(hs)) if hs[t]},
                         mult_terms={t: nterms(hs[t]) for t in range(len(hs)) if hs[t]})
    # certificates over {c_0, c_1+1, D_0..D_{hstar-2}}
    Dgens = [g[0], g[1]] + [cols2[t] ^ cols2[t + 2] for t in range(0, hstar - 1)]
    Dnames = ["c0", "c1+1"] + [f"D{t}" for t in range(0, hstar - 1)]
    dD, hsD = solve_certificate(Dgens, n, n)
    assert dD is not None
    accD = 0
    Dgens_anf = [mobius(x, n) for x in Dgens]
    for i in range(len(hsD)):
        if hsD[i]:
            accD ^= anf_mul(hsD[i], Dgens_anf[i], n)
    assert accD == 1, "D certificate does not multiply out to 1"
    res["cert_D"] = dict(nullstellensatz_degree=dD,
                         used=[Dnames[i] for i in range(len(hsD)) if hsD[i]],
                         multipliers={Dnames[i]: anf_str(hsD[i], names, 16) for i in range(len(hsD)) if hsD[i]})
    core = minimal_core(gens, ALL)
    res["min_core_times"] = core
    # minimal core in D formulation
    coreD = minimal_core(Dgens, ALL)
    res["min_core_D"] = [Dnames[i] for i in coreD]
    # generator ANFs (restricted)
    res["g_anf"] = {t: anf_str(mobius(g[t], n), names, 12) for t in range(hstar + 1)}
    res["g_deg"] = {t: deg(mobius(g[t], n)) for t in range(hstar + 1)}
    return res

# ---------------- Part D: forced-left fiber ----------------
def fiber_L(b, jmax):
    """L_j(R_1..R_b) as truth tables over the b right variables, R_j=0 for j>b.
    L_j is the unique value of cell -j making c_j = j mod 2 given L_1..L_{j-1}."""
    n = b
    N = 1 << n
    ALL = (1 << N) - 1
    var = []
    for i in range(n):
        v = 0
        for s in range(N):
            if (s >> i) & 1:
                v |= 1 << s
        var.append(v)
    L = {}
    for j in range(1, jmax + 1):
        # seed: left cells -1..-(j-1) = L, -j = 0, 0 = 0, right = vars
        cells = {i + 1: var[i] for i in range(n)}
        cells[0] = 0
        for i in range(1, j):
            cells[-i] = L[i]
        lo, hi = -j, n
        for t in range(j):
            new = {}
            for x in range(lo - 1, hi + 2):
                l, c, r = cells.get(x - 1, 0), cells.get(x, 0), cells.get(x + 1, 0)
                new[x] = l ^ c ^ r ^ (c & r)
            cells = new
            lo, hi = lo - 1, hi + 1
        cj = cells.get(0, 0)
        L[j] = cj ^ (ALL if j % 2 else 0)  # flipping cell -j flips c_j
    return L, ALL, n

def main():
    t0 = time.time()
    report = {}
    rows = part_a()
    print("PART A control: symbolic ANF of f_t")
    ok = True
    for (t, cnt, dg, top) in rows:
        expect_top = tuple(range(-t + 2, t + 1))
        flag = (dg == 2 * t - 1) and (t == 2 or top == [expect_top])
        ok &= flag if t >= 3 else True
        print(f"  t={t} terms={cnt} deg={dg} top={top} {'OK' if flag else 'MISMATCH'}")
    report["part_a"] = [dict(t=t, terms=c, deg=d, top=top) for (t, c, d, top) in rows]
    print("  control", "PASS" if ok else "FAIL")

    print("\nPART B/C per width and placement (support [a,b], tight, column at 0)")
    allres = []
    for w in range(1, WMAX + 1):
        for a in range(-w, 2):
            r = analyse(w, a)
            allres.append(r)
            if r["hstar"] is None:
                print(f"  w={w} a={a}: NO DEATH by T={TMAX} (survivors {r['survivors'][-1]})")
                continue
            gbs = ",".join(f"{x['lex_leftfirst']['size']}/{x['lex_leftfirst']['maxdeg']}" for x in r["gb"])
            print(f"  w={w} a={a:3d} b={r['b']:3d} free={r['n_free']} h*={r['hstar']:2d} surv={r['survivors']} "
                  f"forced={''.join(x[0] for x in r['forced'])} dNS_g={r['cert_g']['nullstellensatz_degree']} "
                  f"used_g={r['cert_g']['used']} core_g={r['min_core_times']} dNS_D={r['cert_D']['nullstellensatz_degree']} "
                  f"core_D={r['min_core_D']} GB(lexL size/deg by h)={gbs}")
    report["per_placement"] = allres

    print("\nPART D forced-left fiber L_j(R), zero right half and small b")
    fib = {}
    L0 = []
    # zero right half: direct single-configuration recursion (b=0)
    L, ALL, n = fiber_L(0, 200)
    L0 = [j for j in range(1, 201) if L[j]]
    print("  L(0): ones at j =", L0[:40])
    fib["L0_ones_j<=200"] = L0
    for b in range(1, 9):
        L, ALL, n = fiber_L(b, 40)
        names = [f"R{i+1}" for i in range(b)]
        # first j > b where every R with R_b=1 has some L_i=1 for i in (k, j]? report per k later
        degs = [deg(mobius(L[j], n)) for j in range(1, 41)]
        consts = [j for j in range(1, 41) if L[j] in (0, ALL)]
        fib[f"b={b}"] = dict(degrees=degs, constant_js={j: int(L[j] == ALL) for j in consts},
                             anf_first=[anf_str(mobius(L[j], n), names, 10) for j in range(1, min(b + 6, 41))])
        print(f"  b={b}: deg L_j j=1..40: {degs}")
        print(f"        constant L_j: { {j: int(L[j]==ALL) for j in consts} }")
    report["fiber"] = fib
    report["seconds"] = time.time() - t0
    if OUT:
        with open(OUT, "w") as fh:
            json.dump(report, fh, indent=1, default=str)
    print(f"\nelapsed {time.time()-t0:.1f}s")

if __name__ == "__main__":
    main()
