"""E2/E3: producer reach and candidate ranks on every first return of every seed y < 2^S.

Usage: uv run --offline --no-project --with numpy python -B e2_ranks.py [S=22]
Needs scratch/e1_returns.npz (from e1_budget.py). For a return h = G^k(y) -> G^(k+tau)(y):
  rho(h) = largest j <= 4 tau + 5 such that flipping cell j of h changes in_H(G^tau(.)) (0 if none);
  eta(h) = longest prefix of h that is a prefix of a word of P* (Q_A H_A + Q_B H_B).
Ranks R1 rho, R2 eta, R3 width - rho, R4 (rho, eta) must strictly decrease from h to h' on every
return; the first violation (smallest seed, earliest block) of each is a witness. Writes
e2_ranks.json with witnesses, H3 verdict and reach distributions.
"""
import json
import sys
from collections import Counter
from multiprocessing import Pool

import numpy as np

from wlib import G, in_H, P, QA, QB, HA, HB

S = int(sys.argv[1]) if len(sys.argv) > 1 else 22
TAILS = [QA | (g << 8) for g in HA] + [QB | (g << 8) for g in HB]


def Gn(y, n):
    for _ in range(n):
        y = G(y)
    return y


def rho(h, tau):
    base = in_H(Gn(h, tau))
    for j in range(4 * tau + 5, 0, -1):
        if in_H(Gn(h ^ (1 << (j - 1)), tau)) != base:
            return j
    return 0


def eta(h):
    m = 0
    while h & 127 == P:
        h >>= 7
        m += 1
    best = 0
    for t in TAILS:
        x, L = h ^ t, 0
        while L < 13 and not (x >> L) & 1:
            L += 1
        best = max(best, L)
    return 7 * m + best


RANKS = {"R1_rho": lambda r: r["rho"], "R2_eta": lambda r: r["eta"],
         "R3_width_minus_rho": lambda r: r["w"] - r["rho"], "R4_rho_eta": lambda r: (r["rho"], r["eta"])}


def work(args):
    seeds, ks, taus = args
    viol = {}
    hist = Counter(); slack = Counter(); slack_tau = Counter(); beyond = 0; over49 = None; n = 0
    i = 0
    while i < len(seeds):
        y = int(seeds[i]); j = i
        while j < len(seeds) and seeds[j] == seeds[i]:
            j += 1
        # chain of H states for this seed: blocks ks[i..j-1] and the last one ks[j-1]+taus[j-1]
        blocks = [int(k) for k in ks[i:j]] + [int(ks[j - 1]) + int(taus[j - 1])]
        states, x, t = [], y, 0
        for b in blocks:
            x = Gn(x, b - t); t = b; states.append(x)
        recs = []
        for q in range(len(blocks)):
            h = states[q]
            r = {"w": h.bit_length(), "eta": eta(h)}
            if q < len(blocks) - 1:
                tau = blocks[q + 1] - blocks[q]
                r["rho"] = rho(h, tau)
                n += 1
                hist[r["rho"]] += 1
                slack[4 * tau + 5 - r["rho"]] += 1
                slack_tau[(tau, 4 * tau + 5 - r["rho"])] += 1
                beyond += r["rho"] > r["w"]
                if r["rho"] > 49 and over49 is None:
                    over49 = {"seed": y, "block": blocks[q], "tau": tau, "rho": r["rho"], "width": r["w"]}
            else:
                # last visit: reach toward the absence of any further visit is undefined; use rho = 0
                r["rho"] = 0
            recs.append(r)
        for q in range(len(recs) - 1):
            a, c = recs[q], recs[q + 1]
            if q + 1 == len(recs) - 1:
                continue  # rho of the final visit is not defined by a return
            for name, f in RANKS.items():
                if name not in viol and not f(c) < f(a):
                    viol[name] = {"seed": y, "from_block": blocks[q], "to_block": blocks[q + 1],
                                  "from": {**a}, "to": {**c}}
        i = j
    return viol, hist, slack, slack_tau, beyond, over49, n


if __name__ == "__main__":
    z = np.load("scratch/e1_returns.npz")
    sel = z["seed"] < (1 << S)
    sd, k, tau = z["seed"][sel], z["k"][sel], z["tau"][sel]
    cuts = np.searchsorted(sd, np.arange(0, 1 << S, 1 << max(S - 9, 0)))
    cuts = list(cuts) + [len(sd)]
    jobs = [(sd[a:b], k[a:b], tau[a:b]) for a, b in zip(cuts, cuts[1:]) if b > a]
    viol, hist, slack, slack_tau, beyond, over49, n = {}, Counter(), Counter(), Counter(), 0, None, 0
    with Pool(10) as p:
        for v, h, s, st, bey, o49, nn in p.map(work, jobs):
            for name, w in v.items():
                if name not in viol or (w["seed"], w["from_block"]) < (viol[name]["seed"], viol[name]["from_block"]):
                    viol[name] = w
            hist += h; slack += s; slack_tau += st; beyond += bey; n += nn
            if o49 and (over49 is None or o49["seed"] < over49["seed"]):
                over49 = o49
    out = {"S": S, "returns_measured": n, "rank_witnesses": viol,
           "surviving_ranks": [r for r in RANKS if r not in viol],
           "H3": {"verdict": "killed" if over49 else "survives", "first_rho_over_49": over49},
           "rho_hist": dict(sorted(hist.items())), "slack_hist_4tau5_minus_rho": dict(sorted(slack.items())),
           "returns_with_rho_beyond_width": beyond,
       "per_tau_share_slack_le_11": {t: sum(v for (u, s_), v in slack_tau.items() if u == t and s_ <= 11) /
                                     sum(v for (u, _), v in slack_tau.items() if u == t)
                                     for t in sorted({u for u, _ in slack_tau})},
       "per_tau_slack_hist": {str(t): {str(s_): v for (u, s_), v in sorted(slack_tau.items()) if u == t}
                              for t in sorted({u for u, _ in slack_tau})},
       "per_tau_count": {t: sum(v for (u, _), v in slack_tau.items() if u == t) for t in sorted({u for u, _ in slack_tau})}}
    json.dump(out, open("e2_ranks_S%d.json" % S, "w"), indent=1)
    print("returns", n, "survivors", out["surviving_ranks"], "H3", out["H3"], "beyond width", beyond)
    for name, w in viol.items():
        print(name, w["seed"], w["from_block"], "->", w["to_block"], w["from"], w["to"])
    print("rho max", max(hist), "slack top", slack.most_common(6))
