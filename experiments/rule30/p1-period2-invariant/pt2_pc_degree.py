"""PT2 refutation-degree panel over F2.

For every tight placement (w, a), w <= WMAX, a in [-w, 1], and both generator
sets S_g = {g_0..g_h*} and S_D = {c_0, c_1+1, D_0..D_{h*-2}} (same ideal):
  axiom_floor  least d at which the degree-<=d generators alone have no common zero
  ns_mult      least multiplier degree d with sum ml(h_g g) = 1, deg h_g <= d
               (= nullstellensatz_degree of pt2_panel_C_anf_cert.solve_certificate)
  ns_full      least d with 1 in span{ml(m g) : m monomial, deg ml(m g) <= d}
               (informational only: reduction can drop deg ml(m g) below deg g,
               so this is not the degree of any proof system and pc <= ns_full
               fails at 66 of 266 (placement, system) pairs, always by one)
  ns_std       least d with 1 in span{ml(m g) : deg m + deg g <= d}
               (Nullstellensatz degree in F2[x] with Boolean axioms, where the
               product m g has degree deg m + deg g before reduction)
  pc_deg       least d with 1 in Cl_d(S): Cl_d(S) is the smallest subspace V of
               B_(<=d) containing the degree-<=d generators and closed under
               p -> ml(x_i p) whenever deg ml(x_i p) <= d, for EVERY p in V.
               Computed as the fixed point of V <- V + sum_i ml(x_i (V cap M_i(d)))
               with M_i(d) = span(deg < d monomials, deg-d monomials divisible by x_i);
               the intersection is a kernel computation, never a basis-only product.

Polynomials in B_n are ints: bit u (u a bitmask over the n variables) set iff the
monomial prod_{i in u} x_i is present.  Truth tables over the 2^n assignments use
the same layout; the Moebius transform is an involution between the two.

Usage: uv run --no-project python pt2_pc_degree.py WMAX OUT.json
Exit status is nonzero on any control failure, invariant violation or hard assertion.
"""
import sys, json, time

TMAX = 48
SOFT_LIMIT = 600.0
HARD_LIMIT = 900.0
REQUIRED_WMAX = 11
EXPECTED_STAIRCASE = [0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3]
EXPLICIT_CLN_MAX_N = 7


class Ring:
    def __init__(self, n):
        self.n = n
        self.N = N = 1 << n
        self.ALL = (1 << N) - 1
        self.var_mask = []
        self.not_var = []
        for i in range(n):
            m = 0
            for u in range(N):
                if (u >> i) & 1:
                    m |= 1 << u
            self.var_mask.append(m)
            self.not_var.append(self.ALL ^ m)
        self.deg_mask = [0] * (n + 1)
        for u in range(N):
            self.deg_mask[u.bit_count()] |= 1 << u
        self.le_mask = []
        acc = 0
        for k in range(n + 1):
            acc |= self.deg_mask[k]
            self.le_mask.append(acc)

    def deg(self, p):
        for k in range(self.n, -1, -1):
            if p & self.deg_mask[k]:
                return k
        return -1

    def mul_var(self, p, i):
        return (p & self.var_mask[i]) ^ ((p & self.not_var[i]) << (1 << i))

    def mobius(self, p):
        for i in range(self.n):
            p ^= (p & self.not_var[i]) << (1 << i)
        return p

    def zero_set(self, tt):
        return self.ALL ^ tt


_rings = {}


def ring(n):
    if n not in _rings:
        _rings[n] = Ring(n)
    return _rings[n]


def insert_row(piv, r):
    while r:
        lm = r.bit_length() - 1
        row = piv.get(lm)
        if row is None:
            piv[lm] = r
            return True
        r ^= row
    return False


def in_span(piv, r):
    while r:
        lm = r.bit_length() - 1
        row = piv.get(lm)
        if row is None:
            return False
        r ^= row
    return True


# ---------------- the two generator sets of a placement ----------------
def centre_column(w, a, R):
    cells = {a: R.ALL, a + w - 1: R.ALL}
    for i in range(R.n):
        cells[a + 1 + i] = R.var_mask[i]
    lo, hi = a, a + w - 1
    col = [cells.get(0, 0)]
    for _ in range(TMAX):
        new = {}
        for x in range(lo - 1, hi + 2):
            l, c, r = cells.get(x - 1, 0), cells.get(x, 0), cells.get(x + 1, 0)
            new[x] = l ^ c ^ r ^ (c & r)
        cells = new
        lo, hi = lo - 1, hi + 1
        col.append(cells.get(0, 0))
    return col


