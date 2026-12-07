"""E3 control: reach of the first return for random H-rows, against the return chains of finite seeds.

Usage: uv run --offline --no-project --with numpy python -B e3_null.py [N_PER_TAU=3000] [SEED=7]
For each tau in {2, 3, 6, 8, 10, 12, 14}, rows of 4 tau + 40 uniform random bits are forced into H
(low five bits set to 8, 16 or 24) and kept only if their first return to H is at exactly tau blocks
(rejection sampling). rho is e2_ranks.rho. Writes e3_null.json: per tau, the share of rows with
4 tau + 5 - rho <= 11 and the slack histogram; compare e2_ranks_S22.json.
"""
import json
import random
import sys
from collections import Counter

from e2_ranks import rho
from wlib import G, in_H

N = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 7)


def first_return(y, cap):
    for k in range(1, cap + 1):
        y = G(y)
        if in_H(y):
            return k
    return None


out = {"N_per_tau": N, "per_tau": {}}
for tau in [2, 3, 6, 8, 10, 12, 14]:
    c, tried = Counter(), 0
    while sum(c.values()) < N:
        tried += 1
        y = (rng.getrandbits(4 * tau + 35) << 5) | rng.choice([8, 16, 24])
        if first_return(y, tau) != tau:
            continue
        c[4 * tau + 5 - rho(y, tau)] += 1
    out["per_tau"][tau] = {"accepted": N, "tried": tried,
                           "share_slack_le_11": sum(v for s, v in c.items() if s <= 11) / N,
                           "slack_top": c.most_common(5),
                           "slack_median": sorted(c.elements())[N // 2],
                           "slack_hist": dict(sorted(c.items()))}
json.dump(out, open("e3_null.json", "w"), indent=1)
for t, d in out["per_tau"].items():
    print(t, round(d["share_slack_le_11"], 3), d["slack_median"], d["slack_top"][:3])
