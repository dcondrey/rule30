"""Candidate ranks for the left period-two obligation, tested on complete event-to-event segments.

Setting (RESULTS.md section 1): zero-wall half-line, row x (bit m-1 = cell -m), double step
y = F^2(x) taken only when (L1) holds at x (cells -1, -2 differ).  Every surviving double step is
one event, so an event-to-event segment is one double step, and a rank is a function Phi on finite
rows with Phi >= 0 and Phi(F^2 x) <= Phi(x) - 1 whenever (L1) holds at x.  Such a Phi exists iff
S3 holds (K itself is one); the question is whether a structural one does.  A rank forces
Phi(x) >= K(x), so each candidate is tested two ways on the domain:
  descent   : Phi(y) <= Phi(x) - 1 on every transition;  weak: Phi(y) <= Phi(x) everywhere and
              strict on the transitions past the controllable phase of the originating seed;
  domination: Phi(x) >= K(x) on every row.
Domain: every seed of width <= WTEST (exhaustive) and its whole surviving orbit, the argmax seeds of
the census (bl_census output, widths up to 70) and the checkerboard-tail seeds v (01)^j, with orbits.

Then an additive class is tested by linear programming: Phi = c0 + sum_f c_f * N_f(x) + sum_u
d_u [x_1..x_r = u], with N_f the number of occurrences of the factor f (|f| <= 3) in 000x and the
one-hot right-anchored window of length r = 6; LP feasibility (HiGHS) of Phi >= 0 and the descent
inequalities over all distinct (feature, successor-feature) pairs.

usage: ranks.py WFIT WTEST CENSUS_TXT[,CENSUS_TXT...] OUT.json
  (LP fitted on the exhaustive seeds of width <= WFIT, then checked on the whole test domain:
   seeds of width <= WTEST, census argmax seeds and their orbits, v (01)^j for |v| <= 4, j <= 120)
"""
import json
import re
import sys
import time

import numpy as np


def step(x):
    return (x >> 1) ^ (x | (x << 1))


def alive(x):
    return ((x ^ (x >> 1)) & 1) == 1


def orbit(x):
    rows = [x]
    while alive(rows[-1]):
        rows.append(step(step(rows[-1])))
    return rows  # last row is dead; K = len(rows) - 1


def width(x):
    return x.bit_length()


def shield(x):
    """length of the maximal block x_1 x_2 ... = 1 0 1 0 ... at the wall"""
    a = 0
    while a < width(x) and ((x >> a) & 1) == ((a + 1) & 1):
        a += 1
    return a


def defects(x):
    w = width(x)
    if w < 2:
        return 0
    m = (1 << (w - 1)) - 1
    return bin(~(x ^ (x >> 1)) & m).count("1")


def ether_dist(x):
    w = width(x)
    b = sum(1 << i for i in range(0, w, 2))  # cells -1, -3, ... = 1
    return bin((x ^ b) & ((1 << w) - 1)).count("1")


def runs(x):
    return width(x) - defects(x)


def count_fac(x, f):
    s = "000" + format(x, "b")
    return sum(1 for i in range(len(s) - len(f) + 1) if s[i:i + len(f)] == f)


CANDIDATES = {
    "width": width,
    "ones": lambda x: bin(x).count("1"),
    "defects (adjacent equal pairs)": defects,
    "runs": runs,
    "zeros inside support": lambda x: width(x) - bin(x).count("1"),
    "shield a(x) (wall checkerboard block)": shield,
    "half shield ceil(a/2)": lambda x: (shield(x) + 1) // 2,
    "core w - a (left of the shield)": lambda x: width(x) - shield(x),
    "ether distance (Hamming to checkerboard)": ether_dist,
    "count of 00 in support": lambda x: format(x, "b").count("00"),
    "count of 11 in support": lambda x: count_fac(x, "11"),
    "first defect from the wall": lambda x: shield(x) + 1,
    "width minus twice defects": lambda x: width(x) - 2 * defects(x),
    "defects plus half shield": lambda x: defects(x) + (shield(x) + 1) // 2,
}


def C_k_holds(x, k):
    """(L1) at step k for the row x (prefix bits beyond its width are zero)"""
    for _ in range(k):
        if not alive(x):
            return False
        x = step(step(x))
    return alive(x)


def sample_live(w, rng):
    """uniform seed of width w among those passing the controllable phase (halving bijection):
    x_(2k+1) free, x_(2k+2) the unique value keeping C_k, while 2k+2 <= w-1; then x_w = 1."""
    x = 0
    m = 0
    while m + 2 <= w - 1:
        x |= rng.getrandbits(1) << m          # x_(m+1)
        k = m // 2
        if not C_k_holds(x, k):
            x ^= 1 << (m + 1)                 # x_(m+2) = 1 restores C_k (left permutivity)
        m += 2
    if m < w - 1:
        x |= rng.getrandbits(1) << m
    x |= 1 << (w - 1)
    return x


