#!/usr/bin/env python3
"""(SUB_5) probe: exact narrow D_n(c) beyond n = 34 and the K(N) printer.

Pre-registered in PREREGISTRATION-NARROW-SUB5.md.

  run N C OUT.json             D_N(c) = max_W rho_c(W) over every narrow source W
                               (no 11, no 22222), kernel seam_history_inheritance
                               sources()/run(), maxrows N+4, with the level histogram
  run-range LO HI C OUT.json   the same for N = LO..HI into one record
  report REC.json ...          merge records; gate n = 7..34 against the recorded
                               table; print K(N) = D_N - min_{n+m=N, n,m>=7}(D_n+D_m),
                               its running max and alpha_5; evaluate the kill at
                               N = 35..38; print the wide K(N) from the recorded wide
                               census as data.  Exit 0 no kill, 1 kill, 2 gate failure.
"""
import json
import os
import re
import sys
import time
from collections import Counter

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import seam_history_inheritance as shi  # noqa: E402

PREREG_K = 5
KILL_N = range(35, 39)
GATE_N = range(7, 35)
SPLIT_MIN = 7
TOP_KEEP = 20


def deepest(n, c):
    t0 = time.monotonic()
    levels = Counter()
    best, top, n_top = 0, [], 0
    words = 0
    for W, st in shi.sources(n, "narrow"):
        words += 1
        r, _ = shi.run(st, W, n, c, "narrow", n + 4)
        levels[r] += 1
        if r > best:
            best, top, n_top = r, [W], 1
        elif r == best:
            n_top += 1
            if len(top) < TOP_KEEP:
                top.append(W)
    return {
        "n": n, "c": c, "words": words, "D": best, "n_top": n_top,
        "top": ["".join(map(str, W)) for W in top],
        "levels": {str(k): levels[k] for k in sorted(levels)},
        "elapsed_s": round(time.monotonic() - t0, 1),
    }


def write_record(path, recs):
    with open(path, "w") as fh:
        json.dump({"script": os.path.basename(__file__), "records": recs}, fh, indent=1)


def recorded_narrow():
    """n = 7..15 from RESULTS-SEAM-HISTORY-GUARDS.md section 4, 16..34 from the growth log."""
    D = {2: {}, 3: {}}
    pat = re.compile(r"\| (\d+) \| (\d+) \(.*?\) \| (\d+) \(.*?\) \| (\d+) \(.*?\) \| (\d+) \(.*?\) \|")
    with open(os.path.join(HERE, "RESULTS-SEAM-HISTORY-GUARDS.md")) as fh:
        for line in fh:
            m = pat.match(line)
            if m and 7 <= int(m.group(1)) <= 15:
                n = int(m.group(1))
                D[2][n], D[3][n] = int(m.group(2)), int(m.group(3))
    pat = re.compile(r"narrow c=(\d) n=\s*(\d+) words=\s*(\d+) D=\s*(\d+)")
    with open(os.path.join(HERE, "seam_history_narrow_growth.log")) as fh:
        for line in fh:
            m = pat.match(line)
            if m:
                D[int(m.group(1))][int(m.group(2))] = int(m.group(4))
    return D


def recorded_wide():
    D = {2: {}, 3: {}}
    base = os.path.join(HERE, "uc", "r1-injection")
    pat = re.compile(r"\s*(\d+) (\d) +(\d+) +\d+ ")
    with open(os.path.join(base, "census_rate_table_n3-33.log")) as fh:
        for line in fh:
            m = pat.match(line)
            if m:
                D[int(m.group(2))][int(m.group(1))] = int(m.group(3))
    pat = re.compile(r"(\d+) (\d)\s+(\d+)\s+\d+\s+\d+\s+\d")
    for name in ("census_n34.log", "census_n35.log"):
        with open(os.path.join(base, name)) as fh:
            for line in fh:
                m = pat.match(line)
                if m:
                    D[int(m.group(2))][int(m.group(1))] = int(m.group(3))
    return D


def min_split(D, N):
    best = None
    for n in range(SPLIT_MIN, N - SPLIT_MIN + 1):
        m = N - n
        if n in D and m in D:
            s = D[n] + D[m]
            if best is None or s < best[0]:
                best = (s, n, m)
    return best


