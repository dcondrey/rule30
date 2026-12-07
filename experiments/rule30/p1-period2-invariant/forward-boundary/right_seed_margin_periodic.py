"""Post hoc to the right-seed margin run: the period-5 regime.

The 45 deepest zero-run events of right_seed_margin_z3.log all have their pinned rho window
inside a stretch of the period-5 trace (00001)^* with one displaced 1.  Three exact
computations follow.  (1) Under a purely periodic rho of period p, column -1 has period
lcm(2p, 2) in t, every reconstructed column is t-periodic with that period, and the map
(col_(m-1), col_m) -> col_(m+1) acts on a finite state space, so the reconstructed row xhat is
eventually periodic in m: its preperiod, period and longest zero run are computed for every
purely periodic word of periods 2, 3, 5, 7 (the periods R_60 contains), and for the period-5
word with one displaced 1.  (2) How much of the 31,779 distinct width-16 traces (length 2048)
lies in period-5 stretches of at least 4 periods, and how many traces are eventually periodic
to k = 2048.  (3) For the eventually periodic traces, the eventual period of xhat and whether
its period block is zero (a zero block would be a (PT2) counterexample candidate).
"""
import json
import sys

import numpy as np

HERE = __file__.rsplit("/", 1)[0] if "/" in __file__ else "."
sys.path.insert(0, HERE)
from right_seed_margin import pack, reconstruct, right_traces, unpack, hexseed  # noqa: E402


def xhat_from_rho(rho_bits, M):
    K = (M + 1) // 2
    assert len(rho_bits) >= K
    l = np.ones(M, np.uint8)
    l[0::2] = 1 - rho_bits[:K]
    pin = np.zeros(M, np.uint8)
    pin[1::2] = 1
    prev, cur = pin, l
    x = np.zeros(M, np.uint8)
    x[0] = cur[0]
    for m in range(1, M):
        nxt = cur[1:] ^ (cur[:-1] | prev[:len(cur) - 1])
        prev, cur = cur, nxt
        x[m] = cur[0]
    return x


def eventual_period(x, pmax, min_periods=4):
    n = len(x)
    for p in range(1, pmax + 1):
        mism = np.nonzero(x[:n - p] != x[p:])[0]
        pre = 0 if len(mism) == 0 else int(mism[-1]) + 1
        if pre <= n - (min_periods + 1) * p:
            return p, pre
    return None


def longest_zero_run(x):
    best = cur = 0
    for b in x:
        cur = cur + 1 if b == 0 else 0
        best = max(best, cur)
    return best


