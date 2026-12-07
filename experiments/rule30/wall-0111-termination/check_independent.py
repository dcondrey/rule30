"""Independent re-check with a plain-list Rule 30 simulator (no integer bit tricks, no wlib).

Usage: uv run --offline --no-project --with numpy python -B check_independent.py [RMAX=14]
Checks: (1) G(y) mod 2 = 1_H(y) for y < 2^12; (2) B(r) for r <= RMAX against e1_budget.json, with the
certificate rebuilt from S20 and the C_m words given as strings; (3) the rank-kill witnesses (width, eta, rho of both rows) and the
H3 witness of e2_ranks_S22.json, recomputing rho and eta from their definitions. Writes
check_independent.json.
"""
import json
import sys

import numpy as np

RMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 14
S20 = np.load("../safe-invariant/safe_L20.npy")
DRIVE = (0, 1, 1, 1)


def cells(y):
    out = []
    while y:
        out.append(y & 1); y >>= 1
    return out


def block(c):
    for t in range(4):
        n = len(c)
        left = [DRIVE[t]] + c
        right = c + [0, 0]
        c = [left[j] ^ (right[j] | right[j + 1]) for j in range(n + 1)]
    while c and c[-1] == 0:
        c.pop()
    return c


def get(c, j):
    return c[j - 1] if j <= len(c) else 0


def in_H(c):
    return get(c, 1) == 0 and get(c, 2) == 0 and get(c, 3) == 0 and (get(c, 4), get(c, 5)) != (0, 0)


def bits(s):
    return [int(ch) for ch in s]


P, QA, QB = bits("0100110"), bits("01010110"), bits("00100101")
GA = [g for g in map(lambda i: [(i >> k) & 1 for k in range(5)], range(32))
      if g[0] == 0 and (g[1] == 1 or (g[2] == 0 and g[3] == 0))]
GB = [g for g in map(lambda i: [(i >> k) & 1 for k in range(5)], range(32))
      if (g[0] == 0 or (g[1] and g[2] and g[4])) and (not (g[2] and g[3]) or g[1])]


def certified(c):
    if S20[sum(get(c, j) << (j - 1) for j in range(1, 21))]:
        return True
    m = 0
    while [get(c, 7 * m + j) for j in range(1, 8)] == P:
        m += 1
    rest = [get(c, 7 * m + j) for j in range(1, 14)]
    return any(rest == QA + g for g in GA) or any(rest == QB + g for g in GB)


def visits(y):
    c, v = cells(y), 0
    for k in range(6000):
        if certified(c):
            return v
        v += in_H(c)
        c = block(c)
    raise RuntimeError(y)


def run(c, n):
    for _ in range(n):
        c = block(c)
    return c


def rho(c, tau):
    base = in_H(run(c, tau))
    for j in range(4 * tau + 5, 0, -1):
        d = c + [0] * max(0, j - len(c))
        d = d[:]; d[j - 1] ^= 1
        if in_H(run(d, tau)) != base:
            return j
    return 0


def eta(c):
    m = 0
    while [get(c, 7 * m + j) for j in range(1, 8)] == P:
        m += 1
    best = 0
    for w in [QA + g for g in GA] + [QB + g for g in GB]:
        L = 0
        while L < 13 and get(c, 7 * m + L + 1) == w[L]:
            L += 1
        best = max(best, L)
    return 7 * m + best


res = {}
res["trigger"] = all((get(block(cells(y)), 1) == 1) == in_H(cells(y)) for y in range(1 << 12))
e1 = json.load(open("e1_budget.json"))
B, run_max = {}, 0
for r in range(0, RMAX + 1):
    lo = 0 if r == 0 else 1 << (r - 1)
    run_max = max([run_max] + [visits(y) for y in range(lo, 1 << r)])
    B[r] = run_max
res["B_r_plain"] = B
res["B_r_agrees"] = all(B[r] == e1["B_r"][str(r)] for r in B)
e2 = json.load(open("e2_ranks_S22.json"))
wit = {}
for name, w in e2["rank_witnesses"].items():
    c0 = run(cells(w["seed"]), w["from_block"])
    c1 = run(c0, w["to_block"] - w["from_block"])
    assert in_H(c0) and in_H(c1)
    t2, c2 = 1, block(c1)
    while not in_H(c2):
        t2, c2 = t2 + 1, block(c2)
    tau0 = w["to_block"] - w["from_block"]
    wit[name] = {"from": {"w": len(c0), "eta": eta(c0), "rho": rho(c0, tau0)},
                 "to": {"w": len(c1), "eta": eta(c1), "rho": rho(c1, t2)},
                 "json_from": w["from"], "json_to": w["to"]}
    wit[name]["agree"] = wit[name]["from"] == w["from"] and wit[name]["to"] == w["to"]
res["rank_witnesses"] = wit
h = e2["H3"]["first_rho_over_49"]
if h:
    c = run(cells(h["seed"]), h["block"])
    res["H3_witness_rho"] = rho(c, h["tau"]); res["H3_witness_agrees"] = res["H3_witness_rho"] == h["rho"]
json.dump(res, open("check_independent.json", "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "rank_witnesses"}), {k: v["agree"] for k, v in wit.items()})
