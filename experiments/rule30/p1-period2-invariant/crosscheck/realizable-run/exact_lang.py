"""SAT enumeration of R_m by extension, m = 1..41: counts, growth ratios, minimal forbidden
factors (w not in R, w[:-1] in R, w[1:] in R). Compared with r_exact_language.json (237 factors,
counts through 30) and the transcribed count column of r_exact_sat_m1-50.log."""
import json
import math
import re
import sys
import time

sys.path.insert(0, "experiments/rule30/p1-period2-invariant/crosscheck/realizable-run")
from rcheck import P1, RDecider  # noqa: E402

MAXM = int(sys.argv[1]) if len(sys.argv) > 1 else 41
BUDGET_S = 17 * 60
rec = json.load(open(f"{P1}/uc/r1-hardcore/r_exact_language.json"))
rec_forb = set(rec["forbidden"])
rec_counts = rec["counts"]
log_counts = {}
log_ratio = {}
for line in open(f"{P1}/uc/r1-hardcore/r_exact_sat_m1-50.log"):
    m = re.match(r"^\s*(\d+)\s+(\d+)\s+(\S+)\s+(\d+)", line)
    if m:
        log_counts[int(m.group(1))] = int(m.group(2))
        log_ratio[int(m.group(1))] = m.group(3)

t0 = time.time()
dec = RDecider(MAXM)
print(f"decider M={MAXM}: {dec.nv} vars {dec.nclauses} clauses", flush=True)
lang = {""}
prev = 1
mine_forb = []
counts = []
ratios = {}
reached = 0
for m in range(1, MAXM + 1):
    new = set()
    forb = []
    for w in lang:
        for b in "01":
            u = w + b
            if dec.member(u):
                new.add(u)
            elif u[1:] in lang:
                forb.append(u)
    lang = new
    counts.append(len(lang))
    ratio = len(lang) / prev
    ratios[m] = ratio
    prev = len(lang)
    mine_forb += forb
    reached = m
    rc = rec_counts[m - 1] if m <= len(rec_counts) else None
    print(f"m={m:2d} |R_m|={len(lang):6d} ratio={ratio:.3f} h={math.log2(ratio):.3f} new_min_forbidden={','.join(sorted(forb)) or '-'}"
          f" | record_count={rc} log_count={log_counts.get(m)} log_ratio={log_ratio.get(m)} calls={dec.calls} ({time.time()-t0:.0f}s)", flush=True)
    if time.time() - t0 > BUDGET_S:
        print(f"budget stop after m={m}", flush=True)
        break
through30 = {f for f in mine_forb if len(f) <= 30}
print(f"minimal forbidden factors through 30: mine={len(through30)} record={len(rec_forb)} equal={through30 == rec_forb}")
print("mine-not-record:", sorted(through30 - rec_forb)[:10], "record-not-mine:", sorted(rec_forb - through30)[:10])
print(f"counts through min(30,reached) equal record: {counts[:30] == rec_counts[:min(30, reached)]}")
print(f"counts equal log through {reached}: {all(counts[m-1] == log_counts.get(m) for m in range(1, reached+1))}")
mono = [(m, round(ratios[m], 3), round(ratios[m+1], 3)) for m in range(2, reached) if ratios[m + 1] > ratios[m] + 1e-12]
print(f"ratio increases (m -> m+1) from m=2: {mono}")
print(f"h(m)=log2 ratio at 13,20,30,41: {[round(math.log2(ratios[m]),3) for m in (13,20,30,41) if m in ratios]}")
json.dump({"counts": counts, "ratios": ratios, "forbidden": sorted(mine_forb, key=lambda f: (len(f), f)), "reached": reached},
          open("experiments/rule30/p1-period2-invariant/crosscheck/realizable-run/exact_lang.json", "w"), indent=1)
dec.close()
print("done")
