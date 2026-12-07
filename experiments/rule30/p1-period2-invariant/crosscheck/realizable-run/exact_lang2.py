"""SAT enumeration of R_m to m=41, split across P processes on subtrees of R_20.
Each SAT model supplies a witness tail (the rest of that seed's outputs), so the child on the
witness bit is free and one call per word decides the other child.
usage: exact_lang2.py g P  (worker) | exact_lang2.py merge P"""
import json
import sys
import time

sys.path.insert(0, "experiments/rule30/p1-period2-invariant/crosscheck/realizable-run")
from rcheck import P1, RDecider  # noqa: E402

S = "experiments/rule30/p1-period2-invariant/crosscheck/realizable-run"
MAXM = 41
SPLIT = 20


def solve_with_tail(dec, u):
    if not dec.member(u):
        return None
    model = dec.solver.get_model()
    return "".join("1" if model[v - 1] > 0 else "0" for v in dec.out[len(u):])


def extend(dec, words, m_from, m_to, levels, rejected):
    """words: dict word -> witness tail (may be ''), all of length m_from."""
    cur = words
    for m in range(m_from + 1, m_to + 1):
        nxt = {}
        rej = []
        for w, tail in cur.items():
            if tail:
                nxt[w + tail[0]] = tail[1:]
                other = "1" if tail[0] == "0" else "0"
                t = solve_with_tail(dec, w + other)
                if t is None:
                    rej.append(w + other)
                else:
                    nxt[w + other] = t
            else:
                for b in "01":
                    t = solve_with_tail(dec, w + b)
                    if t is None:
                        rej.append(w + b)
                    else:
                        nxt[w + b] = t
        levels[m] = sorted(nxt)
        rejected[m] = rej
        cur = nxt
    return cur


if sys.argv[1] == "merge":
    P = int(sys.argv[2])
    levels = {}
    rejected = {}
    for g in range(P):
        d = json.load(open(f"{S}/exact_lang2_part{g}.json"))
        for m, ws in d["levels"].items():
            levels.setdefault(int(m), set()).update(ws)
        for m, ws in d["rejected"].items():
            rejected.setdefault(int(m), set()).update(ws)
    # base levels 1..SPLIT from part 0
    rec = json.load(open(f"{P1}/uc/r1-hardcore/r_exact_language.json"))
    log_counts = {}
    log_ratio = {}
    import re
    for line in open(f"{P1}/uc/r1-hardcore/r_exact_sat_m1-50.log"):
        mm = re.match(r"^\s*(\d+)\s+(\d+)\s+(\S+)\s+(\d+)", line)
        if mm:
            log_counts[int(mm.group(1))] = int(mm.group(2))
            log_ratio[int(mm.group(1))] = mm.group(3)
    counts = []
    ratios = {}
    forb = []
    prev = 1
    ok = True
    for m in range(1, MAXM + 1):
        L = levels[m]
        counts.append(len(L))
        ratios[m] = len(L) / prev
        prev = len(L)
        new_forb = sorted(u for u in rejected.get(m, ()) if u[1:] in levels[m - 1]) if m > 1 else []
        forb += new_forb
        ok &= len(L) == log_counts.get(m)
        print(f"m={m:2d} |R_m|={len(L):6d} ratio={ratios[m]:.3f} log={log_counts.get(m)} log_ratio={log_ratio.get(m)} "
              f"record={rec['counts'][m-1] if m <= 30 else None} new_min_forbidden={len(new_forb)}", flush=True)
    through30 = {f for f in forb if len(f) <= 30}
    print(f"counts equal log through 41: {ok}")
    print(f"minimal forbidden through 30: mine={len(through30)} record={len(rec['forbidden'])} equal={through30 == set(rec['forbidden'])}")
    print(f"minimal forbidden through 41: {len(forb)}")
    import math
    inc = [(m, round(ratios[m], 4), round(ratios[m + 1], 4)) for m in range(2, MAXM) if ratios[m + 1] > ratios[m]]
    print("ratio increases m->m+1:", inc)
    print("h exact at 13,20,30,31..41:", {m: round(math.log2(ratios[m]), 3) for m in [13, 20, 30] + list(range(31, 42))})
    json.dump({"counts": counts, "ratios": ratios, "forbidden": sorted(forb, key=lambda f: (len(f), f)), "reached": MAXM,
               "R41_words": sorted(levels[41])}, open(f"{S}/exact_lang.json", "w"))
    print("wrote exact_lang.json")
    sys.exit(0)

g, P = int(sys.argv[1]), int(sys.argv[2])
t0 = time.time()
dec = RDecider(MAXM)
levels = {0: [""]}
rejected = {}
base = extend(dec, {"": ""}, 0, SPLIT, levels, rejected)
print(f"part {g}/{P}: R_{SPLIT} = {len(base)} words, calls={dec.calls} ({time.time()-t0:.0f}s)", flush=True)
mine = {w: base[w] for i, w in enumerate(sorted(base)) if i % P == g}
lv = {}
rj = {}
extend(dec, mine, SPLIT, MAXM, lv, rj)
for m in range(SPLIT + 1, MAXM + 1):
    print(f"part {g}: m={m} words={len(lv[m])} calls={dec.calls} ({time.time()-t0:.0f}s)", flush=True)
out = {"levels": {m: levels[m] for m in range(1, SPLIT + 1)} if g == 0 else {}, "rejected": {m: rejected[m] for m in range(1, SPLIT + 1)} if g == 0 else {}}
out["levels"].update({m: lv[m] for m in lv})
out["rejected"].update({m: rj[m] for m in rj})
json.dump(out, open(f"{S}/exact_lang2_part{g}.json", "w"))
dec.close()
print(f"part {g} done calls={dec.calls} ({time.time()-t0:.0f}s)")