def domain(wmax, census, cb_j):
    """(seed, tag) list: every seed of width <= wmax, census argmax seeds, v (01)^j for |v| <= 4,
    and 200 uniform controllable-phase survivors at each width 40, 60, 80."""
    import random
    rng = random.Random(2026)
    out = []
    for w in (40, 60, 80):
        for _ in range(200):
            x = sample_live(w, rng)
            assert len(orbit(x)) - 1 >= (w - 1) // 2, (w, format(x, "b"))
            out.append((x, "random-live"))
    for w in range(1, wmax + 1):
        out.extend((x, "exhaustive") for x in range(1 << (w - 1), 1 << w))
    for fn in census:
        for line in open(fn):
            m = re.search(r"w=(\d+) .*argmax=([01]+)", line)
            if m:
                out.append((int(m[2], 2), "census-argmax"))
    for L in range(1, 5):
        for vb in range(1 << (L - 1), 1 << L):
            for j in range(0, cb_j + 1, 7):
                out.append((int(format(vb, "b") + "01" * j, 2), "checkerboard-tail"))
    return out


def main():
    wfit = int(sys.argv[1])
    wtest = int(sys.argv[2])
    census = sys.argv[3].split(",")
    out = sys.argv[4]
    t0 = time.time()
    dom = domain(wtest, census, 120)
    res = {"wfit": wfit, "wtest": wtest, "domain_counts": {}, "candidates": {}}
    for _, tag in dom:
        res["domain_counts"][tag] = res["domain_counts"].get(tag, 0) + 1
    stats = {name: {"descent_viol": 0, "weak_viol": 0, "dom_viol": 0, "transitions": 0,
                    "descent_witness": None, "dom_witness": None} for name in CANDIDATES}
    fit_pairs, test_pairs, test_rows = {}, [], []
    for s, tag in dom:
        rows = orbit(s)
        K = len(rows) - 1
        kc = (width(s) + 1) // 2
        for name, f in CANDIDATES.items():
            v = [f(r) for r in rows]
            st = stats[name]
            for k in range(K):
                st["transitions"] += 1
                if v[k + 1] > v[k] - 1:
                    st["descent_viol"] += 1
                    if st["descent_witness"] is None:
                        st["descent_witness"] = [format(s, "b"), k, v[k], v[k + 1]]
                if v[k + 1] > v[k] or (k >= kc and v[k + 1] == v[k]):
                    st["weak_viol"] += 1
            for k in range(K + 1):
                if v[k] < K - k:
                    st["dom_viol"] += 1
                    if st["dom_witness"] is None:
                        st["dom_witness"] = [format(s, "b"), k, v[k], K - k]
        fv = [fvec(r) for r in rows]
        for k in range(K):
            if tag == "exhaustive" and width(s) <= wfit and (fv[k], fv[k + 1]) not in fit_pairs:
                fit_pairs[(fv[k], fv[k + 1])] = (format(s, "b"), k)
            test_pairs.append((fv[k], fv[k + 1], format(s, "b"), k, tag))
        test_rows.extend((fv[k], K - k, format(s, "b"), k, tag) for k in range(K + 1))
    for name in CANDIDATES:
        st = stats[name]
        st["verdict"] = "killed" if (st["descent_viol"] or st["dom_viol"]) else "survives on domain"
        res["candidates"][name] = st
        print(f"{name:42s} descent viol {st['descent_viol']:7d}/{st['transitions']}  weak viol {st['weak_viol']:7d}  "
              f"dom viol {st['dom_viol']:7d} -> {st['verdict']}; witness {st['descent_witness'] or st['dom_witness']}", flush=True)
    print(f"domain {res['domain_counts']}; fit pairs {len(fit_pairs)} ({time.time()-t0:.0f}s)", flush=True)
    fit = lp_test(list(fit_pairs), labels=list(fit_pairs.values()))
    res["lp_fit"] = {k: v for k, v in fit.items() if k != "x"}
    print("LP fit on widths <=", wfit, ":", res["lp_fit"], flush=True)
    if fit.get("feasible"):
        x = fit["x"]
        phi = lambda f: lp_phi(x, f)
        bad_desc = [(a, b_, s, k, tag) for (fa, fb, s, k, tag) in test_pairs
                    for a, b_ in [(phi(fa), phi(fb))] if b_ > a - 1 + 1e-7]
        bad_dom = [(p, Kr, s, k, tag) for (f, Kr, s, k, tag) in test_rows for p in [phi(f)] if p < Kr - 1e-7]
        res["lp_fit_out_of_sample"] = {
            "descent_violations": len(bad_desc), "domination_violations": len(bad_dom),
            "first_descent_violation": [round(bad_desc[0][0], 4), round(bad_desc[0][1], 4)] + list(bad_desc[0][2:]) if bad_desc else None,
            "first_domination_violation": [round(bad_dom[0][0], 4)] + list(bad_dom[0][1:]) if bad_dom else None,
            "violations_by_tag": {t: sum(1 for b in bad_desc if b[4] == t) + sum(1 for b in bad_dom if b[4] == t)
                                  for t in res["domain_counts"]}}
        print("fitted rank on the test domain:", res["lp_fit_out_of_sample"], flush=True)
    full = lp_test(list({(a, b_): None for (a, b_, *_r) in test_pairs}))
    res["lp_full"] = {k: v for k, v in full.items() if k != "x"}
    print("LP on the whole test domain:", res["lp_full"], flush=True)
    json.dump(res, open(out, "w"), indent=1)