def build_systems(w, a):
    n = max(w - 2, 0)
    R = ring(n)
    col = centre_column(w, a, R)
    g_tt = [col[t] ^ (R.ALL if t & 1 else 0) for t in range(TMAX + 1)]
    Z = R.ALL
    hstar = None
    for h in range(TMAX + 1):
        Z &= R.zero_set(g_tt[h])
        if Z == 0:
            hstar = h
            break
    assert hstar is not None, f"h* not found by T={TMAX} at (w,a)=({w},{a})"
    c_anf = [R.mobius(col[t]) for t in range(max(hstar + 1, 2))]
    S_g = [R.mobius(g_tt[t]) for t in range(hstar + 1)]
    S_D = [c_anf[0], c_anf[1] ^ 1] + [c_anf[t] ^ c_anf[t + 2] for t in range(hstar - 1)]
    for t in range(hstar - 1):
        assert S_g[t + 2] == S_g[t] ^ S_D[t + 2], "g_{t+2} != g_t + D_t"
    ZD = R.ALL
    for g in S_D:
        ZD &= R.zero_set(R.mobius(g))
    assert ZD == 0, "S_D has a common zero"
    return R, hstar, S_g, S_D


# ---------------- degree measures ----------------
def axiom_floor(R, S):
    degs = [R.deg(g) for g in S]
    tts = [R.mobius(g) for g in S]
    for d in range(R.n + 1):
        Z = R.ALL
        for tt, dg in zip(tts, degs):
            if dg <= d:
                Z &= R.zero_set(tt)
        if Z == 0:
            return d
    raise AssertionError("generators have a common zero")


def first_degree_with_one(items, key):
    items = sorted(items, key=key)
    piv = {}
    i = 0
    while i < len(items):
        k = key(items[i])
        while i < len(items) and key(items[i]) == k:
            insert_row(piv, items[i][3])
            i += 1
        if 0 in piv:
            return k
    return None


def ns_degrees(R, S):
    prods = []
    for g in S:
        if g == 0:
            continue
        dg = R.deg(g)
        table = [0] * R.N
        table[0] = g
        prods.append((0, dg, dg, g))
        for u in range(1, R.N):
            i = (u & -u).bit_length() - 1
            p = R.mul_var(table[u ^ (1 << i)], i)
            table[u] = p
            if p:
                prods.append((u.bit_count(), dg, R.deg(p), p))
    ns_mult = first_degree_with_one(prods, lambda x: x[0])
    ns_full = first_degree_with_one(prods, lambda x: x[2])
    ns_std = first_degree_with_one(prods, lambda x: x[0] + x[1])
    assert ns_mult is not None and ns_full is not None and ns_std is not None, \
        "no Nullstellensatz certificate although the generators have no common zero"
    return ns_mult, ns_full, ns_std


def closure(R, S, d, stop_at_one=True):
    """Cl_d(S) as an echelon dict {leading monomial: row}."""
    n = R.n
    outside = ~R.le_mask[d]
    V = {}
    for g in S:
        if g and R.deg(g) <= d:
            insert_row(V, g)
    if stop_at_one and 0 in V:
        return V
    changed = True
    while changed:
        changed = False
        for i in range(n):
            P = R.deg_mask[d] & R.not_var[i]
            pivp = {}
            kernel = []
            for row in list(V.values()):
                pr, full = row & P, row
                while pr:
                    lm = pr.bit_length() - 1
                    e = pivp.get(lm)
                    if e is None:
                        pivp[lm] = (pr, full)
                        break
                    pr ^= e[0]
                    full ^= e[1]
                if pr == 0:
                    kernel.append(full)
            for p in kernel:
                q = R.mul_var(p, i)
                assert q & outside == 0, "closure product left B_(<=d)"
                if insert_row(V, q):
                    changed = True
                    if stop_at_one and 0 in V:
                        return V
    return V


