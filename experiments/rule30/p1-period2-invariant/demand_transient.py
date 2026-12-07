#!/usr/bin/env python3
"""Demand-orbit transient (tau, pi) of the fibre joined with the RW run rho, all 2^n sources.

Pre-registered in PREREGISTRATION-DEMAND-TRANSIENT.md.

  run NLO NHI OUT.json     gate at n = 3..8, then for n = NLO..NHI, both c, every
                           W in {1,2}^n: rho (seam_history_inheritance.run, wide,
                           maxrows n+4), tau and pi of the G_c orbit from F_{n-1}(W)
  report REC.json ...      the pre-registered kill over n = 10..18.
                           Exit 0 no kill, 1 kill, 2 gate failure.
"""
import json
import os
import sys
import time
from collections import Counter
from itertools import product

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import seam_history_inheritance as shi  # noqa: E402
from psi_kernel import CONE, Endpoint  # noqa: E402

INVCONE = tuple(tuple(sorted(range(4), key=lambda r: CONE[l][r])) for l in range(4))
assert all(CONE[l][INVCONE[l][t]] == t for l in range(4) for t in range(4))

# wide D_n(c): RESULTS-RW-LINEAR-SLACK.md section 3 (n = 7..17),
# RESULTS-SEAM-HISTORY-GUARDS.md section 4 (n = 18), census_rate_table_n3-33.log (19, 20)
RECORDED_D = {
    7: (4, 4), 8: (3, 6), 9: (4, 8), 10: (5, 7), 11: (6, 7), 12: (9, 8), 13: (7, 9),
    14: (10, 8), 15: (9, 8), 16: (10, 10), 17: (11, 10), 18: (12, 11), 19: (11, 13), 20: (11, 14),
}
KILL_N = range(10, 19)
K1_ABS, K1_SLOPE, K2_SLOPE = 6, 0.3, 0.9
DEEP_KEEP = 50


def demand(F, c):
    n = len(F)
    out = [0] * n
    nxt = c
    for k in range(n - 1, -1, -1):
        nxt = INVCONE[F[k]][nxt]
        out[k] = nxt
    return tuple(out)


def orbit_stats(F, c, memo):
    """Fill memo[x] = (tau, pi) for every fibre on the walk from F; return memo[F]."""
    if F in memo:
        return memo[F]
    path, index = [], {}
    x = F
    while x not in memo and x not in index:
        index[x] = len(path)
        path.append(x)
        x = demand(x, c)
    if x in index:
        j = index[x]
        pi = len(path) - j
        for i, y in enumerate(path):
            memo[y] = (max(0, j - i), pi)
    else:
        tau_x, pi = memo[x]
        if tau_x == 0:
            cyc, y = set(), x
            for _ in range(pi):
                cyc.add(y)
                y = demand(y, c)
            first = len(path)
            for i, y in enumerate(path):
                if y in cyc:
                    first = i
                    break
            for i, y in enumerate(path):
                memo[y] = (max(0, first - i), pi)
        else:
            s = len(path)
            for i, y in enumerate(path):
                memo[y] = (s - i + tau_x, pi)
    return memo[F]


def dictated(st, n, c):
    hit = None
    for s in range(4):
        col, diag = st.peek(s)
        if diag[n] == c:
            assert hit is None, "cut cell is a bijection of the appended symbol"
            hit = (s, col, diag)
    assert hit is not None
    return hit


def gate():
    checked = 0
    for n in range(3, 9):
        for W in product((1, 2), repeat=n):
            base = Endpoint()
            for s in W:
                base.append(s)
            for c in (2, 3):
                st = base.clone()
                F = tuple(st.diagonal[:n])
                prev, alive, count = W[-1], True, 0
                for _ in range(3 * n + 8):
                    s, col, diag = dictated(st, n, c)
                    F = demand(F, c)
                    st.column = col + [s]
                    st.diagonal = diag
                    st.length += 1
                    assert tuple(st.diagonal[:n]) == F, (n, c, W)
                    assert st.diagonal[n] == c, (n, c, W)
                    if alive and s in (1, 2) and not (prev == 1 and s == 1) and count < n + 4:
                        count += 1
                    else:
                        alive = False
                    prev = s
                rho, _ = shi.run(base, W, n, c, "wide", n + 4)
                assert rho == count, (n, c, W, rho, count)
                checked += 1
    print(f"gate: G_c reproduces Endpoint.peek under the dictated symbol and rho equals the "
          f"dictated hard-core prefix on {checked} (W, c) pairs, n = 3..8", flush=True)


