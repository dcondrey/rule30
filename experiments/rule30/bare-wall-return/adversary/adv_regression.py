"""Regression set: chains (H visits, gaps, certificate) for named seeds. Writes adv_regression.json."""
import json
import time
from adv_returns import chain, decompose, inH

SEEDS = {"z=4": 4, "P.4": 50 + 128 * 4, "P.P.4": 50 + 128 * (50 + 128 * 4), "1967 (max H count w11)": 1967,
         "2125 (latest w12)": 2125, "64952 (gap 54, w16)": 64952, "884152 (gap 54, w20)": 884152,
         "577201 (30 visits, w20)": 577201, "653900 (latest w20)": 653900, "35464913 (latest entry w26)": 35464913,
         "8": 8, "56": 56}
out = {}
t0 = time.time()
for name, s in SEEDS.items():
    vis, st = chain(s)
    ks = [k for k, _ in vis]
    out[name] = dict(seed=s, width=s.bit_length(), b0=s & 1, H_visits=len(vis), bad_events=len(vis) + (s & 1),
                     status=st, visit_blocks=ks, gaps=[b - a for a, b in zip(ks, ks[1:])],
                     ell=[decompose(h)[0] for _, h in vis], h_mod_2_12=[h % 4096 for _, h in vis],
                     first_return_pairs_low_32=[[a % 2**32, b % 2**32] for (_, a), (_, b) in zip(vis, vis[1:])])
    print(name, len(vis), st, out[name]["gaps"])
out["seconds"] = round(time.time() - t0, 2)
open("adv_regression.json", "w").write(json.dumps(out, indent=1) + "\n")
