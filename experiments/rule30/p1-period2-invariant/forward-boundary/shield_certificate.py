"""Robust-shield certificate: proves, for a given right seed, that the near-wall columns of the
driven right half-line are time-periodic for ALL t, whatever the exterior does.

Observation (right_seed_margin_periodic.log, peek of 2026-09-16): seed 0x0020 (one cell at
position 6) has columns 1..5 of period 4 and 6..13 of period 8 from t = 0 through t = 4100
while columns >= 14 are chaotic.  Column j reads column j+1 only through the OR, when column j
is 0, so a near-wall periodic block can be impervious to the chaos beyond it.

Certificate.  Fix J >= 16 and treat column J+1 as an adversarial input.  State = (t mod L',
columns 1..J).  Rule 30 with the pin as column 0 gives the successor for each input bit.
Breadth-first search from the actual state at time t0 over all input sequences over-approximates
every true trajectory.  If the search closes (finite reachable set) and every reachable state has
columns 1..j* equal to the observed periodic pattern at its phase, then the pattern holds for
all t >= t0: the trace rho is (eventually) periodic for all time, hence the reconstructed left
row xhat is eventually periodic in m, and (PT2) for this seed is decided by whether its period
block is zero.  Failure at some J is inconclusive (over-approximation), not a refutation.

usage: shield_certificate.py [max_pre=0] [Jmax=26]   (all width-16 seeds whose trace to k=2048
is periodic with preperiod <= max_pre are tried)
"""
import json
import sys
from collections import Counter
from math import lcm

import numpy as np

HERE = __file__.rsplit("/", 1)[0] if "/" in __file__ else "."
sys.path.insert(0, HERE)
from right_seed_margin import pack, right_traces, unpack, hexseed  # noqa: E402
from right_seed_margin_periodic import xhat_from_rho, eventual_period, longest_zero_run  # noqa: E402


def spacetime(bits, T, W):
    row = np.zeros(W + T + 2, np.uint8)
    row[:len(bits)] = bits
    out = np.zeros((T, W), np.uint8)
    for t in range(T):
        out[t] = row[:W]
        left = np.empty_like(row)
        left[0] = t & 1
        left[1:] = row[:-1]
        right = np.zeros_like(row)
        right[:-1] = row[1:]
        row = left ^ (row | right)
    return out


def column_period(col, pmax=64, minper=10):
    n = len(col)
    for p in range(1, pmax + 1):
        mism = np.nonzero(col[:n - p] != col[p:])[0]
        pre = 0 if len(mism) == 0 else int(mism[-1]) + 1
        if pre <= n - (minper + 1) * p:
            return p, pre
    return None


def near_wall_pattern(st, max_pre):
    """Largest j* such that columns 1..j* are periodic with preperiod <= max_pre; returns
    (jstar, L, t0, pattern) with pattern[phase] the int of columns 1..jstar at time t0 + phase."""
    periods = []
    for j in range(1, st.shape[1] + 1):
        cp = column_period(st[:, j - 1])
        if cp is None or cp[1] > max_pre:
            break
        periods.append(cp)
    if not periods:
        return None
    jstar = len(periods)
    L = 1
    for p, _ in periods:
        L = lcm(L, p)
    L = lcm(L, 2)
    t0 = max(pre for _, pre in periods)
    # pattern[t mod L] = columns 1..jstar at any time t >= t0 with that residue
    pattern = [0] * L
    for ph in range(L):
        t = t0 + ph
        v = 0
        for j in range(1, jstar + 1):
            v |= int(st[t, j - 1]) << (j - 1)
        pattern[t % L] = v
    return jstar, L, t0, pattern


def certify(st, jstar, L, t0, pattern, J, cap=3_000_000):
    mask = (1 << J) - 1
    mstar = (1 << jstar) - 1
    start = 0
    for j in range(1, J + 1):
        start |= int(st[t0, j - 1]) << (j - 1)
    seen = {(t0 % L, start)}
    stack = [(t0 % L, start)]
    while stack:
        ph, cols = stack.pop()
        if (cols & mstar) != pattern[ph]:
            return "violation", len(seen)
        c0 = ph & 1
        left = ((cols << 1) | c0) & mask
        for b in (0, 1):
            right = (cols >> 1) | (b << (J - 1))
            new = (left ^ (cols | right)) & mask
            s = ((ph + 1) % L, new)
            if s not in seen:
                seen.add(s)
                stack.append(s)
                if len(seen) > cap:
                    return "cap", len(seen)
    return "closed", len(seen)


