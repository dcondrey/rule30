"""Exploratory: per-period mean deficit of log2 survivors against the
fair-bit model over k in [W+2, 2W-6] (negative = more survivors)."""
import json
import math
import sys

W = int(sys.argv[1])
d = json.load(open(f"data/census_w{W}.json"))
rows, out = d["rows"], []
for q in d["periods"]:
    p, h, s, D = q["p"], q["hist"], d["rows"], {}
    for k, c in enumerate(h):
        if s > 0:
            D[k] = (2 * W + 1 - k) - math.log2(s)
        s -= c
    ks = [k for k in range(W + 2, 2 * W - 5) if k in D]
    if not ks:
        print(f"p={p}: no survivors past k=W+1 (A={q['A']})")
        continue
    out.append((sum(D[k] for k in ks) / len(ks), p, q["A"]))
out.sort()
print(f"W={W}: (p, mean deficit, A)")
print("most favourable:", [(p, round(m, 2), A) for m, p, A in out[:6]])
print("least favourable:", [(p, round(m, 2), A) for m, p, A in out[-6:]])
print("p=2,3,4:", [(p, round(m, 2), A) for m, p, A in out if p in (2, 3, 4)])
print("median deficit:", round(sorted(m for m, _, _ in out)[len(out) // 2], 2))
