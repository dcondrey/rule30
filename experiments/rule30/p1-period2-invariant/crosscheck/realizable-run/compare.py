"""Diff: lens logs vs own census (every field incl. N_k and killer top-8), doc table vs lens logs,
and the statistics behind the Reading (null tracking, E/LANG fractions, slope, exact-h null)."""
import json
import math
import re
import statistics

P1 = "experiments/rule30/p1-period2-invariant"
S = "experiments/rule30/p1-period2-invariant/crosscheck/realizable-run"

LENS_RE = re.compile(r"n=(\d+) \|L_n\|=\s*(\d+) h=([\d.]+) null_lang=\s*([\d.]+) null_joint=\s*([\d.]+) \| LANG-only deepest=\s*(\d+) \(([\d.]+) n\) full\(n\+2\)=\s*(\d+) \| E-only deepest c2=\s*(\d+) c3=\s*(\d+) \| joint deepest c2=\s*(\d+) c3=\s*(\d+) need=(\d+)")
MINE_RE = re.compile(r"n=(\d+) \|L_n\|=(\d+) h=([\d.]+) null_lang=([\d.]+) null_joint=([\d.]+) \| LANG deepest=(\d+) \(([\d.]+) n\) full\(n\+2\)=(\d+) \| E c2=(\d+) c3=(\d+) \| joint c2=(\d+) c3=(\d+) need=(\d+)")
FIELDS = ["n", "L", "h", "null_lang", "null_joint", "lang", "lang_frac", "full", "E2", "E3", "J2", "J3", "need"]


def parse(path, rx, nk_tag, kill_tag):
    rows = {}
    cur = None
    for line in open(path):
        m = rx.search(line)
        if m:
            vals = [float(x) if "." in x else int(x) for x in m.groups()]
            cur = dict(zip(FIELDS, vals))
            rows[cur["n"]] = cur
        elif cur is not None and line.strip().startswith(nk_tag):
            cur["N_k"] = [int(p.split(":")[1]) for p in line.split(":", 1)[1].split()]
        elif cur is not None and line.strip().startswith(kill_tag):
            cur["kill"] = [p.strip() for p in line.split(":", 1)[1].split(",")]
    return rows


lens = parse(f"{P1}/uc/r1-hardcore/hf_lang_survival_Rexact30_n13-40.log", LENS_RE, "LANG-only N_k", "killing factor")
lens.update(parse(f"{P1}/uc/r1-hardcore/hf_lang_survival_R13_n41-46.log", LENS_RE, "LANG-only N_k", "killing factor"))
mine = parse(f"{S}/census_Rexact30.log", MINE_RE, "N_k", "killers")
mine.update(parse(f"{S}/census_R13.log", MINE_RE, "N_k", "killers"))
print(f"lens rows: {sorted(lens)}\nmine rows: {sorted(mine)}")
diffs = []
for n in sorted(lens):
    if n not in mine:
        diffs.append((n, "missing in mine"))
        continue
    for f in FIELDS + ["N_k", "kill"]:
        if lens[n].get(f) != mine[n].get(f):
            diffs.append((n, f, lens[n].get(f), mine[n].get(f)))
print("lens vs mine field differences:", diffs if diffs else "NONE (all fields, N_k and killer top-8 identical)")

# doc table (transcribed from RESULTS-REALIZABLE-RUN.md section 3)
DOC = {13: (156, 0.39, 3.2, 8, 5, 5, 3, 3, 15), 16: (316, 0.33, 3.2, 10, 5, 9, 3, 3, 18), 20: (721, 0.28, 3.2, 11, 10, 6, 4, 4, 22),
       24: (1493, 0.25, 3.4, 13, 10, 9, 4, 5, 26), 28: (2904, 0.23, 3.6, 11, 8, 12, 5, 5, 30), 30: (3908, 0.21, 3.5, 13, 10, 12, 5, 5, 32),
       34: (7174, 0.22, 4.2, 20, 12, 14, 6, 5, 36), 38: (13309, 0.23, 4.8, 14, 10, 12, 7, 5, 40), 40: (18139, 0.22, 5.0, 14, 12, 11, 6, 7, 42),
       42: (147494, 0.33, 8.4, 24, 13, 13, 10, 9, 44), 46: (372145, 0.33, 9.2, 28, 16, 18, 8, 10, 48)}
cell_diffs = []
for n, (L, h, null, lang, E2, E3, J2, J3, need) in DOC.items():
    r = lens[n]
    got = (r["L"], round(r["h"], 2), r["null_joint"], r["lang"], r["E2"], r["E3"], r["J2"], r["J3"], r["need"])
    if got != (L, h, null, lang, E2, E3, J2, J3, need):
        cell_diffs.append((n, "doc", (L, h, null, lang, E2, E3, J2, J3, need), "log", got))
print("doc table vs lens log:", cell_diffs if cell_diffs else "all 11 rows x 9 cells agree (h rounded to 2 dp)")
print("h rounding note: n=38 log h=%.3f doc 0.23; n=40 log h=%.3f doc 0.22; n=34 log h=%.3f doc 0.22" % (lens[38]["h"], lens[40]["h"], lens[34]["h"]))

jmax = {n: max(lens[n]["J2"], lens[n]["J3"]) for n in lens}
for lo, hi in ((13, 30), (31, 40), (41, 46)):
    vals = [v for n in range(lo, hi + 1) for v in (lens[n]["J2"], lens[n]["J3"])]
    print(f"joint range n={lo}..{hi}: {min(vals)}..{max(vals)}")
