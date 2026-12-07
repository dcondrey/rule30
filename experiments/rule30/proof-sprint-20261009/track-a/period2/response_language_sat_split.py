"""Exact prefix language P_n by SAT extension, split by subtree across processes, with a merge (addendum 4, task 1).

The single-process run of response_language_sat.py spends a time per level that grows by about 1.25 per level
(calls by 1.11, cost per call by 1.13: logs/response_language_sat_n64.log, levels 49 to 54), so a run to n = 64
needs about 15 h against its budget and a run to n = 80 some weeks. The language is prefix-closed, and a model
found for a word marks only extensions of that word as realised, so the extension from an exact base level b to
nmax splits into independent subtrees: worker i of k takes the words of P_b (from the base JSON, exact) whose index
in sorted order is i mod k, extends them level by level to nmax in its own CaDiCaL triangle (the same clauses,
assumptions, skip rule for 11 and realised-branch marking as response_language_sat.py), and writes
logs/response_language_sat_n{nmax}[_f{F}]_part{i}of{k}.json. The merge unions the parts level by level, checks
that the parts are disjoint, that each level is prefix-closed, that every word of a level extends into the next
(every realisable prefix is the prefix of an infinite response), and that the counts agree with every level the
single-process log reached; recomputes the minimal forbidden words of the new levels over the union; and writes
logs/response_language_sat_n{nmax}[_f{F}].json in the format of the single-process run (nmax, stats, calls,
minimal_forbidden, P), which prefix_overhang.py and response_language_analysis.py read unchanged. In the merged
stats the seconds of a new level are the sum over the workers (machine time, not wall time) added to the base
run's total.
For another left-permutive rule with a pin (response_language_rule.py) append rule=<number>: the response parity R
follows from the rule, the triangle has width 2 nmax - 1 + R, no forbidden-word skip is used, and the files are named
response_language_sat_r{rule}_n{nmax}_f{F}[_part{i}of{k}].json.
Usage: response_language_sat_split.py worker nmax base i k [phase] [rule=30]
       response_language_sat_split.py merge nmax base k [phase] [rule=30]"""
import sys, os, json, time, math, re, gzip
from pysat.solvers import Cadical153
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "finite-row-sustain")))
from sustain_sat import truth_table

argv = [a for a in sys.argv[1:] if not a.startswith("rule=")]
RULE = int([a[5:] for a in sys.argv[1:] if a.startswith("rule=")][0]) if any(a.startswith("rule=") for a in sys.argv[1:]) else 30
mode = argv[0]
nmax, base = int(argv[1]), int(argv[2])
if mode == "worker":
    part, k = int(argv[3]), int(argv[4]); F = int(argv[5]) if len(argv) > 5 else 0
elif mode == "merge":
    k = int(argv[3]); F = int(argv[4]) if len(argv) > 4 else 0
else:
    raise SystemExit(__doc__)
assert 1 <= base < nmax
tt = truth_table(RULE)
assert all(tt[(1, c, r)] != tt[(0, c, r)] for c in (0, 1) for r in (0, 1)), "rule is not left-permutive"
_g = {(c, r): tt[(0, c, r)] for c in (0, 1) for r in (0, 1)}
_nc = [c for c in (0, 1) if _g[(c, 0)] != _g[(c, 1)]]; assert len(_nc) == 1, "no pin structure"
R = (_nc[0] + F) % 2                       # response parity: h(s) = x_1(2s + R); R = F for rule 30
SKIP11 = (RULE == 30)                      # h(s) = 1 forces h(s+1) = 0 for rule 30 only (addendum 2)
if RULE == 30:
    TAG = f"n{nmax}" if F == 0 else f"n{nmax}_f{F}"; BTAG = f"n{base}" if F == 0 else f"n{base}_f{F}"
else:
    TAG = f"r{RULE}_n{nmax}_f{F}"; BTAG = f"r{RULE}_n{base}_f{F}"
LOGS = os.path.join(HERE, "logs")

def load_language(path):
    """The language file, or its gzip twin when only that is present (the .json.gz is what the repository keeps)."""
    if os.path.exists(path): return json.load(open(path))
    return json.load(gzip.open(path + ".gz", "rt"))

