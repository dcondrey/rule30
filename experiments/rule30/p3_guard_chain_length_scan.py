"""P3 rise-chain route: measure actual two-time high-bit invariance runs on
the real zero-seed B- and C-orbits, before attempting to construct the
predecessor-word certificate of RESULTS-p3-rise-chain-transparency.md
section 2 cheaply.

The theorem (section 1, equations 2-3, 8) proves: K consecutive guards
starting at time a at site i imply h_{a+2K}=h_a, the high bit at that site
is unchanged after 2K more generator applications. This script measures the
CONCLUSION directly against real digit data (h_{a+2K}=h_a), which upper
bounds what any correct certificate for the guard-satisfying subset could
ever exploit, without needing to encode the guard language itself.

This is a finite empirical scan, not a theorem. It does not prove a bound
on K for all n; it reports the measured trend up to the tested depth.

Includes the disconfirming control: the identical scan against an i.i.d.
random bit column of the same shape. A real-vs-random gap distinguishes
genuine (if still bounded) correlation from a plateau that is simply what
any bounded-alphabet column does at this sample count.
"""
import json
import random
import statistics
from pathlib import Path


def apply_gen(seq, init):
    p, q = init
    out = []
    for x in seq:
        d, h = x & 1, x >> 1
        np_ = d ^ (p | q)
        nq_ = h ^ (q | d)
        out.append(np_ + 2 * nq_)
        p, q = np_, nq_
    return out


def B(seq):
    return apply_gen(seq, (1, 0))


def C(seq):
    return apply_gen(seq, (0, 1))


def high(x):
    return x >> 1


def max_chain_lengths(gen, m, t):
    grid = [[0] * m]
    cur = grid[0]
    for _ in range(t):
        cur = gen(cur)
        grid.append(cur)
    results = []
    for i in range(1, m - 1):
        col = [high(grid[s][i]) for s in range(t + 1)]
        best_k = 0
        for a in range(0, t - 2, 2):
            k = 0
            while a + 2 * (k + 1) <= t and col[a + 2 * (k + 1)] == col[a]:
                k += 1
            best_k = max(best_k, k)
        results.append(best_k)
    return results


def random_control_lengths(m, t, seed):
    rng = random.Random(seed)
    grid = [[rng.getrandbits(1) for _ in range(m)] for _ in range(t + 1)]
    results = []
    for i in range(1, m - 1):
        col = [grid[s][i] for s in range(t + 1)]
        best_k = 0
        for a in range(0, t - 2, 2):
            k = 0
            while a + 2 * (k + 1) <= t and col[a + 2 * (k + 1)] == col[a]:
                k += 1
            best_k = max(best_k, k)
        results.append(best_k)
    return results


def bucket_stats(results, buckets):
    out = []
    for lo, hi in buckets:
        seg = results[lo - 1:hi - 1]
        if seg:
            out.append({
                "site_lo": lo, "site_hi": hi,
                "max_K": max(seg), "mean_K": statistics.mean(seg),
            })
    return out


def main():
    m = t = 2200
    buckets = [(1, 10), (10, 50), (50, 200), (200, 600), (600, 1200), (1200, 2000), (2000, m - 2)]
    report = {}
    for name, gen in (("B", B), ("C", C)):
        results = max_chain_lengths(gen, m, t)
        stats = bucket_stats(results, buckets)
        report[name] = {"sites_scanned": m - 2, "time_depth": t, "overall_max_K": max(results), "buckets": stats}
        for s in stats:
            print(f"{name} sites {s['site_lo']:5d}-{s['site_hi']:5d}: max K={s['max_K']:4d}, mean K={s['mean_K']:6.2f}")
        print(f"{name} overall max K: {max(results)}")
    control_results = random_control_lengths(m, t, seed=20260918)
    control_stats = bucket_stats(control_results, buckets)
    control_mean = statistics.mean(control_results)
    for s in control_stats:
        print(f"random control sites {s['site_lo']:5d}-{s['site_hi']:5d}: max K={s['max_K']:4d}, mean K={s['mean_K']:6.2f}")
    print(f"random control overall max K: {max(control_results)}, mean K: {control_mean:.2f}")
    out = {
        "schema": "rule30.p3-guard-chain-length-scan.v1",
        "measures": "max_a max_K such that high(gen^{a+2K}(0))_i == high(gen^a(0))_i, for each site i",
        "interpretation": "Upper bound on what the rise-chain guard certificate could ever exploit at that site; empirical, not a proof for all n. Compared against an i.i.d. random-bit-column control of the same shape to distinguish real correlation from sampling artifact.",
        "generators": report,
        "random_control": {"overall_max_K": max(control_results), "overall_mean_K": control_mean, "buckets": control_stats},
    }
    Path(__file__).with_name("p3-guard-chain-length-scan.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
