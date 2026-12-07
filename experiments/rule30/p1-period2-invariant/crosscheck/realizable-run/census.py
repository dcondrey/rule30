"""Own re-implementation of the lens census (Section 3 of RESULTS-REALIZABLE-RUN.md).
For every prefix W in L_n (L = the factor language of a forbidden list), the forced
continuation at scale n for n+2 steps; run_lang = steps survived inside L (junction included),
run_Ec = steps with cut cell == c, joint = min. With --sat-exact (n <= 30 intended) every
list-survivor W.Q[:k] is additionally decided in R by the own CNF decider, giving run_lang_R.

usage: census.py Rexact30|R13 n_lo n_hi [--sat-exact]"""
import json
import math
import sys
import time
from collections import Counter

import numpy as np

sys.path.insert(0, "experiments/rule30/p1-period2-invariant/crosscheck/realizable-run")
from rcheck import P1, Batch, RDecider, enumerate_factor_language, factor_codes, kills_by_factors  # noqa: E402

lang_name, n_lo, n_hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
sat_exact = "--sat-exact" in sys.argv
ALL = json.load(open(f"{P1}/uc/r1-hardcore/r_exact_language.json"))["forbidden"]
if lang_name == "Rexact30":
    factors = ALL
elif lang_name == "R13":
    factors = [f for f in ALL if len(f) <= 13]
elif lang_name == "Rexact41":
    ex = json.load(open("experiments/rule30/p1-period2-invariant/crosscheck/realizable-run/exact_lang.json"))
    assert ex["reached"] >= 41, ex["reached"]
    factors = [f for f in ex["forbidden"] if len(f) <= 41]
else:
    raise SystemExit("lang")
print(f"language {lang_name}: {len(factors)} factors, max length {max(map(len, factors))}", flush=True)
codes = factor_codes(factors)

dec = RDecider(2 * n_hi + 2) if sat_exact else None
prev_count = None
summary = []
for n in range(n_lo, n_hi + 1):
    t0 = time.time()
    words, roll, counts = enumerate_factor_language(factors, n)
    N = len(words)
    h = math.log2(counts[-1] / counts[-2])
    null_joint = h * n / (2 - h)
    null_lang = h * n / (1 - h)
    syms = np.where(words == 1, 1, 2).astype(np.int8)
    b = Batch(syms)
    steps = n + 2
    alive = np.ones(N, dtype=bool)
    run_lang = np.full(N, steps, dtype=np.int32)
    killer = Counter()
    run_E = {2: np.full(N, steps, dtype=np.int32), 3: np.full(N, steps, dtype=np.int32)}
    Ealive = {2: np.ones(N, dtype=bool), 3: np.ones(N, dtype=bool)}
    Qbits = np.empty((N, steps), dtype=np.int8)
    for j in range(steps):
        s, cell = b.forced_step(n)
        bit = (s == 1).astype(np.int8)
        Qbits[:, j] = bit
        roll, dead, which = kills_by_factors(roll, bit, codes, n + j + 1)
        newly = dead & alive
        run_lang[newly] = j
        for fi, cnt in zip(*np.unique(which[newly], return_counts=True)):
            killer[factors[fi]] += int(cnt)
        alive &= ~dead
        for c in (2, 3):
            leave = (cell != c) & Ealive[c]
            run_E[c][leave] = j
            Ealive[c] &= ~leave
    N_k = [int((run_lang >= k).sum()) for k in range(0, int(run_lang.max()) + 1)]
    full = int((run_lang >= steps).sum())
    joint = {c: np.minimum(run_lang, run_E[c]) for c in (2, 3)}
    row = {"n": n, "L": N, "h": round(h, 3), "null_lang": round(null_lang, 1), "null_joint": round(null_joint, 1),
           "lang_deepest": int(run_lang.max()), "full": full,
           "E2": int(run_E[2].max()), "E3": int(run_E[3].max()),
           "joint2": int(joint[2].max()), "joint3": int(joint[3].max()), "need": n + 2,
           "N_k": N_k, "killer_top8": killer.most_common(8)}
    line = (f"n={n} |L_n|={N} h={h:.3f} null_lang={null_lang:.1f} null_joint={null_joint:.1f} | "
            f"LANG deepest={row['lang_deepest']} ({row['lang_deepest']/n:.3f} n) full(n+2)={full} | "
            f"E c2={row['E2']} c3={row['E3']} | joint c2={row['joint2']} c3={row['joint3']} need={n+2}")
    if sat_exact:
        # exact R: every list-survivor W.Q[:k] (k>=1) decided by SAT; stop a word at its first rejection
        run_R = run_lang.copy()
        src_bits = np.where(words == 1, "1", "0")
        checked = 0
        rejected = 0
        rejected_examples = []
        order = np.argsort(-run_lang)
        for idx in order:
            if run_lang[idx] == 0:
                break
            wb = "".join(src_bits[idx])
            qb = "".join("1" if x == 1 else "0" for x in Qbits[idx])
            for k in range(1, int(run_lang[idx]) + 1):
                checked += 1
                if not dec.member(wb + qb[:k]):
                    run_R[idx] = k - 1
                    rejected += 1
                    if len(rejected_examples) < 3:
                        rejected_examples.append((wb, qb[:k], k, int(run_lang[idx])))
                    break
        jointR = {c: np.minimum(run_R, run_E[c]) for c in (2, 3)}
        row.update({"sat_checked": checked, "sat_rejected_words": rejected,
                    "langR_deepest": int(run_R.max()),
                    "jointR2": int(jointR[2].max()), "jointR3": int(jointR[3].max()),
                    "rejected_examples": rejected_examples,
                    "min_len_gt30_survivor": int(min([n + k for k in range(1, steps + 1) if (run_lang >= k).any() and n + k > 30] or [0]))})
        line += (f" || SAT exact: checked={checked} rejected={rejected} LANG_R deepest={row['langR_deepest']}"
                 f" joint_R c2={row['jointR2']} c3={row['jointR3']}")
    line += f"  ({time.time()-t0:.1f}s)"
    print(line, flush=True)
    print("    N_k:", " ".join(f"{k}:{v}" for k, v in enumerate(N_k)), flush=True)
    print("    killers:", ", ".join(f"{f}:{c}" for f, c in row["killer_top8"]), flush=True)
    summary.append(row)
json.dump(summary, open(f"experiments/rule30/p1-period2-invariant/crosscheck/realizable-run/census_{lang_name}_{n_lo}-{n_hi}{'_sat' if sat_exact else ''}.json", "w"), indent=1)
print("done")
