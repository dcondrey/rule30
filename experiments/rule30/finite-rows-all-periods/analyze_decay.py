"""Exploratory (not pre-registered): survivor decay of the same-orbit
condition.  S_p(k) = #rows with a_p >= k.  The fair-bit model predicts
log2 S_p(k) = 2W+1-k; the finite-prefix lemma makes this exact for
k <= W+1-p.  Reports the deficit D_p(k) = (2W+1-k) - log2 S_p(k)."""
import json
import math
import statistics
import sys

W = int(sys.argv[1]) if len(sys.argv) > 1 else 16
d = json.load(open(f"data/census_w{W}.json"))
rows = d["rows"]
print(f"W={W}, rows={rows}; deficit D_p(k) = (2W+1-k) - log2 S_p(k), over p=1..64")
print("   k   p-count  mean D   min D   max D")
table = {}
for q in d["periods"]:
    p, h = q["p"], q["hist"]
    s = rows
    for k, cnt in enumerate(h):
        if s > 0:
            table.setdefault(k, []).append((2 * W + 1 - k) - math.log2(s))
        s -= cnt
for k in sorted(table):
    v = table[k]
    if k % 2 == 0 or k > 2 * W - 8:
        print(f"{k:4d}  {len(v):7d}  {statistics.mean(v):6.2f}  {min(v):6.2f}  {max(v):6.2f}")
