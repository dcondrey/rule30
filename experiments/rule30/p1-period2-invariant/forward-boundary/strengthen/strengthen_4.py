"""Item 4: the shield certificate pushed further.  (A) The inconclusive seeds of
shield_certificate_pre0.json continue their J ladder from J_json + 2 to Jmax = 32 with cap
6,000,000.  (B) The strict settlers (trace to k = 2048 periodic with period <= 60 and at least
ten tail periods, recomputed over all 2^16 seeds) of periods 2 and 7 that are not in the pre0
record are certified from t0 = 2 pre + 4 with J from max(16, j* + 2) to 32.  PROVED seeds get
the xhat verdict of the instrument.

usage: strengthen_4.py [Jmax=32] [cap=6000000]
"""
import json
import os
import sys
import time
from collections import Counter
from math import lcm

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FB = os.path.dirname(HERE)
sys.path.insert(0, FB)
from right_seed_margin import pack, right_traces, unpack, hexseed  # noqa: E402
from right_seed_margin_periodic import xhat_from_rho, eventual_period, longest_zero_run  # noqa: E402
from shield_certificate import spacetime, certify, column_period  # noqa: E402


def near_wall_pattern_from(st, max_pre, t0):
    """near_wall_pattern of shield_certificate with the start time fixed at t0 >= every column preperiod."""
    periods = []
    for j in range(1, st.shape[1] + 1):
        cp = column_period(st[:, j - 1])
        if cp is None or cp[1] > max_pre:
            break
        periods.append(cp)
    if not periods:
        return None
    jstar = len(periods)
    L = 2
    for p, _ in periods:
        L = lcm(L, p)
    assert t0 >= max(pre for _, pre in periods)
    pattern = [0] * L
    for ph in range(L):
        t = t0 + ph
        v = 0
        for j in range(1, jstar + 1):
            v |= int(st[t, j - 1]) << (j - 1)
        pattern[t % L] = v
    return jstar, L, t0, pattern


