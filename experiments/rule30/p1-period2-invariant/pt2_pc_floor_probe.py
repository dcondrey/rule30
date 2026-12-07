"""PT2 floor probe: where the full-degree generators g_t sit, and what the
even-weight generators leave alive, for every tight placement w = 4..WMAX.

Reuses pt2_pc_degree (build_systems, axiom_floor, Ring) for the placement
systems; adds nothing but degrees, common-zero sets and the t0 test.

Per placement (w, a), b = a + w - 1, n = w - 2 free bits at positions a+1..b-1:
  deg g_t for t = 0..h*        (deg g_t = n iff the truth table has odd weight)
  T_n   = {t <= h* : deg g_t = n},  minTn = min T_n
  mono  = T_n is an upper interval of [0, h*]
  t0    = max(b-1, 1-a)  (both support edges inside the light cone [-t+2, t]
          of the general top monomial of f_t)
  Z     = common zero set of {g_t : t <= h*, deg g_t < n}   (nonempty iff floor = n)
  V     = common zero set of {g_0..g_{h*-1}}                (survivors through h*-1)

Usage: uv run --no-project python pt2_pc_floor_probe.py [WMAX]
       uv run --no-project python pt2_pc_floor_probe.py --wide [WLO WHI]
The --wide mode (default 15..20) computes only h*, deg g_t for t <= h*, the
axiom floor and max_t deg g_t per placement (no closure, no NS solves), with
a fast Ring constructor (mask doubling instead of the per-bit loop, which is
quadratic in 2^n and unusable at n >= 14) registered in pt2's ring cache.
Exit status is nonzero on any control failure or hard assertion.
"""
import sys
sys.dont_write_bytecode = True
import os, json, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pt2_pc_degree as pt2  # noqa: E402

RECORD = os.path.join(HERE, "pt2_pc_degree.json")


def seed_str(u, n):
    return "".join("1" if (u >> i) & 1 else "0" for i in range(n))


def bits(z):
    out = []
    while z:
        lsb = z & -z
        out.append(lsb.bit_length() - 1)
        z ^= lsb
    return out


def classify(s):
    n = len(s)
    if s == "1" * n:
        return "all-ones"
    if s == "0" * n:
        return "all-zeros"
    if s == ("10" * n)[:n] or s == ("01" * n)[:n]:
        return "alternating"
    return "other"


class FastRing(pt2.Ring):
    """Same layout and methods as pt2.Ring; masks built by doubling."""

    def __init__(self, n):
        self.n = n
        self.N = N = 1 << n
        self.ALL = ALL = (1 << N) - 1
        self.var_mask = []
        self.not_var = []
        for i in range(n):
            half = 1 << i
            m = ((1 << half) - 1) << half
            period = half << 1
            while period < N:
                m |= m << period
                period <<= 1
            self.var_mask.append(m)
            self.not_var.append(ALL ^ m)
        dm = [1]
        for i in range(n):
            shift = 1 << i
            dm = [dm[0]] + [dm[k] | (dm[k - 1] << shift) for k in range(1, i + 1)] + [dm[i] << shift]
        self.deg_mask = dm
        self.le_mask = []
        acc = 0
        for k in range(n + 1):
            acc |= dm[k]
            self.le_mask.append(acc)


def control_fast_ring(nmax=10):
    bad = []
    for n in range(0, nmax + 1):
        A, B = pt2.Ring(n), FastRing(n)
        if not (A.N == B.N and A.ALL == B.ALL and A.var_mask == B.var_mask and A.not_var == B.not_var
                and A.deg_mask == B.deg_mask and A.le_mask == B.le_mask):
            bad.append(n)
    return bad


def light_placement(w, a):
    R, hstar, S_g, _ = pt2.build_systems(w, a)
    degs = [R.deg(g) for g in S_g]
    floor = pt2.axiom_floor(R, S_g)
    return dict(w=w, a=a, b=a + w - 1, n=R.n, hstar=hstar, degs=degs, floor=floor,
                maxdeg=max(degs), Tn=[t for t in range(hstar + 1) if degs[t] == R.n])


