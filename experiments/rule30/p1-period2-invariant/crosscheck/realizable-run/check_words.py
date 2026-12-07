"""Section 2 of RESULTS-REALIZABLE-RUN.md from the two word sources, with the own decider."""
import json
import sys
import time
from collections import Counter

import numpy as np

sys.path.insert(0, "experiments/rule30/p1-period2-invariant/crosscheck/realizable-run")
from rcheck import P1, RDecider, first_forbidden, forced_continuation, sym_to_bits  # noqa: E402

sys.path.insert(0, P1)
from constant_tail_actual_frontier import endpoint_bits  # noqa: E402

OUT = "experiments/rule30/p1-period2-invariant/crosscheck/realizable-run"
t0 = time.time()
forbidden = json.load(open(f"{P1}/uc/r1-hardcore/r_exact_language.json"))["forbidden"]
words = []
for r in json.load(open(f"{P1}/demand_transient.json"))["records"]:
    for d in r["deep"]:
        words.append(("wide", r["n"], r["c"], d["W"], d["rho"]))
for r in json.load(open(f"{P1}/seam_history_narrow_sub5.json"))["records"]:
    if r["n"] >= 10:
        for W in r["top"]:
            words.append(("narrow", r["n"], r["c"], W, r["D"]))
by_g = Counter(g for g, *_ in words)
print(f"words: total={len(words)} {dict(by_g)}  (doc: 856, wide 366, narrow 490)")
print("distinct words:", len(set((g, n, c, W) for g, n, c, W, _ in words)), "distinct W strings:", len(set(W for *_, W, _ in words)))
# convention check against the repo's endpoint_bits
assert all(sym_to_bits(W) == endpoint_bits(tuple(int(x) for x in W)) for *_, W, _ in words)
print("endpoint_bits convention: symbol 1 -> bit 1, symbol 2 -> bit 0 confirmed on all words")

maxn = max(n for _, n, *_ in words)
dec = RDecider(2 * maxn + 2)
print(f"decider M={2*maxn+2}: {dec.nv} vars {dec.nclauses} clauses ({time.time()-t0:.1f}s)", flush=True)
rows = []
for g, n, c, W, rho in words:
    bits = sym_to_bits(W)
    real = dec.member(bits)
    ff = first_forbidden(bits, forbidden)
    rows.append({"grammar": g, "n": n, "c": c, "W": W, "rho": rho, "bits": bits, "realizable": real,
                 "first_forbidden": ff and {"index": ff[0], "factor": ff[1]}})
print(f"membership decided: {dec.calls} calls ({time.time()-t0:.1f}s)", flush=True)

real_rows = [r for r in rows if r["realizable"]]
unreal = [r for r in rows if not r["realizable"]]
print(f"realizable={len(real_rows)} unrealizable={len(unreal)}")
for g in ("wide", "narrow"):
    rs = [r for r in rows if r["grammar"] == g]
    print(f"  {g}: words={len(rs)} realizable={sum(r['realizable'] for r in rs)} unrealizable={sum(not r['realizable'] for r in rs)}")
print("consistency: unrealizable without a recorded factor:", sum(r["first_forbidden"] is None for r in unreal),
      "; realizable WITH a recorded factor:", sum(r["first_forbidden"] is not None for r in real_rows))
hist = Counter(r["first_forbidden"]["factor"] for r in unreal if r["first_forbidden"])
print("first-forbidden histogram:", dict(hist.most_common()))
print("factors with count <= 10:", sum(1 for f, v in hist.items() if v <= 10), "; distinct factors:", len(hist),
      "; 11 named top + rest:", sorted(hist.values(), reverse=True)[:11])
# per-grammar composition of the histogram
for g in ("wide", "narrow"):
    print(f"  {g} first-forbidden:", dict(Counter(r["first_forbidden"]["factor"] for r in unreal if r["grammar"] == g and r["first_forbidden"]).most_common(12)))

# minimality of each histogram factor, by own decider
bad_min = []
for f in hist:
    if dec.member(f) or not dec.member(f[:-1]) or not dec.member(f[1:]):
        bad_min.append(f)
print(f"minimality of {len(hist)} histogram factors (f out, f[:-1] in, f[1:] in): failures={bad_min}")
# and all 237
bad237 = [f for f in forbidden if dec.member(f) or not dec.member(f[:-1]) or not dec.member(f[1:])]
print(f"minimality of all 237 recorded factors: failures={bad237}  ({time.time()-t0:.1f}s)", flush=True)