att = [(n, c) for n in range(13, 31) for c in (2, 3) if lens[n][f"J{c}"] == 6]
print("joint == 6 attained at (n<=30):", att)
print("full(n+2) zero at every n:", all(lens[n]["full"] == 0 for n in lens))
print("E-only /n over 13..40: c2 mean=%.3f range %.2f..%.2f; c3 mean=%.3f range %.2f..%.2f" % (
    statistics.mean(lens[n]["E2"] / n for n in range(13, 41)), min(lens[n]["E2"] / n for n in range(13, 41)), max(lens[n]["E2"] / n for n in range(13, 41)),
    statistics.mean(lens[n]["E3"] / n for n in range(13, 41)), min(lens[n]["E3"] / n for n in range(13, 41)), max(lens[n]["E3"] / n for n in range(13, 41))))
print("E-only /n over 31..40 (both c): mean=%.3f" % statistics.mean(lens[n][f"E{c}"] / n for n in range(31, 41) for c in (2, 3)))
print("LANG-only /n over 13..40: mean=%.3f range %.2f..%.2f; over 31..40 mean=%.3f" % (
    statistics.mean(lens[n]["lang"] / n for n in range(13, 41)), min(lens[n]["lang"] / n for n in range(13, 41)), max(lens[n]["lang"] / n for n in range(13, 41)),
    statistics.mean(lens[n]["lang"] / n for n in range(31, 41))))


def ols(xs, ys):
    mx, my = statistics.mean(xs), statistics.mean(ys)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return b, my - b * mx


ns = list(range(13, 41))
print("joint (max over c) vs null on Rexact30 rows:")
for n in ns:
    print(f"  n={n} null={lens[n]['null_joint']:.1f} joint c2/c3={lens[n]['J2']}/{lens[n]['J3']} max/null={jmax[n]/lens[n]['null_joint']:.2f}")
ratios = [jmax[n] / lens[n]["null_joint"] for n in ns]
print("max-joint/null: range %.2f..%.2f, mean 13..20 %.2f, mean 31..40 %.2f" % (min(ratios), max(ratios), statistics.mean(ratios[:8]), statistics.mean(ratios[18:])))
r = statistics.correlation([lens[n]["null_joint"] for n in ns], [jmax[n] for n in ns])
print("Pearson r(null, max joint) over 13..40: %.3f; r(n, max joint): %.3f" % (r, statistics.correlation(ns, [jmax[n] for n in ns])))
bj, aj = ols(ns, [jmax[n] for n in ns])
bn, an = ols(ns, [lens[n]["null_joint"] for n in ns])
bj2, _ = ols(ns, [lens[n]["J2"] for n in ns])
bj3, _ = ols(ns, [lens[n]["J3"] for n in ns])
print("OLS slope vs n on 13..40: max joint %.3f (c2 %.3f, c3 %.3f), null %.3f; h/(2-h) at h=0.22: %.3f; joint residual sd %.2f" % (
    bj, bj2, bj3, bn, 0.22 / 1.78, statistics.pstdev([jmax[n] - (aj + bj * n) for n in ns])))
print("null 13..40 spans %.1f..%.1f while max joint spans %d..%d" % (min(lens[n]["null_joint"] for n in ns), max(lens[n]["null_joint"] for n in ns), min(jmax[n] for n in ns), max(jmax[n] for n in ns)))

# exact-language ratios (from own SAT enumeration if present, else the lens's r_exact_sat log)
try:
    ex = json.load(open(f"{S}/exact_lang.json"))
    ratios_ex = {int(k): v for k, v in ex["ratios"].items()}
    src = f"own exact_lang.json (reached m={ex['reached']})"
except FileNotFoundError:
    ratios_ex = {}
    src = "none"
log_ratio = {}
log_count = {}
for line in open(f"{P1}/uc/r1-hardcore/r_exact_sat_m1-50.log"):
    m = re.match(r"^\s*(\d+)\s+(\d+)\s+([\d.]+|nan)\s+(\d+)", line)
    if m:
        log_ratio[int(m.group(1))] = float(m.group(3)) if m.group(3) != "nan" else None
        log_count[int(m.group(1))] = int(m.group(2))
print("exact ratios source:", src)
print("log ratios m=2,13,20,30,41:", [log_ratio.get(m) for m in (2, 13, 20, 30, 41)], "|R_41| log:", log_count.get(41))
inc = [(m, log_ratio[m], log_ratio[m + 1]) for m in range(2, 41) if log_ratio.get(m + 1) and log_ratio[m + 1] > log_ratio[m]]
print("log ratio increases m->m+1 (3 dp):", inc)
print("exact h(m)=log2(ratio) and exact-h null vs lens null and max joint, n=31..40:")
for n in range(31, 41):
    hx = math.log2(log_ratio[n])
    print(f"  n={n} h_lens={lens[n]['h']:.3f} h_exact={hx:.3f} null_lens={lens[n]['null_joint']:.1f} null_exact={hx*n/(2-hx):.1f} max_joint={jmax[n]} |L_n|={lens[n]['L']} |R_n|={log_count[n]}")
print("h at n=13 (lens/exact): %.3f/%.3f; h exact at 41: %.3f; lens h at 40: %.3f; R13 h at 41: %.3f" % (
    lens[13]["h"], math.log2(log_ratio[13]), math.log2(log_ratio[41]), lens[40]["h"], lens[41]["h"]))
# narrow D vs joint at 35..38, and need
for n in range(35, 39):
    print(f"  n={n}: joint {lens[n]['J2']}/{lens[n]['J3']} vs narrow D 13..16 vs need {n+2}: ratio need/joint = {(n+2)/jmax[n]:.1f}")
# kill statement: 0.5 n
print("max joint / (0.5 n) over 13..46:", max(jmax[n] / (0.5 * n) for n in lens), "at n=", max(lens, key=lambda n: jmax[n] / (0.5 * n)))
