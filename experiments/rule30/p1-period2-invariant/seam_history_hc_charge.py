#!/usr/bin/env python3
"""Composition charge (12) of RESULTS-EVENTUAL-CONSTANT-TAIL.md on hard-core sources past length 22.

    s_2(W) <= #2(W) + [22 in W],   s_3(W) <= #2(W) + 3,   W in {1,2}^n with no factor 11.

s_c(W) is taken as rho_c(W) of seam_history_inheritance.run over the wide grammar.
The gate at n <= 22 checks that identification against the recorded table and the
three sharp words before any new length is reported (PREREGISTRATION-HC-COMPOSITION-CHARGE.md).

Usage: uv run --no-project --with numpy python seam_history_hc_charge.py [NMAX=30] [JSON]
"""
import json
import os
import sys
import time
from collections import Counter

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seam_history_inheritance as shi
from psi_kernel import Endpoint

NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 30
OUT = sys.argv[2] if len(sys.argv) > 2 else None
GATE_MAX = 22
TABLE = {2: [0, 1, 1, 2, 1, 2, 4, 3, 2, 4, 4, 5, 5, 7, 7, 10, 10, 9, 7, 10, 12, 10],
         3: [1, 1, 4, 2, 2, 2, 4, 3, 8, 6, 4, 5, 5, 5, 6, 6, 5, 9, 8, 8, 8, 9]}
SHARP = {(3, "121"): 4, (2, "12212121212121212"): 10, (2, "122212222222221212122"): 12}


def hc_sources(n):
    def rec(word, state):
        if len(word) == n:
            yield word, state
            return
        for s in (1, 2):
            if not shi.admissible(word, s, "wide"):
                continue
            nxt = state.clone()
            nxt.append(s)
            yield from rec(word + (s,), nxt)
    yield from rec((), Endpoint())


def bound(W, c):
    k2 = W.count(2)
    if c == 3:
        return k2 + 3
    return k2 + (1 if any(a == b == 2 for a, b in zip(W, W[1:])) else 0)


def text(W):
    return "".join(map(str, W))


def describe(W, n, c):
    st = Endpoint()
    for s in W:
        st.append(s)
    rho, forced = shi.run(st, W, n, c, "wide", 2 * n + 2)
    cut = shi.wedge(tuple(W) + forced, n)
    seams = {v: shi.literal_seam(v, W, c) for v in (1, 2)}
    return dict(W=text(W), rho=rho, bound=bound(W, c), forced=text(forced), cut=text(cut),
                seam_v1=seams[1], seam_v2=seams[2], orphan=not any(seams.values()))


def main():
    t0 = time.monotonic()
    rows = []
    gate_ok = True
    kills = []
    for n in range(1, NMAX + 1):
        for c in (2, 3):
            count = 0
            best, bestW = -1, None
            minslack, minW = None, None
            hist = Counter()
            for W, st in hc_sources(n):
                count += 1
                rho, _ = shi.run(st, W, n, c, "wide", 2 * n + 2)
                slack = bound(W, c) - rho
                hist[slack] += 1
                if rho > best:
                    best, bestW = rho, W
                if minslack is None or slack < minslack:
                    minslack, minW = slack, W
            argmin = describe(minW, n, c)
            row = dict(n=n, c=c, words=count, D=best, argmax=text(bestW), half_minus_D=n // 2 - best,
                       min_slack=minslack, tight=hist[0], histogram={str(k): v for k, v in sorted(hist.items())},
                       argmin=argmin, seconds=round(time.monotonic() - t0, 1))
            rows.append(row)
            status = ""
            if n <= GATE_MAX:
                expected = TABLE[c][n - 1]
                if best != expected or minslack < 0:
                    gate_ok = False
                    status = f" GATE FAIL expected D={expected}"
            elif minslack < 0:
                kills.append(row)
                status = " KILL"
            print(f"hc c={c} n={n:2d} words={count:8d} D={best:2d} n//2-D={n // 2 - best:3d} minslack={minslack:2d} "
                  f"tight={hist[0]:6d} argmin W={argmin['W']} rho={argmin['rho']} bound={argmin['bound']} "
                  f"forced={argmin['forced']} cut={argmin['cut']} seam(v1,v2)=({int(argmin['seam_v1'])},{int(argmin['seam_v2'])}) "
                  f"hist={dict(sorted(hist.items()))} t={time.monotonic() - t0:.1f}s{status}", flush=True)
        if n == GATE_MAX:
            for (c, Wtxt), expected in SHARP.items():
                W = tuple(map(int, Wtxt))
                got = describe(W, len(W), c)["rho"]
                if got != expected:
                    gate_ok = False
                    print(f"GATE FAIL sharp word c={c} W={Wtxt}: rho={got} expected {expected}", flush=True)
            print(f"gate n<=22: {'PASS' if gate_ok else 'FAIL'} ({len(rows)} rows, 3 sharp words) t={time.monotonic() - t0:.1f}s", flush=True)
            if not gate_ok:
                record(rows, gate_ok, kills)
                sys.exit(2)
    print(f"kills at n={GATE_MAX + 1}..{NMAX}: {len(kills)}; elapsed {time.monotonic() - t0:.1f}s", flush=True)
    record(rows, gate_ok, kills)
    sys.exit(1 if kills else 0)


def record(rows, gate_ok, kills):
    if OUT:
        with open(OUT, "w") as f:
            json.dump(dict(script=os.path.basename(__file__), nmax=NMAX, gate_max=GATE_MAX, gate_ok=gate_ok,
                           kills=len(kills), rows=rows), f, indent=1)
            f.write("\n")


if __name__ == "__main__":
    main()
