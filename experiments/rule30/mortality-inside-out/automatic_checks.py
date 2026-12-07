"""Where are the checks that kill no class? For each drive and width, the kill fraction on classes at each
free-phase check, indexed by t - W; lists every check with classes_before >= 8 and zero kills, and the kill
fraction and dispersion with those checks removed."""
import glob, json
from collections import defaultdict
import numpy as np
rows = []; none = []
for fn in sorted(glob.glob("class_census_*@*.json")):
    key = fn[len("class_census_"):-len(".json")]; data = json.load(open(fn))
    for Wstr, rec in data.items():
        W = int(Wstr)
        for c in rec["checks"]:
            if c["t"] < W - 1: continue
            C = c["classes_before"]; K = C - c["classes_after"]
            rows.append((key, W, c["t"], C, K))
            if C >= 8 and K == 0: none.append((key, W, c["t"], c["t"] - W, C, c["seeds_before"]))
print("# checks with classes_before >= 8 and no class killed: (drive, W, t, t-W, classes, seeds)")
for x in none: print("  ", x)
print("# count of such checks by (drive, t-W):")
cnt = defaultdict(int)
for k, W, t, d, C, S in none: cnt[(k, d)] += 1
for k in sorted(cnt): print("  ", k, cnt[k])
print("# kill fraction by (drive, t-W) over all free checks with C >= 8 (pooled K / pooled C), and number of checks")
agg = defaultdict(lambda: [0, 0, 0])
for key, W, t, C, K in rows:
    if C >= 8: a = agg[(key, t - W)]; a[0] += K; a[1] += C; a[2] += 1
for key in sorted({k for k, _ in agg}):
    line = " ".join(f"{d:+d}:{agg[(key,d)][0]/agg[(key,d)][1]:.2f}({agg[(key,d)][2]})" for (k, d) in sorted(agg) if k == key)
    print(f"  {key}: {line}")
print("# dispersion with the zero-kill checks removed, by C bin")
for lo, hi in [(8, 15), (16, 31), (32, 63), (64, 200)]:
    sel = [(C, K) for key, W, t, C, K in rows if lo <= C <= hi and K > 0]
    if not sel: continue
    C = np.array([c for c, _ in sel], float); K = np.array([k for _, k in sel], float)
    print(f"  C in [{lo},{hi}] without zero-kill checks: n={len(sel)} kill fraction {K.sum()/C.sum():.3f} dispersion {np.mean((K-C/2)**2)/np.mean(C/4):.2f}")