def wide_main(wlo, whi, per_width_limit=120.0):
    t_start = time.time()
    failures = []

    def log(s=""):
        print(s)
        sys.stdout.flush()

    bad = control_fast_ring()
    log(f"C2 FastRing == pt2.Ring masks for n=0..10: {'PASS' if not bad else 'FAIL ' + repr(bad)}")
    if bad:
        failures.append(f"C2: {bad}")
    for n in range(0, whi - 1):
        tr = time.time()
        pt2._rings[n] = FastRing(n)
        if n >= 12:
            log(f"  FastRing({n}) built in {time.time() - tr:.2f}s")

    record = {}
    with open(RECORD) as fh:
        for r in json.load(fh)["placements"]:
            record[(r["w"], r["a"])] = r
    log("C3 w=14 reproduction of h* and floor from pt2_pc_degree.json on the light path")
    mism = []
    for a in range(-14, 2):
        p = light_placement(14, a)
        rec = record[(14, a)]
        if rec["hstar"] != p["hstar"] or rec["axiom_floor_g"] != p["floor"] or rec["deg_max_g"] != p["maxdeg"]:
            mism.append((a, rec["hstar"], p["hstar"], rec["axiom_floor_g"], p["floor"], rec["deg_max_g"], p["maxdeg"]))
    log(f"  16 placements, mismatches (a, h* rec/new, floor rec/new, maxdeg rec/new): {mism} -> "
        f"{'PASS' if not mism else 'FAIL'}")
    if mism:
        failures.append(f"C3: {mism}")
    w14_ok = not mism

    ref_hstar = {-8: 8, -7: 10, -6: 10, -5: 9, -4: 4, -3: 6, -2: 3, -1: 8, 0: 0, 1: 2}
    per_width = []
    stopped = None
    log("\nplacements (light path)")
    log("   w   a   b  n  h* floor maxdeg  lb=max(b-1,-a)  T_n  degs")
    for w in range(wlo, whi + 1):
        tw = time.time()
        rows = []
        for a in range(-w, 2):
            p = light_placement(w, a)
            rows.append(p)
            lb = max(p["b"] - 1, -a)
            viol = [t for t in p["Tn"] if t < lb]
            if viol:
                failures.append(f"(w,a)=({w},{a}): deg g_t = n at t={viol} < max(b-1,-a)={lb}")
            log(f"  {w:2d} {a:3d} {p['b']:3d} {p['n']:2d} {p['hstar']:3d} {p['floor']:5d} {p['maxdeg']:6d}  "
                f"{lb:14d}  {p['Tn']}  {p['degs']}" + (f"  VIOLATION {viol}" if viol else ""))
        n = w - 2
        hmax = max(p["hstar"] for p in rows)
        fmax = max(p["floor"] for p in rows)
        hby = {p["a"]: p["hstar"] for p in rows if p["a"] >= -8}
        wm = dict(w=w, n=n, hstar_max=hmax, hstar_argmax_a=[p["a"] for p in rows if p["hstar"] == hmax],
                  floor_max=fmax, floor_argmax_a=[p["a"] for p in rows if p["floor"] == fmax],
                  floor_eq_n=(fmax == n),
                  block_still_full=[p["a"] for p in rows if p["a"] in (-7, -6, -5) and p["floor"] == n],
                  hstar_by_a=hby, hstar_by_a_matches_w10_14=(hby == ref_hstar),
                  maxdeg_max=max(p["maxdeg"] for p in rows),
                  floor_eq_maxdeg_everywhere=all(p["floor"] == p["maxdeg"] for p in rows),
                  floor_below_maxdeg_at=[(p["a"], p["floor"], p["maxdeg"]) for p in rows if p["floor"] < p["maxdeg"]],
                  Tn_nonempty_a=[p["a"] for p in rows if p["Tn"]],
                  seconds=round(time.time() - tw, 1))
        per_width.append(wm)
        log(f"  width {w}: n={n} h*max={hmax} at a={wm['hstar_argmax_a']} floor_max={fmax} at a={wm['floor_argmax_a']} "
            f"floor=n:{wm['floor_eq_n']} block(-7,-6,-5) full at {wm['block_still_full']} "
            f"h*(a>=-8) matches w10..14: {wm['hstar_by_a_matches_w10_14']} ({wm['seconds']}s)")
        if wm["seconds"] > per_width_limit:
            stopped = w
            log(f"  width {w} took {wm['seconds']}s > {per_width_limit:.0f}s: stopping after it")
            break

    first_below = next((wm["w"] for wm in per_width if not wm["floor_eq_n"]), None)
    log("\nsummary")
    for wm in per_width:
        log(f"  w={wm['w']} n={wm['n']} h*max={wm['hstar_max']}@{wm['hstar_argmax_a']} floor_max={wm['floor_max']}@{wm['floor_argmax_a']} "
            f"eq_n={wm['floor_eq_n']} block_full={wm['block_still_full']} h*_by_a={wm['hstar_by_a']} "
            f"h*match={wm['hstar_by_a_matches_w10_14']} maxdeg_max={wm['maxdeg_max']} "
            f"floor<maxdeg at {wm['floor_below_maxdeg_at']} Tn_nonempty_a={wm['Tn_nonempty_a']}")
    log(f"  first w with max floor < n: {first_below}; stopped early after w={stopped}")
    rc = 0 if not failures else 1
    for f in failures:
        log(f"FAILURE: {f}")
    log(json.dumps(dict(per_width=per_width, first_w_below_n=first_below, w14_crosscheck_ok=w14_ok,
                        stopped_after_w=stopped, rc=rc, seconds=round(time.time() - t_start, 1))))
    log(f"\nelapsed {time.time() - t_start:.1f}s rc={rc}")
    sys.exit(rc)