FACS = [format(i, f"0{L}b") for L in (1, 2, 3) for i in range(1 << L)]
R_WIN = 6


def fvec(x):
    s = "000" + format(x, "b")
    c = [sum(1 for i in range(len(s) - len(f) + 1) if s[i:i + len(f)] == f) for f in FACS]
    win = x & ((1 << R_WIN) - 1)
    return tuple(c) + (win,)


def lp_phi(x, fv):
    nf = len(FACS)
    return x[0] + float(np.dot(x[1:1 + nf], fv[:nf])) + x[1 + nf + fv[nf]]


def lp_test(pairs, labels=None):
    from scipy.optimize import linprog
    nf = len(FACS)
    nh = 4                      # potentials h(ab) on two-blocks, for the pumping condition
    nv = 1 + nf + (1 << R_WIN) + nh

    def row(fv):
        r = np.zeros(nv)
        r[0] = 1.0
        r[1:1 + nf] = fv[:nf]
        r[1 + nf + fv[nf]] = 1.0
        return r

    A, bvec = [], []
    seen_rows = {}
    for fx, fy in pairs:
        # Phi(y) - Phi(x) <= -1
        A.append(row(fy) - row(fx))
        bvec.append(-1.0)
        seen_rows[fx] = None
        seen_rows[fy] = None
    for fv in seen_rows:
        # -Phi(v) <= 0
        A.append(-row(fv))
        bvec.append(0.0)
    # pumping condition: Phi bounded below on all finite rows of every width.  Assign to each
    # position the weight w(abc) = c_a + c_ab + c_abc of the factors starting there; Phi is bounded
    # below on arbitrarily long rows iff no cycle of the 3-window de Bruijn graph has negative
    # weight, iff some potential h on two-blocks has w(abc) + h(bc) - h(ab) >= 0 for all abc.
    idx = {f: 1 + i for i, f in enumerate(FACS)}
    hb = {format(i, "02b"): 1 + nf + (1 << R_WIN) + i for i in range(4)}
    for a in "01":
        for b_ in "01":
            for c in "01":
                r = np.zeros(nv)
                r[idx[a]] -= 1
                r[idx[a + b_]] -= 1
                r[idx[a + b_ + c]] -= 1
                r[hb[b_ + c]] -= 1
                r[hb[a + b_]] += 1
                A.append(r)
                bvec.append(0.0)
    A = np.array(A)
    bvec = np.array(bvec)
    r = linprog(np.zeros(nv), A_ub=A, b_ub=bvec, bounds=[(None, None)] * nv, method="highs")
    out = {"class": f"constant + counts of factors of length <= 3 in 000x + one-hot right window r={R_WIN}, "
                    "bounded below on all finite rows (no negative de Bruijn cycle)",
           "variables": nv, "constraints": int(A.shape[0]), "status": r.status, "message": r.message,
           "feasible": bool(r.status == 0)}
    if r.status == 0:
        out["x"] = r.x
    if r.status == 2:
        # Farkas certificate: y >= 0 with y^T A = 0, y^T b < 0 ; report its support size
        from scipy.optimize import linprog as lp2
        m = A.shape[0]
        rr = lp2(bvec, A_eq=A.T, b_eq=np.zeros(nv), bounds=[(0, 1)] * m, method="highs")
        if rr.status == 0 and rr.fun < -1e-9:
            y = rr.x
            sup = int((y > 1e-9).sum())
            out["farkas_support"] = sup
            out["farkas_value"] = float(rr.fun)
            out["farkas_support_descent_rows"] = int((y[:len(pairs)] > 1e-9).sum())
            if labels is not None:
                out["farkas_descent_transitions"] = [[labels[i][0], labels[i][1], round(float(y[i]), 6)]
                                                     for i in range(len(pairs)) if y[i] > 1e-9]
    return out


if __name__ == "__main__":
    main()
