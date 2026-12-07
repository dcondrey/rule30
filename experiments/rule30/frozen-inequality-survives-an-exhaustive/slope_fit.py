"""Least-squares fit of g(n)=max(M_2,M_3) over reproduced census logs."""
import glob, re, statistics, sys

g = {}
for path in glob.glob("census-n*.log"):
    for line in open(path):
        m = re.match(r"exact n=\s*(\d+) c2=M(\d+) .*c3=M(\d+) ", line)
        if m:
            n, a, b = map(int, m.groups())
            g[n] = max(a, b)

def fit(lo, hi):
    xs = [n for n in range(lo, hi + 1)]
    missing = [n for n in xs if n not in g]
    if missing:
        sys.exit(f"missing lengths {missing}")
    ys = [g[n] for n in xs]
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    icpt = my - slope * mx
    sd = statistics.pstdev([y - (slope * x + icpt) for x, y in zip(xs, ys)])
    print(f"{lo}..{hi}: g = {slope:.3f} n + {icpt:.2f}  resid sd {sd:.2f}")

top = max(g)
fit(7, 29)
fit(18, 29)
if top > 29:
    fit(7, top)
    fit(18, top)
print("slack g(n)-n:", {n: g[n] - n for n in sorted(g) if n >= 7})
