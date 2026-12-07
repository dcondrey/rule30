"""Screens Z and Pd and the unscreened reports of PREREGISTRATION.md.

Reads levels/*.txt written by cross_levels.c, writes cross-term.json.
"""
import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
KS = range(10, 29)
MIN_PAIRS_LOG = 12
SEEDS = range(1, 21)


def load(name):
    L, I = {}, {}
    for line in open(HERE / "levels" / f"{name}.txt"):
        f = line.split()
        if f[0] == "L":
            L[(int(f[1]), int(f[2]))] = (int(f[3]), int(f[4]))
        else:
            I[int(f[1])] = int(f[2])
    return L, I


def index_set():
    return [(K, j) for K in KS for j in range(K) if K - j - 1 >= MIN_PAIRS_LOG]


def sd_Y(K, j):
    n = 1 << j
    var_pair = 4 * n * n * (n + 1) * (2 * n + 1) / 6
    return math.sqrt((1 << (K - j - 1)) * var_pair)


def stats(L):
    zs, ps = [], []
    for K, j in index_set():
        P, Y = L[(K, j)]
        zs.append(Y / sd_Y(K, j))
        ps.append(P / 2 ** (K + j - 1))
    return dict(Q=sum(z * z for z in zs) / len(zs), zbar=sum(zs) / len(zs),
                maxabsz=max(abs(z) for z in zs), maxabsp1=max(abs(p - 1) for p in ps),
                n=len(zs), z=zs, p=ps)


def shares(L, I):
    out = {}
    for K in KS:
        N = 1 << K
        tot = I[K] - N
        out[K] = dict(
            f=[sum(sum(L[(K, j)]) for j in range(K - c, K)) / tot for c in range(1, 6)],
            rho=sum(L[(K, j)][1] for j in range(K)) / sum(L[(K, j)][0] for j in range(K)),
            I_over_N3=I[K] / N ** 3)
    return out


def band(vals):
    v = sorted(vals)
    # 20 values: 1st percentile ~ min, 99th ~ max (linear interpolation)
    def q(p):
        x = p * (len(v) - 1)
        lo = int(math.floor(x))
        hi = min(lo + 1, len(v) - 1)
        return v[lo] + (v[hi] - v[lo]) * (x - lo)
    return q(0.01), q(0.99)


def main():
    iid = {s: stats(load(f"iid_{s}")[0]) for s in SEEDS}
    bands = {k: band([iid[s][k] for s in SEEDS]) for k in ("Q", "zbar", "maxabsz", "maxabsp1")}
    res = dict(index_pairs=len(index_set()), bands=bands, runs={})
    print(f"index set: {len(index_set())} (K, j) pairs, K = 10..28, >= 4096 pairs per level")
    print("iid 20-seed bands (1st..99th pct):",
          {k: (round(a, 4), round(b, 4)) for k, (a, b) in bands.items()})
    iid_shares = {s: shares(*load(f"iid_{s}")) for s in SEEDS}
    for name in ("centre", "resid", "biased", "ones", "tm"):
        L, I = load(name)
        st = stats(L)
        verdict = {k: not (bands[k][0] <= st[k] <= bands[k][1]) for k in bands}
        sh = shares(L, I)
        rank = {}
        for K in KS:
            rank[K] = [sum(1 for s in SEEDS if iid_shares[s][K]["f"][c] < sh[K]["f"][c]) for c in range(5)]
        res["runs"][name] = dict(stats={k: st[k] for k in ("Q", "zbar", "maxabsz", "maxabsp1", "n")},
                                 outside_band=verdict, z=st["z"], p=st["p"],
                                 shares=sh, share_rank_among_20_iid=rank)
        print(f"{name:7s} Q={st['Q']:.4g} zbar={st['zbar']:+.4g} max|z|={st['maxabsz']:.4g} "
              f"max|p-1|={st['maxabsp1']:.4g} outside={[k for k, v in verdict.items() if v]}")
    res["iid_shares"] = {s: iid_shares[s] for s in SEEDS}
    c = res["runs"]["centre"]["shares"]
    print("centre top-level shares f_1..f_5, rho, I/N^3, rank of f_1..f_5 among 20 iid:")
    for K in KS:
        print(f"  K={K:2d} f={[round(v, 3) for v in c[K]['f']]} rho={c[K]['rho']:+.3f} "
              f"I/N^3={c[K]['I_over_N3']:.3g} rank={res['runs']['centre']['share_rank_among_20_iid'][K]}")
    (HERE / "cross-term.json").write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