def print_K(label, D, n_lo, n_hi, kill_from=None):
    """Print K(N) for N = n_lo..n_hi; return (running max, list of kills)."""
    runmax, kills = None, []
    print(f"  N   D  minsplit   K  runmax")
    for N in range(n_lo, n_hi + 1):
        if N not in D:
            continue
        b = min_split(D, N)
        if b is None:
            continue
        k = D[N] - b[0]
        new = runmax is None or k > runmax
        runmax = k if new else runmax
        flag = "  <- new max" if new else ""
        if kill_from is not None and N >= kill_from and k > PREREG_K:
            kills.append((N, D[N], b[1], b[2], D[b[1]], D[b[2]], k))
            flag += "  KILL"
        print(f" {N:3d}  {D[N]:2d}  {b[0]:2d} ({b[1]:2d}+{b[2]:2d})  {k:2d}  {runmax:2d}{flag}")
    return runmax, kills


def report(paths):
    D = {2: {}, 3: {}}
    meta = {}
    for path in paths:
        with open(path) as fh:
            for r in json.load(fh)["records"]:
                key = (r["n"], r["c"])
                if key in meta and meta[key]["D"] != r["D"]:
                    print(f"GATE FAIL: conflicting D at n={r['n']} c={r['c']}: {meta[key]['D']} vs {r['D']}")
                    return 2
                meta[key] = r
                D[r["c"]][r["n"]] = r["D"]
    rec = recorded_narrow()
    fails = 0
    for c in (2, 3):
        for n in GATE_N:
            if n not in D[c]:
                print(f"GATE FAIL: n={n} c={c} not computed")
                fails += 1
            elif rec[c].get(n) is None:
                print(f"GATE FAIL: n={n} c={c} has no recorded value")
                fails += 1
            elif D[c][n] != rec[c][n]:
                print(f"GATE FAIL: n={n} c={c} computed D={D[c][n]} recorded {rec[c][n]}")
                fails += 1
    if fails:
        return 2
    print(f"gate: narrow D_n(c) for n = 7..34 reproduces the recorded table, both c (56 values)")
    exit_code = 0
    for c in (2, 3):
        print(f"\n== narrow c={c}: K(N) with splits n,m >= {SPLIT_MIN} ==")
        runmax34, _ = print_K("narrow", {n: v for n, v in D[c].items() if n <= 34}, 14, 34)
        if runmax34 != PREREG_K:
            print(f"GATE FAIL: running max of K(N) over N <= 34 is {runmax34}, pre-registered {PREREG_K}")
            return 2
        print(f"  running max over N = 14..34 is {PREREG_K} as pre-registered")
        print(f"\n== narrow c={c}: extension ==")
        _, kills = print_K("narrow", D[c], 35, max(D[c]), kill_from=35)
        for N in sorted(n for n in D[c] if n >= 35):
            r = meta[(N, c)]
            lv = " ".join(f"{k}:{v}" for k, v in r["levels"].items())
            print(f"  n={N} words={r['words']} D={r['D']} n_top={r['n_top']} W*={r['top'][0]} t={r['elapsed_s']}s")
            print(f"       levels {lv}")
        top = max(D[c])
        alpha = min(((D[c][n] + PREREG_K) / n, n) for n in D[c] if n >= SPLIT_MIN)
        print(f"  alpha_{PREREG_K} = min_n (D_n + {PREREG_K})/n = {alpha[0]:.4f} at n = {alpha[1]} (table through n = {top})")
        for N, DN, n, m, Dn, Dm, k in kills:
            print(f"  KILL c={c}: D_{N} = {DN} > D_{n} + D_{m} + {PREREG_K} = {Dn} + {Dm} + {PREREG_K}, K({N}) = {k}")
            exit_code = 1
        if not kills:
            print(f"  no kill: K(N) <= {PREREG_K} at every N = 35..{top}")
    wide = recorded_wide()
    for c in (2, 3):
        print(f"\n== wide c={c} (recorded census, data only, no kill) ==")
        runmax, _ = print_K("wide", wide[c], 14, max(wide[c]))
        print(f"  running max over N = 14..{max(wide[c])} is {runmax}")
    return exit_code


def main():
    mode = sys.argv[1]
    if mode == "run":
        n, c, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        r = deepest(n, c)
        write_record(out, [r])
        print(f"narrow c={c} n={n} words={r['words']} D={r['D']} n_top={r['n_top']} W*={r['top'][0]} t={r['elapsed_s']}s")
    elif mode == "run-range":
        lo, hi, c, out = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
        recs = []
        for n in range(lo, hi + 1):
            r = deepest(n, c)
            recs.append(r)
            write_record(out, recs)
            print(f"narrow c={c} n={n} words={r['words']} D={r['D']} n_top={r['n_top']} W*={r['top'][0]} t={r['elapsed_s']}s", flush=True)
    elif mode == "report":
        sys.exit(report(sys.argv[2:]))
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main()
