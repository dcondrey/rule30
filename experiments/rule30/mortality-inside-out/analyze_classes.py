"""Free phase = checks at t >= W (the check at t = W-1 is imposed in the level construction and kills nobody by construction).
Tests on the class census (lens B, D): is the pin a fair coin on trajectory classes after the fresh phase?

(1) Binomial test: for every check in the free phase (t >= W-1) with C = classes_before in [2, 200], the number
    killed K vs Binomial(C, 1/2): pooled mean of K/C, dispersion index var(K)/[C/4] by C-bin, and the two-sided
    tail: checks killing none (K = 0) and all (K = C) with C >= 6, against the fair expectation 2^(1-C) each.
(2) Singleton-class survival: once classes_before = 1, the number of further checks passed; fair coin predicts
    geometric(1/2): P(>= j) = 2^-j. Reports the empirical tail and the maximum, with the width where it occurs.
(3) Classes at the end of the fresh phase vs seeds: C_fresh(W), S_fresh(W), and their ratio (merging factor).
(4) The counting law on classes: max over checks of log2(classes_after) - (W - 1 - n) in the free phase.
"""
import glob, json, math, sys
from collections import defaultdict
import numpy as np

def main():
    files = sorted(glob.glob("class_census_*@*.json"))
    pooled = defaultdict(list); single = []; summary = {}
    for fn in files:
        key = fn[len("class_census_"):-len(".json")]; word, f = key.split("@"); f = int(f); p = len(word)
        dens = word.count("1") / p
        data = json.load(open(fn)); summary[key] = {}
        for Wstr, rec in sorted(data.items(), key=lambda kv: int(kv[0])):
            W = int(Wstr); checks = rec["checks"]
            fresh = [c for c in checks if c["t"] <= W - 1]; free = [c for c in checks if c["t"] >= W]   # t = W-1 is imposed by the level construction
            n_fresh = len(fresh)
            if not free: continue
            C_fresh = free[0]["classes_before"]; S_fresh = free[0]["seeds_before"]
            devs = []
            for i, c in enumerate(free):
                n = n_fresh + i + 1
                if c["classes_after"] > 0: devs.append(math.log2(c["classes_after"]) - (W - 1 - n))
                C = c["classes_before"]; K = C - c["classes_after"]
                if 2 <= C <= 200: pooled[C].append(K)
            # singleton survival
            run = 0; started = False; best = 0
            for c in free:
                if c["classes_before"] == 1:
                    if c["classes_after"] == 1: run += 1
                    else:
                        single.append((run, key, W, c["t"])); best = max(best, run); run = 0
            summary[key][W] = dict(seeds=rec["seeds"], S_fresh=S_fresh, C_fresh=C_fresh, n_fresh=n_fresh, checks=len(checks),
                                   death_t=checks[-1]["t"], capped=rec["capped"], max_dev_classes=max(devs) if devs else None,
                                   singleton_max=best)
    # (1) binomial
    print("# (1) pooled per-check class kills in the free phase vs Binomial(C, 1/2)")
    bins = [(2, 3), (4, 7), (8, 15), (16, 31), (32, 63), (64, 200)]
    for lo, hi in bins:
        Ks = []; Cs = []
        for C in range(lo, hi + 1):
            for K in pooled.get(C, []): Ks.append(K); Cs.append(C)
        if not Ks: continue
        Ks = np.array(Ks, float); Cs = np.array(Cs, float)
        frac = Ks.sum() / Cs.sum(); disp = np.mean((Ks - Cs / 2) ** 2) / np.mean(Cs / 4)
        none = int((Ks == 0).sum()); allk = int((Ks == Cs).sum()); exp_tail = float(np.sum(2.0 ** (1 - Cs)))
        print(f"  C in [{lo},{hi}]: checks {len(Ks)}, kill fraction {frac:.3f}, dispersion index {disp:.2f} (fair = 1), "
              f"kill-none {none}, kill-all {allk}, fair expectation of each {exp_tail / 2:.1f}")
    # (2) singleton survival
    print("# (2) singleton class: further checks passed before death (pooled over drives and widths)")
    runs = np.array([r for r, *_ in single])
    for j in range(0, 9):
        print(f"  P(>= {j}) empirical {np.mean(runs >= j):.3f} (n={len(runs)}) fair {2.0 ** -j:.3f}")
    top = sorted(single, reverse=True)[:6]
    print("  longest:", top)
    # (3)(4)
    print("# (3) classes and seeds at the end of the fresh phase; (4) counting-law deviation on classes")
    for key, s in summary.items():
        Ws = sorted(s)
        line = " ".join(f"{W}:{s[W]['S_fresh']}/{s[W]['C_fresh']}" for W in Ws if W % 4 == 0)
        md = max(v["max_dev_classes"] for v in s.values() if v["max_dev_classes"] is not None)
        mn = min(v["max_dev_classes"] for v in s.values() if v["max_dev_classes"] is not None)
        print(f"  {key}: seeds/classes at first free check {line}")
        deaths = " ".join("%d:%d%s" % (W, s[W]["death_t"], "cap" if s[W]["capped"] else "") for W in Ws if W % 4 == 0)
        print(f"      log2(classes) - (W-1-n) over free checks: max {md:.2f} min-of-max {mn:.2f}; deaths (W:t) {deaths}")
        # exponent of C_fresh
        xs = np.array([W for W in Ws if W >= 16]); ys = np.array([math.log2(s[W]['C_fresh']) for W in Ws if W >= 16])
        zs = np.array([math.log2(s[W]['S_fresh']) for W in Ws if W >= 16])
        if len(xs) > 3:
            print(f"      log2 C_fresh slope {np.polyfit(xs, ys, 1)[0]:.3f}, log2 S_fresh slope {np.polyfit(xs, zs, 1)[0]:.3f} (1-d = {1 - word.count('1')/len(word):.3f})")
    json.dump(summary, open("class_summary.json", "w"), indent=0)

if __name__ == "__main__":
    main()