def main():
    M = 4096
    print("(1) purely periodic rho: xhat eventual (period, preperiod), longest zero run in the periodic part, in the preperiod")
    words = {2: "01", 3: "001", 5: "00001", 7: "1010000"}
    for p, w in words.items():
        for r in range(p):
            wr = w[r:] + w[:r]
            rho = np.array([int(c) for c in (wr * (M // p + 2))[:M]], np.uint8)
            x = xhat_from_rho(rho, M)
            ep = eventual_period(x, 2000)
            if ep is None:
                print(f"  p={p} {wr}: xhat not eventually periodic with period <= 2000 in {M} (unexpected)")
                continue
            per, pre = ep
            print(f"  p={p} {wr}: xhat period {per}, preperiod {pre}, longest zero run in periodic part {longest_zero_run(x[pre:pre + 2 * per])}, "
                  f"in preperiod {longest_zero_run(x[:pre]) if pre else 0}, density {x[pre:pre + per].mean():.3f}")
    print("  period-5 with one displaced 1 (00001)^40 + defect + (00001)^*: longest zero run of xhat near the defect")
    base = "00001" * 40
    for defect in ("001", "0001", "000001", "0000001", "0000100001001", "1"):
        w = base + defect + "00001" * 400
        rho = np.array([int(c) for c in w[:M]], np.uint8)
        x = xhat_from_rho(rho, M)
        # zero runs inside m in [300, 1200] (the defect is at k = 200, i.e. m ~ 400)
        seg = x[300:1200]
        print(f"    defect {defect:14s}: longest zero run in m = 300..1200: {longest_zero_run(seg)}; whole row {longest_zero_run(x)}")

    print("\n(2) width-16 traces: period-5 regime and eventual periodicity")
    WIDTH, N, CH = 16, 1 << 16, 8192
    r_all = np.empty((M, N // 64), np.uint64)
    for c in range(N // CH):
        seeds = np.arange(c * CH, (c + 1) * CH)
        sbits = ((seeds[None, :] >> np.arange(WIDTH)[:, None]) & 1).astype(np.uint8)
        r_all[:, c * CH // 64:(c + 1) * CH // 64] = right_traces(pack(sbits), M)
    rho = unpack(r_all[0::2], N).T
    K = rho.shape[1]
    _, first = np.unique(np.packbits(rho, axis=1), axis=0, return_index=True)
    first = np.sort(first)
    D = rho[first]
    eq5 = D[:, :-5] == D[:, 5:]  # position k agrees with k+5
    # a position k is "in a period-5 stretch of >= 4 periods" if some window of 20 consecutive
    # equalities covers it
    run = np.zeros(D.shape, np.int32)
    cnt = np.zeros(len(D), np.int32)
    for k in range(eq5.shape[1]):
        cnt = np.where(eq5[:, k], cnt + 1, 0)
        run[:, k] = cnt
    in5 = np.zeros(D.shape, bool)
    for k in range(eq5.shape[1]):
        m = run[:, k] >= 15
        in5[m, k - 14:k + 6] = True
    frac = in5.mean(axis=1)
    # compare with the fraction that is (00001)-periodic vs the other period-5 words: which period-5 rotation
    print(f"  distinct traces {len(D)}; fraction of positions inside period-5 stretches of >= 4 periods: "
          f"mean {frac.mean():.3f}, median {np.median(frac):.3f}, quartiles {np.percentile(frac, 25):.3f} {np.percentile(frac, 75):.3f}; "
          f"traces with fraction > 0.9: {(frac > 0.9).sum()}, < 0.1: {(frac < 0.1).sum()}")
    # the stretch content: is it 00001 (one 1 per period) or 01010-like?
    ones_in5 = (D & in5).sum() / max(in5.sum(), 1)
    print(f"  density of 1 inside period-5 stretches: {ones_in5:.3f} (00001 has 0.200); overall trace density {D.mean():.3f}")
    # period-7 and other short periods
    for p in (2, 3, 4, 6, 7, 8):
        eqp = D[:, :-p] == D[:, p:]
        cntp = np.zeros(len(D), np.int32)
        best = np.zeros(len(D), np.int32)
        for k in range(eqp.shape[1]):
            cntp = np.where(eqp[:, k], cntp + 1, 0)
            best = np.maximum(best, cntp)
        print(f"  longest period-{p} stretch (in symbols beyond the first period): max {int(best.max())}, "
              f"traces with a stretch >= 4 periods: {(best >= 4 * p).sum()}")
    ev = []
    for i, s in enumerate(first):
        ep = eventual_period(D[i], 200, 4)
        if ep is not None:
            ev.append((int(s), ep[0], ep[1]))
    print(f"  eventually periodic traces (period <= 200, at least 4 periods in the tail, to k = {K}): {len(ev)}")
    from collections import Counter
    print(f"  by period: {sorted(Counter(p for _, p, _ in ev).items())}; preperiod max {max((pre for _, _, pre in ev), default=0)}")

    print("\n(3) eventually periodic traces: eventual period of xhat and its zero block test")
    rec = []
    zero_blocks = 0
    for s, p, pre in ev[:400]:
        x = unpack(reconstruct(pack(rho[s:s + 1].T.repeat(64, axis=1)), M)[:, :1], 64)[:, 0]
        ep = eventual_period(x, 2048, 3)
        if ep is None:
            rec.append((hexseed(s, WIDTH), p, pre, None, None))
            continue
        per, xpre = ep
        block = x[xpre:xpre + per]
        zero_blocks += int(block.sum() == 0)
        rec.append((hexseed(s, WIDTH), p, pre, per, xpre))
    decided = [r for r in rec if r[3] is not None]
    print(f"  of {len(rec)} such traces, xhat eventually periodic (period <= 2048) in {len(decided)}; "
          f"xhat periods: {sorted(Counter(r[3] for r in decided).items())[:12]}; zero period blocks: {zero_blocks}")
    for r in rec[:10]:
        print(f"    seed {r[0]}: rho period {r[1]} preperiod {r[2]} -> xhat period {r[3]} preperiod {r[4]}")
    json.dump(dict(eventually_periodic=ev, xhat=rec, frac5_mean=float(frac.mean())),
              open(HERE + "/right_seed_margin_periodic.json", "w"), indent=1)


if __name__ == "__main__":
    main()