wide = [r for r in rows if r["grammar"] == "wide"]
print("wide: contains 11 / 101001 / 0100101 anywhere:", sum("11" in r["bits"] for r in wide), sum("101001" in r["bits"] for r in wide), sum("0100101" in r["bits"] for r in wide))
print("wide: every word contains 11 or 101001 or 0100101:", all(any(f in r["bits"] for f in ("11", "101001", "0100101")) for r in wide))
print("wide: contains 11 or 00000 (the two factors the narrow grammar excludes at the source):", sum(("11" in r["bits"]) or ("00000" in r["bits"]) for r in wide))
print("wide words without 11 and without 00000:", [(r["n"], r["c"], r["bits"], r["first_forbidden"]) for r in wide if "11" not in r["bits"] and "00000" not in r["bits"]])
narrow = [r for r in rows if r["grammar"] == "narrow"]
print("narrow: contains 11 / 00000:", sum("11" in r["bits"] for r in narrow), sum("00000" in r["bits"] for r in narrow))

# the 45 realizable
print("\nrealizable words: grammars", Counter(r["grammar"] for r in real_rows))
print("realizable n set:", sorted(set(r["n"] for r in real_rows)))
print("realizable (n,c) counts:", sorted(Counter((r["n"], r["c"]) for r in real_rows).items()))
print("realizable rho max:", max(r["rho"] for r in real_rows), "; rho histogram:", sorted(Counter(r["rho"] for r in real_rows).items()))
print("narrow realizable fraction by n:", [(n, sum(r["realizable"] for r in narrow if r["n"] == n), sum(1 for r in narrow if r["n"] == n)) for n in sorted(set(r["n"] for r in narrow))])
deep = max(real_rows, key=lambda r: (r["rho"], r["n"]))
print("deepest realizable:", deep["W"], (deep["n"], deep["c"]), "rho", deep["rho"])
res = []
for r in real_rows:
    n, c = r["n"], r["c"]
    syms = np.array([[int(x) for x in r["W"]]], dtype=np.int8)
    Q, C = forced_continuation(syms, n + 2)
    qb = "".join("1" if x == 1 else "0" for x in Q[0])
    qs = "".join(str(int(x)) for x in Q[0])
    run_lang = n + 2
    for k in range(1, n + 3):
        if not dec.member(r["bits"] + qb[:k]):
            run_lang = k - 1
            break
    cells = [int(x) for x in C[0]]
    run_E = {cc: next((j for j, x in enumerate(cells) if x != cc), n + 2) for cc in (2, 3)}
    # the recorded rho (wide-grammar run: cut == c and no 11 at the junction) for cross-check
    rho_wide = n + 2
    prev = r["bits"][-1]
    for j in range(n + 2):
        if cells[j] != c or (prev == "1" and qb[j] == "1"):
            rho_wide = j
            break
        prev = qb[j]
    joint = min(run_lang, run_E[c])
    res.append({**r, "Q": qs, "cells": cells, "run_lang_R": run_lang, "run_E": run_E, "joint_c": joint, "rho_wide_recomputed": rho_wide})
res.sort(key=lambda r: (-r["joint_c"], r["n"]))
print("max run_lang_R among realizable:", max(r["run_lang_R"] for r in res), " (doc [C]: leave R within at most 5 steps)")
print("max joint (own c) among realizable:", max(r["joint_c"] for r in res), "at", [(r["n"], r["c"]) for r in res if r["joint_c"] == max(x["joint_c"] for x in res)])
print("max joint over both c:", max(min(r["run_lang_R"], r["run_E"][cc]) for r in res for cc in (2, 3)))
print("run_lang_R histogram:", sorted(Counter(r["run_lang_R"] for r in res).items()))
print("joint_c histogram:", sorted(Counter(r["joint_c"] for r in res).items()))
print("rho recomputed == recorded rho:", all(r["rho_wide_recomputed"] == r["rho"] for r in res), [(r["n"], r["c"], r["rho"], r["rho_wide_recomputed"]) for r in res if r["rho_wide_recomputed"] != r["rho"]][:5])
d = next(r for r in res if r["W"] == deep["W"])
print("deepest realizable: Q first 13 =", d["Q"][:13], "(doc 1212122121212); Q full =", d["Q"], "run_lang_R =", d["run_lang_R"], "run_E =", d["run_E"], "joint =", d["joint_c"])
for r in res[:8]:
    print("  ", r["grammar"], (r["n"], r["c"]), "rho", r["rho"], "W", r["W"], "run_lang_R", r["run_lang_R"], "run_E", r["run_E"], "joint", r["joint_c"])
json.dump({"rows": rows, "realizable_detail": res}, open(f"{OUT}/check_words.json", "w"), indent=1)
dec.close()
print(f"done ({time.time()-t0:.1f}s)")
