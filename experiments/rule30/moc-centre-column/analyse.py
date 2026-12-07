"""Compare M(2^k) of the centre column with the i.i.d. null, per PREREGISTRATION.txt."""
import glob, collections, math
def load(path):
    d = {}
    for l in open(path):
        n, m = l.split(); d[int(n)] = int(m)
    return d
null = collections.defaultdict(list)
for pat in ("null20_*.txt", "null24_*.txt", "null27_*.txt"):
    for f in glob.glob("out/" + pat):
        for n, m in load(f).items():
            if n & (n - 1) == 0: null[n].append(m)
data = load("out/centre_2e27.txt"); shuf = load("out/shuf_2e27.txt")
print(" k  N          centre  shuf  null_n  null_mean null_sd  p_centre  p_shuf  2log2N")
low3 = 0; hit = 0
for k in range(8, 28):
    N = 1 << k
    if N not in data: continue
    v = null.get(N, []); n = len(v)
    mean = sum(v) / n if n else float("nan")
    sd = (sum((x - mean) ** 2 for x in v) / (n - 1)) ** .5 if n > 1 else float("nan")
    def p(m):
        if not n: return float("nan")
        lo = sum(x <= m for x in v) / n; hi = sum(x >= m for x in v) / n
        return min(1.0, 2 * min(lo, hi))
    pc, ps = p(data[N]), p(shuf[N]) if N in shuf else float("nan")
    if 9 <= k <= 20 and pc < 0.01: hit += 1
    print(f"{k:2d} {N:10d} {data[N]:6d} {shuf.get(N,-1):5d} {n:6d} {mean:9.2f} {sd:7.2f} {pc:9.4f} {ps:7.4f} {2*math.log2(N):7.1f}")
print("checkpoints k=9..20 with p<0.01:", hit)
for k in range(21, 28):
    N = 1 << k; v = null.get(N, [])
    if v and N in data:
        mean = sum(v) / len(v); sd = (sum((x - mean) ** 2 for x in v) / max(1, len(v) - 1)) ** .5
        print(f"k={k}: centre {data[N]} null min {min(v)} max {max(v)} mean {mean:.2f} sd {sd:.2f} (centre - min)/sd = {(data[N]-min(v))/sd if sd else float('nan'):.2f}")