def pc_degree(R, S, d_start=0):
    for d in range(d_start, R.n + 1):
        if 0 in closure(R, S, d):
            return d
    raise AssertionError("1 not in Cl_n(S): closure bug or common zero")


def measure(R, S):
    af = axiom_floor(R, S)
    ns_mult, ns_full, ns_std = ns_degrees(R, S)
    pc = pc_degree(R, S, 0)
    cln_explicit = None
    if R.n <= EXPLICIT_CLN_MAX_N:
        cln_explicit = 0 in closure(R, S, R.n, stop_at_one=False)
    return dict(axiom_floor=af, ns_mult=ns_mult, ns_full=ns_full, ns_std=ns_std,
                pc=pc, cln_explicit=cln_explicit)


def invariant_violations(m, label):
    v = []
    if not (m["axiom_floor"] <= m["pc"]):
        v.append(f"{label}: axiom_floor {m['axiom_floor']} > pc {m['pc']}")
    if not (m["ns_mult"] <= m["ns_full"]):
        v.append(f"{label}: ns_mult {m['ns_mult']} > ns_full {m['ns_full']}")
    if not (m["ns_full"] <= m["ns_std"]):
        v.append(f"{label}: ns_full {m['ns_full']} > ns_std {m['ns_std']}")
    if not (m["pc"] <= m["ns_std"]):
        v.append(f"{label}: pc {m['pc']} > ns_std {m['ns_std']}")
    if m["cln_explicit"] is False:
        v.append(f"{label}: 1 not in explicitly computed Cl_n(S)")
    return v


# ---------------- controls ----------------
def control_fixture():
    R = ring(4)
    x1x2, x3x4, x2 = 1 << 0b0011, 1 << 0b1100, 1 << 0b0010
    x1x3, x4, x1x4 = 1 << 0b0101, 1 << 0b1000, 1 << 0b1001
    p = x1x2 ^ x3x4 ^ x2
    q = x1x3 ^ x3x4 ^ x4
    target = x1x3 ^ x1x4
    assert R.mul_var(p ^ q, 0) == target
    V = closure(R, [p, q], 2, stop_at_one=False)
    in_closure = in_span(V, target)
    span = {}
    insert_row(span, p)
    insert_row(span, q)
    in_gen_span = in_span(span, target)
    basis_only = {}
    for g in (p, q):
        insert_row(basis_only, g)
        for i in range(4):
            r = R.mul_var(g, i)
            if R.deg(r) <= 2:
                insert_row(basis_only, r)
    basis_only_has = in_span(basis_only, target)
    ok = in_closure and not in_gen_span
    return ok, dict(target_in_Cl2=in_closure, target_in_span_S=in_gen_span,
                    target_in_basis_only_closure=basis_only_has, dim_Cl2=len(V))


def ind_system(m):
    R = ring(m)
    x = lambda i: 1 << (1 << (i - 1))
    S = [x(1) ^ 1]
    for i in range(1, m):
        S.append((1 << ((1 << (i - 1)) | (1 << i))) ^ x(i))
    S.append(x(m))
    return R, S


def control_induction(log):
    rows = []
    failures = []
    for m in range(2, 13):
        t0 = time.time()
        R, S = ind_system(m)
        af = axiom_floor(R, S)
        ns_mult, ns_full, ns_std = ns_degrees(R, S)
        pc = pc_degree(R, S, 0)
        row = dict(m=m, axiom_floor=af, pc=pc, ns_mult=ns_mult, ns_full=ns_full,
                   ns_std=ns_std, seconds=round(time.time() - t0, 3))
        rows.append(row)
        log(f"  IND_{m:2d}: axiom_floor={af} pc={pc} ns_mult={ns_mult} ns_full={ns_full} "
            f"ns_std={ns_std} ({row['seconds']}s)")
        if pc != 2:
            failures.append(f"C2 IND_{m}: pc_deg={pc}, expected 2")
    fulls = [r["ns_full"] for r in rows]
    if any(fulls[i] > fulls[i + 1] for i in range(len(fulls) - 1)):
        failures.append(f"C2: ns_full not non-decreasing in m: {fulls}")
    m8 = next(r for r in rows if r["m"] == 8)
    if m8["ns_full"] <= 2:
        failures.append(f"C2 IND_8: ns_full={m8['ns_full']}, expected > 2")
    return rows, failures