def words(lst):
    return [tuple(int(c) for c in w) for w in lst]

def text(w):
    return "".join(map(str, w))

base_json = load_language(os.path.join(LOGS, f"response_language_sat_{BTAG}.json"))
assert base_json["nmax"] >= base
Pb = sorted(words(base_json["P"][str(base)]))

def triangle(nmax, F):
    """One CaDiCaL instance over the self-contained cone triangle, clauses from the rule's truth table."""
    N = 2 * nmax - 1 + R
    var = {}; nv = 0
    for t in range(2 * nmax - 1 + R):
        for i in range(1, N - t + 1):
            nv += 1; var[(t, i)] = nv
    s = Cadical153(); ncl = 0
    def lit(t, i):
        if i == 0: return ("const", (t + F) % 2)
        return var.get((t, i), ("const", 0))
    for t in range(2 * nmax - 2 + R):
        for i in range(1, N - t):
            o = var[(t + 1, i)]
            trip = [lit(t, i - 1), lit(t, i), lit(t, i + 1)]
            for (a, b, d), v in tt.items():
                clause, dead = [], False
                for x, val in zip(trip, (a, b, d)):
                    if isinstance(x, tuple):
                        if x[1] != val: dead = True; break
                        continue
                    clause.append(-x if val else x)
                if dead: continue
                clause.append(o if v else -o)
                s.add_clause(clause); ncl += 1
    for t in range(2 * nmax - 2 + R):
        for i in range(1, N - t):
            assert (t, i + 1) in var, (t, i)
    hvar = [var[(2 * q + R, 1)] for q in range(nmax)]
    return s, hvar, nv, ncl

if mode == "worker":
    mine = [w for j, w in enumerate(Pb) if j % k == part]
    s, hvar, nv, ncl = triangle(nmax, F)
    print(f"worker {part}/{k} rule {RULE} nmax={nmax} base={base} phase={F} R={R}: {len(mine)} of {len(Pb)} base words, triangle {nv} cells, {ncl} clauses", flush=True)
    t0 = time.time()
    P = {base: set(mine)}
    realised = set()
    calls = {"sat": 0, "unsat": 0, "skip11": 0, "model": 0}
    stats = []
    for n in range(base + 1, nmax + 1):
        cur = set()
        for u in P[n - 1]:
            for b in (0, 1):
                w = u + (b,)
                if w in realised:
                    cur.add(w); continue
                if SKIP11 and b == 1 and u[-1] == 1:
                    calls["skip11"] += 1; continue
                if s.solve(assumptions=[hvar[q] if c else -hvar[q] for q, c in enumerate(w)]):
                    calls["sat"] += 1
                    m = set(v for v in s.get_model() if v > 0)
                    full = tuple(1 if hv in m else 0 for hv in hvar)
                    assert full[:n] == w
                    for q in range(n, nmax + 1):
                        realised.add(full[:q])
                    calls["model"] += 1
                    cur.add(w)
                else:
                    calls["unsat"] += 1
        P[n] = cur
        stats.append(dict(n=n, count=len(cur), calls=dict(calls), seconds=round(time.time() - t0, 1)))
        print(f"part {part}/{k} n={n:3d} |P_n part|={len(cur):7d} calls sat/unsat/skip11={calls['sat']}/{calls['unsat']}/{calls['skip11']} {time.time()-t0:.0f}s", flush=True)
    out = dict(nmax=nmax, base=base, part=part, parts=k, phase=F, rule=RULE, response_parity=R, base_words=len(mine), stats=stats, calls=calls,
               P={str(n): [text(w) for w in sorted(P[n])] for n in range(base + 1, nmax + 1)})
    json.dump(out, open(os.path.join(LOGS, f"response_language_sat_{TAG}_part{part}of{k}.json"), "w"))
    print("done", round(time.time() - t0, 1), "s", flush=True)
    sys.exit(0)

# merge
parts = [json.load(open(os.path.join(LOGS, f"response_language_sat_{TAG}_part{i}of{k}.json"))) for i in range(k)]
for i, p in enumerate(parts):
    assert (p["nmax"], p["base"], p["part"], p["parts"], p["phase"]) == (nmax, base, i, k, F), i
