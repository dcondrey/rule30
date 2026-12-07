"""Phase 1.3: H-return chains from every seed of width <= W (3 processes). Writes adv_census_W<W>.json.
Per seed: H visits until certified entry. Features of each H state h = 2^ell u (u odd).
Usage: adv_census.py W"""
import json
import sys
import time
from collections import Counter
from multiprocessing import Pool

from adv_returns import chain, decompose


def runs1(u):
    return bin(u).count("01") + 1 if u else 0  # count of 1-runs


def first11(u):
    v = u & (u >> 1)
    return (v & -v).bit_length() - 1 if v else -1


def lcp(a, b):
    x = a ^ b
    return (x & -x).bit_length() - 1 if x else min(a.bit_length(), b.bit_length())


def work(rng):
    lo, hi = rng
    nvis_by_w = {}            # width -> Counter(n visits)
    best_chain = {}           # width -> (n, seed)
    best_gap = {}             # width -> (gap, seed, k1)
    latest = {}               # width -> (k, seed)
    best_lcp = {}             # width -> (lcp, seed)
    feat = Counter()          # (ell, pop(u), width(u)) over all visits
    feat_runs = Counter()
    dec = Counter()           # per return: did feature decrease / stay / increase
    gaps = Counter()
    entry = Counter()
    for s in range(lo, hi):
        w = s.bit_length()
        vis, st = chain(s)
        if not st.startswith("certified"):
            raise RuntimeError("uncertified seed %d" % s)
        entry[st.split(":")[1][:3]] += 1
        n = len(vis)
        nvis_by_w.setdefault(w, Counter())[n] += 1
        if n > best_chain.get(w, (-1,))[0]:
            best_chain[w] = (n, s)
        if vis and vis[-1][0] > latest.get(w, (-1,))[0]:
            latest[w] = (vis[-1][0], s)
        for k, h in vis:
            ell, u = decompose(h)
            feat_runs[runs1(u)] += 1
            feat[('ell', ell)] += 1
            feat[('pop_u', bin(u).count('1'))] += 1
            feat[('pop_frac_x10', 10 * bin(u).count('1') // u.bit_length())] += 1
        for (k1, h1), (k2, h2) in zip(vis, vis[1:]):
            g = k2 - k1
            gaps[g] += 1
            if g > best_gap.get(w, (-1,))[0]:
                best_gap[w] = (g, s, k1)
            e1, u1 = decompose(h1)
            e2, u2 = decompose(h2)
            for name, a, b in (("ell", e1, e2), ("pop_u", bin(u1).count("1"), bin(u2).count("1")),
                               ("runs_u", runs1(u1), runs1(u2)), ("first11", first11(h1), first11(h2))):
                dec[(name, (a > b) - (a < b))] += 1
        for i in range(len(vis)):
            for j in range(i + 1, len(vis)):
                L = lcp(vis[i][1], vis[j][1])
                if L > best_lcp.get(w, (-1,))[0]:
                    best_lcp[w] = (L, s)
    return dict(nvis_by_w=nvis_by_w, best_chain=best_chain, best_gap=best_gap, latest=latest,
                best_lcp=best_lcp, feat=feat, feat_runs=feat_runs, dec=dec, gaps=gaps, entry=entry)


def merge_max(dst, src):
    for w, v in src.items():
        if v[0] > dst.get(w, (-1,))[0]:
            dst[w] = v


def main():
    W = int(sys.argv[1])
    t0 = time.time()
    N = 1 << W
    step = 1 << 14
    chunks = [(a, min(a + step, N)) for a in range(0, N, step)]
    agg = dict(nvis_by_w={}, best_chain={}, best_gap={}, latest={}, best_lcp={},
               feat=Counter(), feat_runs=Counter(), dec=Counter(), gaps=Counter(), entry=Counter())
    with Pool(3) as pool:
        for r in pool.imap_unordered(work, chunks):
            for w, c in r["nvis_by_w"].items():
                agg["nvis_by_w"].setdefault(w, Counter()).update(c)
            for key in ("best_chain", "best_gap", "latest", "best_lcp"):
                merge_max(agg[key], r[key])
            for key in ("feat", "feat_runs", "dec", "gaps", "entry"):
                agg[key].update(r[key])
    out = dict(W=W, seeds=N, seconds=round(time.time() - t0, 1),
               max_visits_by_width={w: agg["best_chain"][w] for w in sorted(agg["best_chain"])},
               visit_count_hist_by_width={w: dict(sorted(agg["nvis_by_w"][w].items())) for w in sorted(agg["nvis_by_w"])},
               max_gap_by_width={w: agg["best_gap"][w] for w in sorted(agg["best_gap"])},
               latest_H_block_by_width={w: agg["latest"][w] for w in sorted(agg["latest"])},
               max_lcp_two_H_rows_one_orbit_by_width={w: agg["best_lcp"][w] for w in sorted(agg["best_lcp"])},
               gap_hist=dict(sorted(agg["gaps"].items())),
               feature_hist={'%s=%s' % k: v for k, v in sorted(agg['feat'].items())},
               runs_u_hist=dict(sorted(agg["feat_runs"].items())),
               per_return_change={"%s:%s" % (k, {1: "down", 0: "same", -1: "up"}[d]): v for (k, d), v in sorted(agg["dec"].items())},
               certificate_hist=dict(agg["entry"]))
    s = json.dumps(out, indent=1)
    print(s)
    open("adv_census_W%d.json" % W, "w").write(s + "\n")


if __name__ == "__main__":
    main()