def census(n):
    t0 = time.monotonic()
    memo = {2: {}, 3: {}}
    acc = {c: {"tau": Counter(), "pi": Counter(), "rho_minus_tau": Counter(), "rho": Counter(),
               "max_tau": (-1, None), "over_tau": 0, "over_tau_plus_pi": 0,
               "deep": [], "n_deep": 0, "D": 0,
               # post-hoc stratification by source grammar, not part of the kill
               "hc": {"max_tau": (-1, None), "D": 0, "words": 0},
               "narrow": {"max_tau": (-1, None), "D": 0, "words": 0}} for c in (2, 3)}
    words = 0
    for W, st in shi.sources(n, "wide"):
        words += 1
        F = tuple(st.diagonal)
        assert len(F) == n
        hard_core = shi.in_grammar(W, "wide")
        narrow = hard_core and shi.in_grammar(W, "narrow")
        for c in (2, 3):
            rho, _ = shi.run(st, W, n, c, "wide", n + 4)
            assert rho < n + 4, (n, c, W, rho)
            tau, pi = orbit_stats(F, c, memo[c])
            a = acc[c]
            for flag, key in ((hard_core, "hc"), (narrow, "narrow")):
                if flag:
                    g = a[key]
                    g["words"] += 1
                    if tau > g["max_tau"][0]:
                        g["max_tau"] = (tau, W)
                    if rho > g["D"]:
                        g["D"] = rho
            a["tau"][tau] += 1
            a["pi"][pi] += 1
            a["rho"][rho] += 1
            a["rho_minus_tau"][rho - tau] += 1
            if tau > a["max_tau"][0]:
                a["max_tau"] = (tau, W)
            if rho > tau:
                a["over_tau"] += 1
            if rho > tau + pi:
                a["over_tau_plus_pi"] += 1
            if rho > a["D"]:
                a["D"], a["deep"], a["n_deep"] = rho, [(W, rho, tau, pi)], 1
            elif rho == a["D"]:
                a["n_deep"] += 1
                if len(a["deep"]) < DEEP_KEEP:
                    a["deep"].append((W, rho, tau, pi))
    out = []
    for c in (2, 3):
        a = acc[c]
        if n in RECORDED_D and a["D"] != RECORDED_D[n][c - 2]:
            print(f"GATE FAIL: n={n} c={c} max rho {a['D']} recorded {RECORDED_D[n][c - 2]}")
            sys.exit(2)
        bad_pi = [p for p in a["pi"] if n >= 4 and p % 4]
        if bad_pi:
            print(f"GATE FAIL: n={n} c={c} periods not multiples of 4: {bad_pi}")
            sys.exit(2)
        max_tau, argW = a["max_tau"]
        rec = {
            "n": n, "c": c, "words": words, "distinct_fibres": len(memo[c]),
            "D": a["D"], "n_deep": a["n_deep"],
            "deep": [{"W": "".join(map(str, W)), "rho": r, "tau": t, "pi": p} for W, r, t, p in a["deep"]],
            "max_tau": max_tau, "argmax_tau": "".join(map(str, argW)),
            "max_tau_over_n": round(max_tau / n, 4), "max_tau_minus_n": max_tau - n,
            "max_pi": max(a["pi"]), "pi_hist": {str(k): a["pi"][k] for k in sorted(a["pi"])},
            "tau_hist": {str(k): a["tau"][k] for k in sorted(a["tau"])},
            "rho_hist": {str(k): a["rho"][k] for k in sorted(a["rho"])},
            "rho_minus_tau_hist": {str(k): a["rho_minus_tau"][k] for k in sorted(a["rho_minus_tau"])},
            "max_rho_minus_tau": max(a["rho_minus_tau"]),
            "over_tau": a["over_tau"], "over_tau_plus_pi": a["over_tau_plus_pi"],
            "by_grammar": {key: {"words": g["words"], "D": g["D"], "max_tau": g["max_tau"][0],
                                 "argmax_tau": "".join(map(str, g["max_tau"][1]))}
                           for key, g in ((k, a[k]) for k in ("hc", "narrow"))},
            "elapsed_s": round(time.monotonic() - t0, 1),
        }
        out.append(rec)
        deep = " ".join(f"{d['W']}({d['rho']},{d['tau']},{d['pi']})" for d in rec["deep"][:4])
        strat = " ".join(f"{k}:D={g['D']},tau<={g['max_tau']}" for k, g in rec["by_grammar"].items())
        print(f"n={n:2d} c={c} words={words} fibres={rec['distinct_fibres']} D={rec['D']} "
              f"max_tau={max_tau} ({max_tau / n:.2f}n, tau-n={max_tau - n}) max_pi={rec['max_pi']} "
              f"max(rho-tau)={rec['max_rho_minus_tau']} rho>tau:{rec['over_tau']} "
              f"rho>tau+pi:{rec['over_tau_plus_pi']} [{strat}] deep(W,rho,tau,pi): {deep} t={rec['elapsed_s']}s",
              flush=True)
    return out