def control_general_top_monomial(tmax=7):
    """C0: the unconstrained centre polynomial f_t (all of [-t, t] free) has a
    unique top-degree monomial x_{-t+2} ... x_t, degree 2t-1, for t = 3..tmax.
    t = 1 (degree 2, top x_0 x_1) and t = 2 (degree 3, tops x_{-1}x_1x_2 and
    x_0x_1x_2) are the small-t exceptions and are asserted as such."""
    bad = []
    measured = []
    for t in range(1, tmax + 1):
        m = 2 * t + 1
        R = pt2.ring(m)
        cells = {-t + i: R.var_mask[i] for i in range(m)}
        lo, hi = -t, t
        for _ in range(t):
            new = {}
            for x in range(lo - 1, hi + 2):
                l, c, r = cells.get(x - 1, 0), cells.get(x, 0), cells.get(x + 1, 0)
                new[x] = l ^ c ^ r ^ (c & r)
            cells = new
            lo, hi = lo - 1, hi + 1
        anf = R.mobius(cells[0])
        d = R.deg(anf)
        tops = sorted(sorted(i - t for i in bits(u)) for u in bits(anf & R.deg_mask[d]))
        measured.append((t, d, tops))
        if t == 1:
            ok = d == 2 and tops == [[0, 1]]
        elif t == 2:
            ok = d == 3 and tops == [[-1, 1, 2], [0, 1, 2]]
        else:
            ok = d == 2 * t - 1 and tops == [list(range(-t + 2, t + 1))]
        if not ok:
            bad.append((t, d, tops))
    return bad, measured


