import json, sys, re
from collections import defaultdict
R = []
for l in open("allwords.out"):
    m = re.search(r"rule 30 (\d+) f(\d+) W=(\d+) T=(-?\d+) (\w+)", l)
    if m: R.append(dict(word=m[1], phase=int(m[2]), W=int(m[3]), T=int(m[4]), status=m[5]))
by = defaultdict(dict)  # word -> phase -> {W: (T,status)}
for r in R:
    by[r["word"]].setdefault(r["phase"], {})[r["W"]] = (r["T"], r["status"])
rows = []
for w, ph in by.items():
    Wmax = min(max(d) for d in ph.values()) if len(ph) == len(w) else None
    if Wmax is None or Wmax < 8: continue
    T = {W: max(ph[f][W][0] for f in ph) for W in range(0, Wmax + 1)}
    lo = Wmax // 2
    xs = list(range(lo, Wmax + 1)); ys = [T[x] for x in xs]
    n = len(xs); mx = sum(xs)/n; my = sum(ys)/n
    slope = sum((x-mx)*(y-my) for x, y in zip(xs, ys)) / sum((x-mx)**2 for x in xs)
    nonexact = sum(1 for f in ph for W in ph[f] if ph[f][W][1] != "exact")
    rows.append((w, Wmax, T[Wmax], T[Wmax]-Wmax, slope, max(T[x]-x for x in T), nonexact))
rows.sort(key=lambda r: -r[4])
print("words with all phases reaching a common W:", len(rows), "of", len(by), "started; chains:", len({(r['word'], r['phase']) for r in R}))
print("word  Wmax  T(Wmax)  T-W  slope(upper half)  max(T-W)  nonexact")
for r in rows[:15]: print("%-9s %3d %4d %4d  %.3f  %4d  %d" % r)
print("...")
for r in rows[-5:]: print("%-9s %3d %4d %4d  %.3f  %4d  %d" % r)
print("slope max %.3f min %.3f; max over words of T-W: %d at %s" % (max(r[4] for r in rows), min(r[4] for r in rows), max(r[5] for r in rows), max(rows, key=lambda r: r[5])[0]))