def slope(points):
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den


def report(paths):
    recs = {}
    for path in paths:
        with open(path) as fh:
            for r in json.load(fh)["records"]:
                recs[(r["n"], r["c"])] = r
    missing = [(n, c) for n in KILL_N for c in (2, 3) if (n, c) not in recs]
    if missing:
        print(f"GATE FAIL: missing records {missing}")
        return 2
    print("  n c   D  max_tau  tau/n  tau-n  max_pi  max(rho-tau)  rho>tau  rho>tau+pi  fibres")
    for (n, c), r in sorted(recs.items()):
        print(f" {n:2d} {c}  {r['D']:2d}   {r['max_tau']:3d}    {r['max_tau_over_n']:.2f}   {r['max_tau_minus_n']:3d}     "
              f"{r['max_pi']:2d}       {r['max_rho_minus_tau']:3d}       {r['over_tau']:6d}   {r['over_tau_plus_pi']:6d}   {r['distinct_fibres']}")
    exit_code = 0
    for c in (2, 3):
        pts_rt = [(n, recs[(n, c)]["max_rho_minus_tau"]) for n in KILL_N]
        pts_tau = [(n, recs[(n, c)]["max_tau"]) for n in KILL_N]
        s_rt, s_tau = slope(pts_rt), slope(pts_tau)
        at18 = recs[(18, c)]["max_rho_minus_tau"]
        vac = all(recs[(n, c)]["over_tau"] == 0 for n in KILL_N)
        print(f"\nc={c}: max(rho-tau) at n=18 is {at18} (K1 fires at > {K1_ABS}); slope over n=10..18 is "
              f"{s_rt:+.3f} (K1 fires at >= {K1_SLOPE}); slope of max tau is {s_tau:+.3f} (K2 fires at >= {K2_SLOPE})")
        if at18 > K1_ABS or s_rt >= K1_SLOPE:
            print(f"  KILL (K1) c={c}")
            exit_code = 1
        if s_tau >= K2_SLOPE:
            print(f"  KILL (K2) c={c}")
            exit_code = 1
        if vac:
            print(f"  vacuity: rho <= tau for every W at every n = 10..18; (TRACK-abs) is empty, content is (TAU) alone")
    if exit_code == 0:
        print("\nno kill")
    return exit_code


def main():
    mode = sys.argv[1]
    if mode == "run":
        lo, hi, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        if "--no-gate" not in sys.argv:
            gate()
        recs = []
        for n in range(lo, hi + 1):
            recs.extend(census(n))
            with open(out, "w") as fh:
                json.dump({"script": os.path.basename(__file__), "records": recs}, fh, indent=1)
    elif mode == "report":
        sys.exit(report(sys.argv[2:]))
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main()