def xhat_verdict(rho_row, p, pre):
    per = rho_row[pre:pre + p]
    ext = np.concatenate([rho_row[:pre], np.tile(per, (8192 - pre) // p + 2)])[:8192]
    x = xhat_from_rho(ext, 8192)
    ep = eventual_period(x, 3000, 2)
    if ep is None:
        return dict(xhat="not resolved to 8192")
    xp, xpre = ep
    block = x[xpre:xpre + xp]
    return dict(xhat_period=xp, xhat_pre=xpre, block_zero=bool(block.sum() == 0),
                block_longest_zero=longest_zero_run(np.concatenate([block, block])))


def ladder(st, nw, Jstart, Jmax, cap):
    jstar, L, t0, pattern = nw
    verdict, nstates, Jused, trail = "inconclusive", 0, None, []
    for J in range(Jstart, Jmax + 1, 2):
        v, n = certify(st, jstar, L, t0, pattern, J, cap=cap)
        trail.append((J, v, n))
        if v == "closed":
            return "PROVED", n, J, trail
        verdict, nstates, Jused = (f"{v} at J={J}", n, J)
    return verdict, nstates, Jused, trail


def main():
    Jmax = int(sys.argv[1]) if len(sys.argv) > 1 else 32
    cap = int(sys.argv[2]) if len(sys.argv) > 2 else 6_000_000
    WIDTH, N, CH, M = 16, 1 << 16, 8192, 4096
    t0 = time.time()
    r_all = np.empty((M, N // 64), np.uint64)
    for c in range(N // CH):
        seeds = np.arange(c * CH, (c + 1) * CH)
        sbits = ((seeds[None, :] >> np.arange(WIDTH)[:, None]) & 1).astype(np.uint8)
        r_all[:, c * CH // 64:(c + 1) * CH // 64] = right_traces(pack(sbits), M)
    rho = unpack(r_all[0::2], N).T
    K = rho.shape[1]
    strict = {}
    for s in range(N):
        ep = column_period(rho[s], 60, 10)
        if ep is not None:
            strict[s] = ep
    byp = Counter(p for p, _ in strict.values())
    print(f"strict settlers (period <= 60, >= 10 tail periods, to k = {K}) over all {N} seeds: {len(strict)}; by period {sorted(byp.items())}; "
          f"{time.time() - t0:.1f}s", flush=True)
    cert = json.load(open(FB + "/shield_certificate_pre0.json"))
    in_pre0 = {int(r["seed"], 16): r for r in cert}
    pre0_proved = {s for s, r in in_pre0.items() if r.get("verdict") == "PROVED"}
    print(f"pre0 record: {len(in_pre0)} seeds, {len(pre0_proved)} PROVED; strict settlers of period 2 not in it: "
          f"{sum(1 for s, (p, _) in strict.items() if p == 2 and s not in in_pre0)}, period 7: "
          f"{sum(1 for s, (p, _) in strict.items() if p == 7 and s not in in_pre0)}", flush=True)

    results = []
    # (A) continue the inconclusive ladder
    A = [r for r in cert if r.get("verdict") != "PROVED"]
    newly = Counter()
    for i, r in enumerate(A):
        s = int(r["seed"], 16)
        bits = np.array([(s >> j) & 1 for j in range(WIDTH)], np.uint8)
        st = spacetime(bits, 4200, 40)
        nw = near_wall_pattern_from(st, 2 * r["pre"] + 2, r["t0"]) if r.get("jstar") else None
        if nw is None:
            results.append(dict(group="A", seed=r["seed"], p=r["p"], pre=r["pre"], verdict="no periodic near-wall column"))
            continue
        assert (nw[0], nw[1]) == (r["jstar"], r["L"]), (r, nw[:3])
        Jstart = r["J"] + 2
        verdict, n, J, trail = ladder(st, nw, Jstart, Jmax, cap)
        row = dict(group="A", seed=r["seed"], p=r["p"], pre=r["pre"], jstar=nw[0], L=nw[1], t0=nw[2], J_from=Jstart, verdict=verdict, states=n, J=J, trail=trail)
        if verdict == "PROVED":
            row.update(xhat_verdict(rho[s], r["p"], r["pre"]))
            newly[(r["p"], nw[0], nw[1])] += 1
        results.append(row)
        if (i + 1) % 50 == 0:
            print(f"  A: {i + 1}/{len(A)} done, newly PROVED {sum(newly.values())}, {time.time() - t0:.1f}s", flush=True)
    print(f"(A) {len(A)} inconclusive seeds continued to J = {Jmax}, cap {cap}: newly PROVED {sum(newly.values())}; "
          f"by (trace period, j*, L): {sorted(newly.items())}; verdicts {dict(Counter(r['verdict'] for r in results if r['group'] == 'A'))}; "
          f"{time.time() - t0:.1f}s", flush=True)

    # (B) strict settlers of periods 2 and 7 outside the pre0 record
    B = sorted((s, p, pre) for s, (p, pre) in strict.items() if p in (2, 7) and s not in in_pre0)
    newB = Counter()
    verd = Counter()
    for i, (s, p, pre) in enumerate(B):
        bits = np.array([(s >> j) & 1 for j in range(WIDTH)], np.uint8)
        tstart = 2 * pre + 4
        st = spacetime(bits, tstart + 3000, 40)
        nw = near_wall_pattern_from(st, tstart, tstart)
        if nw is None:
            results.append(dict(group="B", seed=hexseed(s, WIDTH), p=p, pre=pre, verdict="no periodic near-wall column"))
            verd["no periodic near-wall column"] += 1
            continue
        verdict, n, J, trail = ladder(st, nw, max(16, nw[0] + 2), Jmax, cap)
        row = dict(group="B", seed=hexseed(s, WIDTH), p=p, pre=pre, jstar=nw[0], L=nw[1], t0=nw[2], verdict=verdict, states=n, J=J, trail=trail)
        if verdict == "PROVED":
            row.update(xhat_verdict(rho[s], p, pre))
            newB[(p, nw[0], nw[1])] += 1
        verd[verdict.split(" at ")[0]] += 1
        results.append(row)
        if (i + 1) % 100 == 0:
            print(f"  B: {i + 1}/{len(B)} done, PROVED {sum(newB.values())}, {time.time() - t0:.1f}s", flush=True)
            json.dump(results, open(HERE + "/strengthen_4.json", "w"), indent=1)
    print(f"(B) {len(B)} strict settlers of period 2 and 7 outside the pre0 record (by period {sorted(Counter(p for _, p, _ in B).items())}), "
          f"from t0 = 2 pre + 4, J <= {Jmax}, cap {cap}: PROVED {sum(newB.values())}; by (trace period, j*, L): {sorted(newB.items())}; "
          f"verdict classes {dict(verd)}", flush=True)
    provedB = [r for r in results if r["group"] == "B" and r["verdict"] == "PROVED"]
    print(f"  PROVED by period: {sorted(Counter(r['p'] for r in provedB).items())}; preperiods of the PROVED: "
          f"{sorted(Counter(r['pre'] for r in provedB).items())[:20]}; zero xhat blocks: {sum(1 for r in provedB if r.get('block_zero'))}; "
          f"xhat periods: {sorted(Counter(r.get('xhat_period') for r in provedB).items())[:12]}")
    trapped = json.load(open(FB + "/shield_traps.json"))["first_entry"]
    inT = sum(1 for r in provedB if trapped[int(r["seed"], 16)] >= 0)
    print(f"  of the PROVED in (B), already decided by trap entry to t = 4096: {inT}; new decisions: {len(provedB) - inT}")
    total_new = sum(newly.values()) + len(provedB) - inT
    print(f"certified total: {len(pre0_proved)} + {sum(newly.values())} (A) + {len(provedB)} (B) = {len(pre0_proved) + sum(newly.values()) + len(provedB)}; "
          f"decided beyond the 1,895 trap decisions: {total_new}")
    json.dump(results, open(HERE + "/strengthen_4.json", "w"), indent=1)
    print(f"done in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