assert sum(p["base_words"] for p in parts) == len(Pb)
P = {n: set(words(base_json["P"][str(n)])) for n in range(1, base + 1)}
ok = True
for n in range(base + 1, nmax + 1):
    sets = [set(words(p["P"][str(n)])) for p in parts]
    P[n] = set().union(*sets)
    if sum(len(x) for x in sets) != len(P[n]):
        print(f"FAIL: parts overlap at n={n}"); ok = False
for n in range(2, nmax + 1):
    bad = [w for w in P[n] if w[:-1] not in P[n - 1]]
    if bad: print(f"FAIL: {len(bad)} words of P_{n} have a prefix outside P_{n-1}, e.g. {text(bad[0])}"); ok = False
for n in range(1, nmax):
    dead = [w for w in P[n] if w + (0,) not in P[n + 1] and w + (1,) not in P[n + 1]]
    if dead: print(f"FAIL: {len(dead)} words of P_{n} have no extension in P_{n+1}, e.g. {text(dead[0])}"); ok = False
single = os.path.join(LOGS, f"response_language_sat_{TAG}.log")
checked = []
if os.path.exists(single):
    for line in open(single):
        m = re.match(r"n=\s*(\d+) \|P_n\|=\s*(\d+)", line)
        if m:
            n, c = int(m.group(1)), int(m.group(2))
            if n <= nmax:
                checked.append(n)
                if c != len(P[n]): print(f"FAIL: single-process log has |P_{n}| = {c}, merge has {len(P[n])}"); ok = False
    print(f"single-process log {os.path.basename(single)}: counts compared at n = {min(checked)} .. {max(checked)}, "
          f"{'all agree' if ok else 'DISAGREEMENT'}" if checked else "single-process log holds no level line")
else:
    print("no single-process log to compare against")
assert ok, "merge checks failed"
mf = [(n, w) for n, w in base_json["minimal_forbidden"] if n <= base]
for n in range(base + 1, nmax + 1):
    new = []
    for u in P[n - 1]:
        for b in (0, 1):
            w = u + (b,)
            if w not in P[n] and w[1:] in P[n - 1]:
                new.append(w)
    mf.extend((n, text(w)) for w in sorted(new))
base_stats = [st for st in base_json["stats"] if st["n"] <= base]
calls0 = dict(base_stats[-1]["calls"]); sec0 = base_stats[-1]["seconds"]
stats = list(base_stats)
mfc = {}
for n, w in mf: mfc[n] = mfc.get(n, 0) + 1
for n in range(base + 1, nmax + 1):
    calls = dict(calls0); sec = sec0
    for p in parts:
        st = [x for x in p["stats"] if x["n"] == n][0]
        for key in calls: calls[key] += st["calls"][key]
        sec += st["seconds"]
    rate = math.log2(len(P[n]) / len(P[n - 1]))
    stats.append(dict(n=n, count=len(P[n]), log2_over_n=round(math.log2(len(P[n])) / n, 4), log2_ratio=round(rate, 4),
                      min_forbidden=mfc.get(n, 0), calls=calls, seconds=round(sec, 1)))
    print(f"n={n:3d} |P_n|={len(P[n]):7d} log2|P_n|/n={math.log2(len(P[n]))/n:.4f} log2 ratio={rate:.4f} "
          f"minimal forbidden of length n: {mfc.get(n, 0)} calls sat/unsat/skip11={calls['sat']}/{calls['unsat']}/{calls['skip11']} {sec:.0f}s (machine time, {k} workers)", flush=True)
out = dict(nmax=nmax, rule=RULE, phase=F, response_parity=R, stats=stats, calls=stats[-1]["calls"], minimal_forbidden=mf,
           P={str(n): [text(w) for w in sorted(P[n])] for n in range(1, nmax + 1)},
           split=dict(base=base, parts=k, base_file=f"response_language_sat_{BTAG}.json"))
json.dump(out, open(os.path.join(LOGS, f"response_language_sat_{TAG}.json"), "w"))
print(f"minimal forbidden words of lengths {base + 1} .. {nmax} ({sum(1 for n, w in mf if n > base)}; {len(mf)} in all):")
for n, w in mf:
    if n > base: print(f"  {n:3d} {w}")
print("merged", len(P[nmax]), "words at n =", nmax)
