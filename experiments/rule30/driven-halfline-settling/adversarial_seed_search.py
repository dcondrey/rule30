"""A targeted search for a seed whose column 1 is NOT eventually periodic.

Uniform sampling cannot disconfirm the period-four claim: at width 32 a sample of a
few thousand covers about 5e-7 of the space, and if a non-periodic seed exists it is
structured rather than random.  This searches for one on purpose, by four routes.

  structured   long one-blocks, checkerboards, isolated and paired ones, and rows
               taken from the drive's own empty-seed orbit, at widths up to 64;
  guided       seeds whose late window matches a window that the free-exterior
               automaton says carries the other Z-label, which is where the
               abstraction and the measured dynamics disagree;
  climb        hill-climbing on single-bit flips, maximising the minimal period
               found, which is the objective a counterexample maximises;
  wide         a much larger uniform sample at a large width, for calibration.

A search that fails to find a counterexample is weak evidence, but it is evidence of
a different kind from more sampling, and its failure is reportable.
"""
from __future__ import annotations
import argparse, json, random, time
from halfline import step, run_halfline


def min_period(ww, rule, R, W, T, k, warmup, qmax):
    p = len(ww)
    mask = (1 << (T + W + 2)) - 1
    km = (1 << k) - 1
    S = R
    seq = []
    for t in range(T):
        if t >= warmup:
            seq.append(S & km)
        S = step(S, ww[t % p], rule, mask)
    tail = seq[len(seq) // 2:]
    for q in range(1, qmax + 1):
        if len(tail) < 10 * q:
            return None
        if all(tail[i] == tail[i + q] for i in range(len(tail) - q)):
            return q
    return None


def structured(W):
    out = {}
    for m in range(1, min(W, 48) + 1):
        out[f"ones^{m}"] = (1 << m) - 1
        out[f"(01)^{m}"] = sum(1 << (2 * i) for i in range(m)) & ((1 << W) - 1)
        out[f"(10)^{m}"] = sum(1 << (2 * i + 1) for i in range(m)) & ((1 << W) - 1)
        out[f"(011)^{m}"] = sum(3 << (3 * i) for i in range(m)) & ((1 << W) - 1)
        out[f"single@{m}"] = 1 << (m - 1)
    for d in range(1, min(W, 32)):
        out[f"pair@0,{d}"] = 1 | (1 << d)
    return out


def orbit_rows(ww, rule, W, times):
    """Rows of the drive's own empty-seed orbit, truncated to width W."""
    out = {}
    T = max(times) + 1
    mask = (1 << (T + W + 2)) - 1
    S = 0
    for t in range(T):
        if t in times:
            out[f"orbit@{t}"] = S & ((1 << W) - 1)
        S = step(S, ww[t % len(ww)], rule, mask)
    return out


def guided(ww, rule, W, j, T, warmup, scan=4096):
    """Seeds with x_1 = 1 at a zero-phase time after the warmup.

    For a drive whose Z-trace is claimed eventually 0, any such seed is a direct
    counterexample to that claim, so this doubles as the sharpest cheap
    disconfirming test and returns how many seeds were scanned.
    """
    p = len(ww)
    mask = (1 << (T + W + 2)) - 1
    out = {}
    scanned = 0
    for R in range(min(1 << W, scan)):
        scanned += 1
        S = R
        for t in range(T):
            if t >= warmup and ww[t % p] == 0 and (S & 1) == 1:
                out[f"label1@{R}"] = R
                break
            S = step(S, ww[t % p], rule, mask)
        if len(out) >= 8:
            break
    return out, scanned


def climb(ww, rule, W, T, k, warmup, qmax, steps, rnd):
    best = rnd.randrange(1 << W)
    bscore = min_period(ww, rule, best, W, T, k, warmup, qmax)
    bscore = qmax + 1 if bscore is None else bscore
    trace = [bscore]
    for _ in range(steps):
        cand = best ^ (1 << rnd.randrange(W))
        q = min_period(ww, rule, cand, W, T, k, warmup, qmax)
        score = qmax + 1 if q is None else q
        if score >= bscore:
            best, bscore = cand, score
        trace.append(bscore)
        if bscore == qmax + 1:
            break
    return best, bscore, trace[-1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--words", default="0111,0011,0001")
    ap.add_argument("--rule", type=int, default=30)
    ap.add_argument("-W", type=int, default=48)
    ap.add_argument("-T", type=int, default=2400)
    ap.add_argument("--warmup", type=int, default=1200)
    ap.add_argument("-k", type=int, default=2)
    ap.add_argument("--qmax", type=int, default=64)
    ap.add_argument("--climb-steps", type=int, default=400)
    ap.add_argument("--wide", type=int, default=20000)
    ap.add_argument("--json", default="adversarial-seed-search.json")
    a = ap.parse_args()
    rnd = random.Random(20260930)
    rows = []
    t0 = time.time()
    for w in a.words.split(","):
        ww = tuple(int(c) for c in w)
        cands = structured(a.W)
        cands.update(orbit_rows(ww, a.rule, a.W, {17, 101, 257, 1009}))
        g, gscan = guided(ww, a.rule, a.W, 4, a.T, a.warmup)
        cands.update(g)
        found, periods = [], {}
        for name, R in cands.items():
            q = min_period(ww, a.rule, R, a.W, a.T, a.k, a.warmup, a.qmax)
            periods[name] = q
            if q is None:
                found.append((name, R))
        cb, cs, cfinal = climb(ww, a.rule, a.W, a.T, a.k, a.warmup,
                               a.qmax, a.climb_steps, rnd)
        wide_bad = []
        for _ in range(a.wide):
            R = rnd.randrange(1 << a.W)
            if min_period(ww, a.rule, R, a.W, a.T, a.k, a.warmup, a.qmax) is None:
                wide_bad.append(R)
                if len(wide_bad) >= 4:
                    break
        seen = sorted({q for q in periods.values() if q is not None})
        rows.append({
            "w": w, "W": a.W, "T": a.T, "k": a.k, "qmax": a.qmax,
            "structured_and_guided_tested": len(cands),
            "late_label1_scan": gscan, "late_label1_found": len(g),
            "structured_periods_seen": seen,
            "structured_counterexamples": [n for n, _ in found],
            "climb_steps": a.climb_steps,
            "climb_best_period": None if cs == a.qmax + 1 else cs,
            "climb_found_counterexample": cs == a.qmax + 1,
            "wide_sample": a.wide, "wide_counterexamples": wide_bad,
        })
        print(f"w={w} W={a.W}: late x_1=1 at a zero phase in {len(g)} of "
              f"{gscan} seeds scanned;  {len(cands)} structured+guided seeds, periods "
              f"{seen}, counterexamples {[n for n, _ in found] or 'none'};  "
              f"hill-climb best period {None if cs == a.qmax+1 else cs}, "
              f"counterexample {cs == a.qmax + 1};  wide {a.wide} uniform, "
              f"counterexamples {wide_bad or 'none'}  [{time.time()-t0:.0f}s]",
              flush=True)
    json.dump({"rule": a.rule, "rows": rows}, open(a.json, "w"), indent=1)
    print("wrote", a.json)


if __name__ == "__main__":
    main()
