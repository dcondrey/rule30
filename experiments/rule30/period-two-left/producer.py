"""What supplies the free phase: wall shields (checkerboard blocks) along long-lived orbits.

For a seed x of width w, the free phase is the steps k in [ceil(w/2), K) (RESULTS.md section 2).
At each step the row F^(2k) x is decomposed as v (01)^s with s maximal (the wall shield, 2s cells,
equivalently a run of zeros in rho_k = 1 - s(2k,-1) of length about s).  Section 4 shows that a
shield of s periods buys exactly s events plus a bounded remainder, so a step k is "shield-carried"
when s(k) >= 2 at that step (s(k) >= 1 is the same as rho_k = 0).  Measured: per seed, the free length f, the fraction of free steps
that are shield-carried, the longest rho zero run inside the free phase, and the shield length at
the start of the free phase.  Populations: the census argmax seeds (bl_census output) and N uniform
controllable-phase survivors per width (sampled through the halving bijection), split by free.

usage: producer.py CENSUS_TXT[,..] N WIDTHS OUT.json      e.g. producer.py c.txt 20000 30,40 out.json
"""
import json
import random
import re
import sys


def step(x):
    return (x >> 1) ^ (x | (x << 1))


def alive(x):
    return ((x ^ (x >> 1)) & 1) == 1


def shield_periods(x):
    s = 0
    while ((x >> (2 * s)) & 3) == 1:   # cells -(2s+1) = 1, -(2s+2) = 0
        s += 1
    return s


def profile(x):
    w = x.bit_length()
    kc = (w + 1) // 2
    rows = [x]
    while alive(rows[-1]):
        rows.append(step(step(rows[-1])))
    K = len(rows) - 1
    rho = [1 - (r & 1) for r in rows[:K]]
    free = list(range(kc, K))
    sh = [shield_periods(rows[k]) for k in free]
    zr, best = 0, 0
    for k in free:
        zr = zr + 1 if rho[k] == 0 else 0
        best = max(best, zr)
    return {"w": w, "K": K, "free": K - kc,
            "shield_carried": sum(1 for s in sh if s >= 2),
            "rho_zero_frac_free": (sum(1 for k in free if rho[k] == 0) / len(free)) if free else None,
            "longest_rho_zero_run_free": best,
            "shield_at_free_start": shield_periods(rows[kc]) if kc <= K else None}


def C_k_holds(x, k):
    for _ in range(k):
        if not alive(x):
            return False
        x = step(step(x))
    return alive(x)


def sample_live(w, rng):
    x, m = 0, 0
    while m + 2 <= w - 1:
        x |= rng.getrandbits(1) << m
        if not C_k_holds(x, m // 2):
            x ^= 1 << (m + 1)
        m += 2
    if m < w - 1:
        x |= rng.getrandbits(1) << m
    return x | (1 << (w - 1))


def main():
    census = sys.argv[1].split(",")
    n = int(sys.argv[2])
    widths = [int(a) for a in sys.argv[3].split(",")]
    out = sys.argv[4]
    res = {"census_argmax": [], "samples": {}}
    for fn in census:
        for line in open(fn):
            m = re.search(r"w=(\d+) .*argmax=([01]+)", line)
            if m and int(m[1]) >= 20:
                p = profile(int(m[2], 2))
                p["seed"] = m[2]
                res["census_argmax"].append(p)
    for p in res["census_argmax"]:
        print(f"argmax w={p['w']:3d} free={p['free']:3d} shield-carried={p['shield_carried']:3d} "
              f"rho0 frac={p['rho_zero_frac_free'] if p['rho_zero_frac_free'] is None else round(p['rho_zero_frac_free'], 2)} "
              f"longest rho0 run={p['longest_rho_zero_run_free']} shield at free start={p['shield_at_free_start']}")
    rng = random.Random(11)
    for w in widths:
        groups = {}
        for _ in range(n):
            p = profile(sample_live(w, rng))
            g = min(p["free"], 12)
            G = groups.setdefault(g, {"n": 0, "shield_carried": 0, "free_steps": 0, "rho0": 0,
                                      "longest_run_sum": 0, "shield_start_sum": 0})
            G["n"] += 1
            G["shield_carried"] += p["shield_carried"]
            G["free_steps"] += max(p["free"], 0)
            G["rho0"] += round((p["rho_zero_frac_free"] or 0) * max(p["free"], 0))
            G["longest_run_sum"] += p["longest_rho_zero_run_free"]
            G["shield_start_sum"] += p["shield_at_free_start"] or 0
        res["samples"][w] = groups
        print(f"w={w}: free -> (seeds, shield-carried share of free steps, rho=0 share, mean longest rho0 run, mean shield at start)")
        for g in sorted(groups):
            G = groups[g]
            fs = G["free_steps"] or 1
            print(f"  free {'>=' if g == 12 else '=='}{g:2d}: {G['n']:6d}  {G['shield_carried']/fs:.3f}  {G['rho0']/fs:.3f}  "
                  f"{G['longest_run_sum']/G['n']:.2f}  {G['shield_start_sum']/G['n']:.2f}")
    json.dump(res, open(out, "w"), indent=1)


if __name__ == "__main__":
    main()