def main():
    max_pre = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    Jmax = int(sys.argv[2]) if len(sys.argv) > 2 else 26
    M, WIDTH, N, CH = 4096, 16, 1 << 16, 8192
    r_all = np.empty((M, N // 64), np.uint64)
    for c in range(N // CH):
        seeds = np.arange(c * CH, (c + 1) * CH)
        sbits = ((seeds[None, :] >> np.arange(WIDTH)[:, None]) & 1).astype(np.uint8)
        r_all[:, c * CH // 64:(c + 1) * CH // 64] = right_traces(pack(sbits), M)
    rho = unpack(r_all[0::2], N).T
    cands = []
    for s in range(N):
        ep = column_period(rho[s], 60, 10)
        if ep is not None and ep[1] <= max_pre:
            cands.append((s, ep[0], ep[1]))
    print(f"seeds whose trace to k = {rho.shape[1]} is periodic (p <= 60, >= 10 periods) with preperiod <= {max_pre}: {len(cands)}; "
          f"by trace period: {sorted(Counter(p for _, p, _ in cands).items())}")
    results = []
    certified = Counter()
    for s, p, pre in cands:
        bits = np.array([(s >> j) & 1 for j in range(WIDTH)], np.uint8)
        st = spacetime(bits, 4200, 40)
        nw = near_wall_pattern(st, max_pre=2 * pre + 2)
        if nw is None:
            results.append(dict(seed=hexseed(s, WIDTH), p=p, pre=pre, verdict="no periodic near-wall column"))
            continue
        jstar, L, t0, pattern = nw
        verdict, nstates, Jused = "inconclusive", 0, None
        for J in range(max(16, jstar + 2), Jmax + 1, 2):
            v, n = certify(st, jstar, L, t0, pattern, J)
            if v == "closed":
                verdict, nstates, Jused = "PROVED", n, J
                break
            if v == "violation":
                verdict, nstates, Jused = f"violation at J={J}", n, J
                continue
            verdict, nstates, Jused = f"cap at J={J}", n, J
        row = dict(seed=hexseed(s, WIDTH), p=p, pre=pre, jstar=jstar, L=L, t0=t0, verdict=verdict, states=nstates, J=Jused)
        if verdict == "PROVED":
            # rho is periodic with period p from index pre for all time: extend and reconstruct
            per = rho[s, pre:pre + p]
            ext = np.concatenate([rho[s, :pre], np.tile(per, (8192 - pre) // p + 2)])[:8192]
            x = xhat_from_rho(ext, 8192)
            ep = eventual_period(x, 3000, 2)
            if ep is None:
                row.update(xhat="not resolved to 8192")
            else:
                xp, xpre = ep
                block = x[xpre:xpre + xp]
                row.update(xhat_period=xp, xhat_pre=xpre, block_zero=bool(block.sum() == 0),
                           block_longest_zero=longest_zero_run(np.concatenate([block, block])))
            certified[p] += 1
        results.append(row)
    proved = [r for r in results if r.get("verdict") == "PROVED"]
    print(f"PROVED periodic for all time: {len(proved)} of {len(cands)}; by trace period {sorted(certified.items())}")
    print("seed  p pre | j* L t0 | J states | xhat period, preperiod, block zero?, longest zero run in block")
    for r in results:
        if r.get("verdict") == "PROVED":
            print(f"  {r['seed']} {r['p']:2d} {r['pre']:3d} | {r['jstar']:2d} {r['L']:3d} {r['t0']:3d} | {r['J']:2d} {r['states']:7d} | "
                  f"{r.get('xhat_period')} {r.get('xhat_pre')} {r.get('block_zero')} {r.get('block_longest_zero')}")
    other = Counter(r["verdict"] for r in results if r.get("verdict") != "PROVED")
    print(f"not proved: {dict(other)}")
    zero_blocks = [r for r in proved if r.get("block_zero")]
    print(f"(PT2) decided for the {len(proved)} certified seeds; zero period blocks (counterexample candidates): {len(zero_blocks)}")
    json.dump(results, open(HERE + f"/shield_certificate_pre{max_pre}.json", "w"), indent=1)


if __name__ == "__main__":
    main()