def probe_placement(w, a):
    R, hstar, S_g, _ = pt2.build_systems(w, a)
    n = R.n
    b = a + w - 1
    tts = [R.mobius(g) for g in S_g]
    degs = [R.deg(g) for g in S_g]
    for t in range(hstar + 1):
        assert (degs[t] == n) == (tts[t].bit_count() & 1 == 1), \
            f"(w,a)=({w},{a}) t={t}: deg==n disagrees with odd weight"
    floor = pt2.axiom_floor(R, S_g)
    Tn = [t for t in range(hstar + 1) if degs[t] == n]
    minTn = Tn[0] if Tn else None
    mono = (Tn == list(range(minTn, hstar + 1))) if Tn else True
    t0 = max(b - 1, 1 - a)
    q2_exc = [t for t in range(hstar + 1) if (degs[t] == n) != (t >= t0)]
    q2_exc_full_early = [t for t in q2_exc if degs[t] == n]      # full degree before t0
    q2_exc_low_late = [t for t in q2_exc if degs[t] < n]         # below full degree at/after t0
    Z = R.ALL
    for t in range(hstar + 1):
        if degs[t] < n:
            Z &= R.zero_set(tts[t])
    V = R.ALL
    for t in range(hstar):
        V &= R.zero_set(tts[t])
    assert (floor == n) == (Z != 0), f"(w,a)=({w},{a}): floor/Z mismatch"
    assert V != 0, f"(w,a)=({w},{a}): V_(h*-1) empty"
    zs = [seed_str(u, n) for u in bits(Z)]
    vs = [seed_str(u, n) for u in bits(V)]
    return dict(w=w, a=a, b=b, n=n, hstar=hstar, t0=t0, degs=degs, Tn=Tn, minTn=minTn,
                mono=mono, floor=floor, q2_exc=q2_exc, q2_full_early=q2_exc_full_early,
                q2_low_late=q2_exc_low_late, Z=zs, V=vs, Z_eq_V=(Z == V),
                V_sub_Z=(V & ~Z == 0))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--wide":
        wlo = int(sys.argv[2]) if len(sys.argv) > 2 else 15
        whi = int(sys.argv[3]) if len(sys.argv) > 3 else 20
        wide_main(wlo, whi)
        return
    wmax = int(sys.argv[1]) if len(sys.argv) > 1 else 14
    t_start = time.time()
    failures = []

    def log(s=""):
        print(s)
        sys.stdout.flush()

    bad, measured = control_general_top_monomial()
    log("C0 top-degree monomials of the unconstrained f_t (positions), t=1..7:")
    for t, d, tops in measured:
        log(f"  t={t} deg={d} tops={tops}")
    log(f"  t=1: deg 2 top [0,1]; t=2: deg 3 tops [-1,1,2],[0,1,2]; t>=3: unique [-t+2,t], deg 2t-1: "
        f"{'PASS' if not bad else 'FAIL ' + repr(bad)}")
    if bad:
        failures.append(f"C0: {bad}")

    record = {}
    if os.path.exists(RECORD):
        with open(RECORD) as fh:
            for r in json.load(fh)["placements"]:
                record[(r["w"], r["a"])] = r

    rows = []
    log("\nper placement (Z, V as bit strings over positions a+1..b-1, low position first)")
    log("   w   a   b  n  h*  t0 minTn mono floor  |Z| |V| Z==V  T_n / Z")
    for w in range(4, wmax + 1):
        for a in range(-w, 2):
            p = probe_placement(w, a)
            rows.append(p)
            rec = record.get((w, a))
            if rec is not None and (rec["hstar"] != p["hstar"] or rec["axiom_floor_g"] != p["floor"]):
                failures.append(f"C1 (w,a)=({w},{a}): record h*={rec['hstar']} floor={rec['axiom_floor_g']} "
                                f"vs probe h*={p['hstar']} floor={p['floor']}")
            zdisp = ",".join(p["Z"]) if len(p["Z"]) <= 4 else f"{len(p['Z'])} seeds"
            tn = f"{p['Tn'][0]}..{p['Tn'][-1]}" if p["mono"] and p["Tn"] else str(p["Tn"])
            log(f"  {w:2d} {a:3d} {p['b']:3d} {p['n']:2d} {p['hstar']:3d} {p['t0']:3d} "
                f"{str(p['minTn']):>5} {'y' if p['mono'] else 'N':>4} {p['floor']:5d} "
                f"{len(p['Z']):4d} {len(p['V']):3d} {'y' if p['Z_eq_V'] else 'n':>4}  "
                f"{tn} / {zdisp}")
    log(f"C1 h*, floor agree with pt2_pc_degree.json at {sum(1 for p in rows if (p['w'],p['a']) in record)} "
        f"placements: {'PASS' if not any(f.startswith('C1') for f in failures) else 'FAIL'}")

    # ---------------- Q1 ----------------
    log("\nQ1 degree profile")
    with_Tn = [p for p in rows if p["Tn"]]
    mono_exc = [p for p in rows if not p["mono"]]
    log(f"  placements: {len(rows)}; with some full-degree generator (T_n nonempty): {len(with_Tn)}; "
        f"T_n empty: {len(rows) - len(with_Tn)}")
    log(f"  monotone (T_n an upper interval [minTn, h*]) at {len(rows) - len(mono_exc)}/{len(rows)}; "
        f"exceptions: {len(mono_exc)}")
    for p in mono_exc:
        log(f"    (w,a)=({p['w']},{p['a']}) n={p['n']} h*={p['hstar']} degs={p['degs']} T_n={p['Tn']}")
    prof_by_gap = {}
    for p in with_Tn:
        prof_by_gap.setdefault(p["hstar"] - p["minTn"], []).append((p["w"], p["a"]))
    log(f"  h* - minTn distribution over T_n-nonempty placements: "
        f"{ {k: len(v) for k, v in sorted(prof_by_gap.items())} }")
    below = {}
    for p in rows:
        for t, d in enumerate(p["degs"]):
            if d < p["n"]:
                below.setdefault(p["n"] - d, 0)
                below[p["n"] - d] += 1
    log(f"  n - deg g_t histogram over all (placement, t<=h*) with deg < n: {dict(sorted(below.items()))}")

    # ---------------- Q2 ----------------
    log("\nQ2 conjecture: deg g_t = n iff t >= t0 := max(b-1, 1-a), for all t <= h*")
    pairs = sum(len(p["degs"]) for p in rows)
    exc_pairs = sum(len(p["q2_exc"]) for p in rows)
    exc_pl = [p for p in rows if p["q2_exc"]]
    early = [p for p in rows if p["q2_full_early"]]
    late = [p for p in rows if p["q2_low_late"]]
    log(f"  (placement, t) pairs tested: {pairs}; exceptions: {exc_pairs} at {len(exc_pl)} placements")
    log(f"  direction 'deg = n  =>  t >= t0' fails at {sum(len(p['q2_full_early']) for p in early)} pairs, "
        f"{len(early)} placements")
    log(f"  direction 't >= t0  =>  deg = n' fails at {sum(len(p['q2_low_late']) for p in late)} pairs, "
        f"{len(late)} placements")
    for p in exc_pl[:40]:
        log(f"    (w,a)=({p['w']},{p['a']}) b={p['b']} n={p['n']} h*={p['hstar']} t0={p['t0']} "
            f"T_n={p['Tn']} full-before-t0={p['q2_full_early']} low-at/after-t0={p['q2_low_late']} degs={p['degs']}")
    if len(exc_pl) > 40:
        log(f"    ... {len(exc_pl) - 40} more")
    min_eq_t0 = [p for p in with_Tn if p["minTn"] == p["t0"]]
    log(f"  minTn == t0 at {len(min_eq_t0)}/{len(with_Tn)} T_n-nonempty placements")
    dist = {}
    for p in with_Tn:
        dist.setdefault(p["minTn"] - p["t0"], []).append((p["w"], p["a"]))
    log(f"  minTn - t0 distribution: { {k: len(v) for k, v in sorted(dist.items())} }; "
        f"negative at {[v for k, v in dist.items() if k < 0]}")
    # weaker left bound from the light cone alone: interior inside [-t, t] needs t >= -a-1;
    # x_(-t) enters f_t linearly and alone, so t >= -a.  t0 sharpens this to 1-a.
    t0w_exc = [(p["w"], p["a"], t) for p in rows for t in p["Tn"] if t < max(p["b"] - 1, -p["a"])]
    log(f"  'deg g_t = n  =>  t >= max(b-1, -a)' fails at {len(t0w_exc)} pairs: {t0w_exc}")
    at_minus_a = [(p["w"], p["a"], p["degs"][-p["a"]]) for p in rows
                  if 0 <= -p["a"] <= p["hstar"] and p["b"] - 1 <= -p["a"] and p["degs"][-p["a"]] == p["n"]]
    log(f"  deg g_t = n at t = -a (one step before the left-edge bound 1-a, with b-1 <= -a): "
        f"{len(at_minus_a)} placements {at_minus_a}")
    empty_iff = [p for p in rows if (not p["Tn"]) != (p["hstar"] < p["t0"])]
    log(f"  'T_n empty iff h* < t0' fails at {len(empty_iff)} placements: "
        f"{[(p['w'], p['a'], p['hstar'], p['t0'], p['Tn']) for p in empty_iff]}")
    first_reach = [p for p in rows if p["hstar"] >= p["t0"] and p["degs"][p["t0"]] != p["n"]]
    log(f"  deg g_(t0) < n although t0 <= h* at {len(first_reach)} placements: "
        f"{[(p['w'], p['a'], p['t0'], p['degs'][p['t0']]) for p in first_reach]}")

    # ---------------- Q3 ----------------
    log("\nQ3 floor = n placements: the common-zero set Z of the even-weight generators")
    fl = [p for p in rows if p["floor"] == p["n"]]
    log(f"  floor = n at {len(fl)}/{len(rows)} placements")
    hs_ge_min = [p for p in rows if (p["floor"] == p["n"]) != (p["Tn"] != [] and p["hstar"] >= p["minTn"])]
    log(f"  'floor = n iff T_n nonempty (h* >= minTn)' fails at {len(hs_ge_min)}: "
        f"{[(p['w'], p['a']) for p in hs_ge_min]}")
    zsizes = {}
    for p in fl:
        zsizes.setdefault(len(p["Z"]), 0)
        zsizes[len(p["Z"])] += 1
    log(f"  |Z| distribution: {dict(sorted(zsizes.items()))}; single seed at {zsizes.get(1, 0)}/{len(fl)}")
    log(f"  Z == V_(h*-1) at {sum(1 for p in fl if p['Z_eq_V'])}/{len(fl)}; "
        f"V_(h*-1) subset of Z at {sum(1 for p in fl if p['V_sub_Z'])}/{len(fl)}")
    log(f"  h* == minTn (only the last generator has full degree) at {sum(1 for p in fl if p['hstar'] == p['minTn'])}/{len(fl)}")
    cls = {}
    for p in fl:
        for s in p["Z"]:
            c = classify(s)
            cls[c] = cls.get(c, 0) + 1
    log(f"  seed classes over all seeds in Z: {cls}")
    log("   w   a   b  n  h* minTn |Z| |V|  Z (positions a+1..b-1)                 V_(h*-1)")
    for p in fl:
        z = ",".join(p["Z"]) if len(p["Z"]) <= 3 else f"{len(p['Z'])} seeds: " + ",".join(p["Z"][:2]) + ",..."
        v = ",".join(p["V"]) if len(p["V"]) <= 3 else f"{len(p['V'])} seeds"
        log(f"  {p['w']:2d} {p['a']:3d} {p['b']:3d} {p['n']:2d} {p['hstar']:3d} {p['minTn']:5d} "
            f"{len(p['Z']):3d} {len(p['V']):3d}  {z:<40} {v}")
    # Z seeds with the fixed ones re-attached, to see the full support word
    log("  full support words x_a..x_b (edges fixed 1) of every seed in Z, floor = n placements:")
    for p in fl:
        words = ["1" + s + "1" for s in p["Z"]]
        log(f"    (w,a)=({p['w']},{p['a']}): {' '.join(words)}")
    # is the Z seed the same word across placements sharing (w)? are they shifts/reversals of each other?
    log("  shared Z words across widths (word -> placements):")
    wordmap = {}
    for p in fl:
        for s in p["Z"]:
            wordmap.setdefault("1" + s + "1", []).append((p["w"], p["a"]))
    for wd, pl in sorted(wordmap.items(), key=lambda kv: (len(kv[0]), kv[0])):
        if len(pl) > 1:
            log(f"    {wd}: {pl}")
    rev = sum(1 for wd in wordmap if wd[::-1] in wordmap and wd[::-1] != wd)
    pal = sum(1 for wd in wordmap if wd[::-1] == wd)
    log(f"  distinct Z words: {len(wordmap)}; palindromes: {pal}; words whose reversal is also a Z word: {rev}")

    # ---------------- Q4 ----------------
    log("\nQ4 floor < n placements")
    lo = [p for p in rows if p["floor"] < p["n"]]
    none_reached = [p for p in lo if not p["Tn"]]
    reached_but_low = [p for p in lo if p["Tn"]]
    log(f"  floor < n at {len(lo)}/{len(rows)}; of these T_n empty (no full-degree generator before h*): "
        f"{len(none_reached)}; T_n nonempty yet floor < n: {len(reached_but_low)}")
    for p in reached_but_low:
        log(f"    (w,a)=({p['w']},{p['a']}) n={p['n']} h*={p['hstar']} floor={p['floor']} T_n={p['Tn']} degs={p['degs']}")
    gap = {}
    for p in lo:
        gap.setdefault(p["n"] - p["floor"], 0)
        gap[p["n"] - p["floor"]] += 1
    log(f"  n - floor distribution: {dict(sorted(gap.items()))}")
    fm = {}
    for p in lo:
        fm.setdefault((p["floor"] - max(p["degs"])), 0)
        fm[p["floor"] - max(p["degs"])] += 1
    log(f"  floor - max deg g_t distribution over floor < n: {dict(sorted(fm.items()))}")
    log(f"    floor < max deg g_t at: "
        f"{[(p['w'], p['a'], p['floor'], max(p['degs']), p['degs']) for p in lo if p['floor'] < max(p['degs'])]}")
    t0_iff = [p for p in rows if (p["floor"] == p["n"]) != (p["hstar"] >= p["t0"])]
    log(f"  'floor = n iff h* >= t0' fails at {len(t0_iff)} placements: "
        f"{[(p['w'], p['a'], p['hstar'], p['t0'], p['floor'], p['n']) for p in t0_iff]}")

    # ---------------- Q5 ----------------
    log("\nQ5 per width: placements attaining floor = n")
    log("   w  n  a-range   floor=n at a (h*, t0)                              argmax h* a's   t0-min a's   floor=n includes argmax h*?")
    for w in range(4, wmax + 1):
        pw = [p for p in rows if p["w"] == w]
        hmax = max(p["hstar"] for p in pw)
        amax = [p["a"] for p in pw if p["hstar"] == hmax]
        t0min = min(p["t0"] for p in pw)
        at0 = [p["a"] for p in pw if p["t0"] == t0min]
        fw = [p for p in pw if p["floor"] == p["n"]]
        desc = " ".join(f"{p['a']}({p['hstar']},{p['t0']})" for p in fw)
        inc = all(a in [p["a"] for p in fw] for a in amax)
        log(f"  {w:2d} {w-2:2d}  [{-w},1]  {desc:<50} {str(amax):<15} {str(at0):<12} {'y' if inc else 'n'}")
    log("  a of floor = n placements relative to the t0-minimising centre a_c = (3-w)/2:")
    for w in range(4, wmax + 1):
        pw = [p for p in rows if p["w"] == w and p["floor"] == p["n"]]
        ac = (3 - w) / 2
        log(f"    w={w:2d} a_c={ac:5.1f}: offsets {[round(p['a'] - ac, 1) for p in pw]}, "
            f"h*-t0 slack {[p['hstar'] - p['t0'] for p in pw]}")

    log("  per a: (w: h*, floor==n?) across widths, and distinct left parts x_a..x_0 of the Z seeds")
    for a in range(-wmax, 2):
        pa = [p for p in rows if p["a"] == a]
        if not pa:
            continue
        seq = " ".join(f"{p['w']}:{p['hstar']}{'*' if p['floor'] == p['n'] else ''}" for p in pa)
        lefts = set()
        for p in pa:
            if p["floor"] == p["n"]:
                for s in p["Z"]:
                    lefts.add(("1" + s + "1")[:1 - a] if a <= 0 else "")
        log(f"    a={a:3d}: {seq:<60} left parts of Z: {sorted(lefts)}")
    hstab = []
    for a in range(-wmax, 2):
        pa = [p for p in rows if p["a"] == a and p["w"] >= 10]
        if len(pa) >= 2:
            hstab.append((a, sorted(set(p["hstar"] for p in pa))))
    log(f"  h* by a over w>=10 (a: distinct h* values): {hstab}")

    rc = 0 if not failures else 1
    for f in failures:
        log(f"FAILURE: {f}")
    log(f"\nelapsed {time.time() - t_start:.1f}s wmax={wmax} placements={len(rows)} rc={rc}")
    sys.exit(rc)


if __name__ == "__main__":
    main()