# ---------------- main ----------------
def main():
    wmax = int(sys.argv[1])
    out = sys.argv[2]
    t0 = time.time()

    def log(s=""):
        print(s)
        sys.stdout.flush()

    report = dict(wmax_requested=wmax, tmax=TMAX, controls={}, control_failures=[],
                  invariant_violations=[], placements=[], per_width_max=[],
                  width_seconds={}, wmax_done=0)
    failures = report["control_failures"]
    rc = 1
    try:
        log("C1 fixture n=4 d=2 S={x1x2+x3x4+x2, x1x3+x3x4+x4}")
        fixture_ok, fx = control_fixture()
        log(f"  {fx} -> {'PASS' if fixture_ok else 'FAIL'}")
        report["controls"]["fixture"] = fx
        report["controls"]["fixture_ok"] = fixture_ok
        if not fixture_ok:
            failures.append(f"C1 fixture: {fx}")

        log("C2 induction principle IND_m, m=2..12")
        ind_rows, ind_fail = control_induction(log)
        report["controls"]["ind"] = ind_rows
        report["controls"]["ind_pc"] = [r["pc"] for r in ind_rows]
        report["controls"]["ind_ns_full"] = [r["ns_full"] for r in ind_rows]
        failures.extend(ind_fail)
        log(f"  -> {'PASS' if not ind_fail else 'FAIL: ' + '; '.join(ind_fail)}")
        log(f"  controls elapsed {time.time() - t0:.1f}s")

        log("\nplacements (support [a, a+w-1], tight, column at 0)")
        widths = []
        for w in range(1, wmax + 1):
            elapsed = time.time() - t0
            if w > REQUIRED_WMAX and elapsed >= SOFT_LIMIT:
                log(f"  stopping before w={w}: elapsed {elapsed:.1f}s >= {SOFT_LIMIT:.0f}s")
                break
            tw = time.time()
            rows = []
            aborted = False
            for a in range(-w, 2):
                if time.time() - t0 >= HARD_LIMIT:
                    log(f"  aborting w={w} at a={a}: elapsed {time.time() - t0:.1f}s >= {HARD_LIMIT:.0f}s")
                    aborted = True
                    break
                tp = time.time()
                R, hstar, S_g, S_D = build_systems(w, a)
                mg = measure(R, S_g)
                mD = measure(R, S_D)
                label = f"(w,a)=({w},{a})"
                viol = invariant_violations(mg, label + " S_g") + invariant_violations(mD, label + " S_D")
                report["invariant_violations"].extend(viol)
                row = dict(w=w, a=a, b=a + w - 1, n_free=R.n, hstar=hstar,
                           axiom_floor_g=mg["axiom_floor"], ns_mult_g=mg["ns_mult"],
                           ns_full_g=mg["ns_full"], ns_std_g=mg["ns_std"], pc_g=mg["pc"],
                           axiom_floor_D=mD["axiom_floor"], ns_mult_D=mD["ns_mult"],
                           ns_full_D=mD["ns_full"], ns_std_D=mD["ns_std"], pc_D=mD["pc"],
                           deg_max_g=max(R.deg(g) for g in S_g),
                           deg_max_D=max(R.deg(g) for g in S_D),
                           cln_explicit_g=mg["cln_explicit"], cln_explicit_D=mD["cln_explicit"],
                           seconds=round(time.time() - tp, 3))
                rows.append(row)
                log(f"  w={w:2d} a={a:3d} n={R.n:2d} h*={hstar:2d} |S|={len(S_g)} degmax={row['deg_max_g']}/{row['deg_max_D']} "
                    f"| S_g: floor={mg['axiom_floor']} pc={mg['pc']} ns_mult={mg['ns_mult']} ns_full={mg['ns_full']} ns_std={mg['ns_std']} "
                    f"| S_D: floor={mD['axiom_floor']} pc={mD['pc']} ns_mult={mD['ns_mult']} ns_full={mD['ns_full']} ns_std={mD['ns_std']} "
                    f"| {row['seconds']}s" + (f" | VIOLATION: {'; '.join(viol)}" if viol else ""))
            if aborted:
                break
            report["placements"].extend(rows)
            keys = ["pc_g", "pc_D", "ns_full_g", "ns_full_D", "ns_mult_g", "ns_mult_D",
                    "axiom_floor_g", "axiom_floor_D", "ns_std_g", "ns_std_D"]
            wm = dict(w=w, n_free=max(w - 2, 0), placements=len(rows),
                      hstar_max=max(r["hstar"] for r in rows))
            for k in keys:
                wm[k] = max(r[k] for r in rows)
            wm["seconds"] = round(time.time() - tw, 3)
            report["per_width_max"].append(wm)
            report["width_seconds"][str(w)] = wm["seconds"]
            report["wmax_done"] = w
            widths.append(w)
            log(f"  width {w} done in {wm['seconds']}s, cumulative {time.time() - t0:.1f}s")

        log("\nper-width maxima")
        log("   w  n  #pl h*max | pc_g pc_D | nsF_g nsF_D | nsM_g nsM_D | floor_g floor_D | nsStd_g nsStd_D | seconds")
        for wm in report["per_width_max"]:
            log(f"  {wm['w']:2d} {wm['n_free']:2d} {wm['placements']:3d} {wm['hstar_max']:4d}  | "
                f"{wm['pc_g']:4d} {wm['pc_D']:4d} | {wm['ns_full_g']:5d} {wm['ns_full_D']:5d} | "
                f"{wm['ns_mult_g']:5d} {wm['ns_mult_D']:5d} | {wm['axiom_floor_g']:7d} {wm['axiom_floor_D']:7d} | "
                f"{wm['ns_std_g']:7d} {wm['ns_std_D']:7d} | {wm['seconds']}")

        log("\nC3 checked-in panel reproduction (w <= 11)")
        pl11 = [r for r in report["placements"] if r["w"] <= REQUIRED_WMAX]
        stair = [wm["ns_mult_g"] for wm in report["per_width_max"] if wm["w"] <= REQUIRED_WMAX]
        hmax = max((r["hstar"] for r in pl11), default=None)
        hmax_at = [(r["w"], r["a"]) for r in pl11 if r["hstar"] == hmax]
        c3 = dict(placements=len(pl11), hstar_max=hmax, hstar_max_at=hmax_at,
                  ns_mult_g_max_per_width=stair, expected=EXPECTED_STAIRCASE)
        c3_ok = (report["wmax_done"] >= REQUIRED_WMAX and len(pl11) == 88 and hmax == 15
                 and hmax_at == [(9, -9)] and stair == EXPECTED_STAIRCASE)
        report["controls"]["panel"] = c3
        report["controls"]["panel_staircase_ok"] = c3_ok
        log(f"  {c3} -> {'PASS' if c3_ok else 'FAIL'}")
        if not c3_ok:
            failures.append(f"C3 panel: {c3}")

        inv_ok = not report["invariant_violations"]
        report["controls"]["invariants_ok"] = inv_ok
        log(f"\ninvariants: {'PASS' if inv_ok else 'FAIL'}")
        for v in report["invariant_violations"]:
            log(f"  {v}")
        all_pl = report["placements"]
        report["max_degree_seen"] = dict(
            pc=max((max(r["pc_g"], r["pc_D"]) for r in all_pl), default=None),
            ns_full=max((max(r["ns_full_g"], r["ns_full_D"]) for r in all_pl), default=None),
            ns_std=max((max(r["ns_std_g"], r["ns_std_D"]) for r in all_pl), default=None),
            ns_mult=max((max(r["ns_mult_g"], r["ns_mult_D"]) for r in all_pl), default=None),
            generator=max((max(r["deg_max_g"], r["deg_max_D"]) for r in all_pl), default=None))
        rc = 0 if (not failures and inv_ok) else 1
    except BaseException as e:
        report["error"] = repr(e)
        log(f"HARD FAILURE: {e!r}")
        raise
    finally:
        report["seconds"] = round(time.time() - t0, 3)
        report["rc"] = rc
        with open(out, "w") as fh:
            json.dump(report, fh, indent=1)
        log(f"\nelapsed {report['seconds']}s wmax_done={report['wmax_done']} rc={rc}")
    sys.exit(rc)


if __name__ == "__main__":
    main()
