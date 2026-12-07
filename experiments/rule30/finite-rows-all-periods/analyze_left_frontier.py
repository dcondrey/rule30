"""Gate the left-only frontier census: controls, the d/delta scaling kill,
and cross-method consistency with the bounded-radius census blocks."""
import json
import sys
from collections import defaultdict

rs = [json.loads(l) for l in open("data/left_frontier_p8_d12.jsonl")]
fail = 0
by = {(r["word"], r["d"]): r for r in rs}

zero_surv = [r["d"] for r in rs if r["word"] == "0" and r["first_empty"] is None]
zero_all = sorted(r["d"] for r in rs if r["word"] == "0")
ones_dead = all(r["first_empty"] is not None for r in rs if r["word"] == "1")
print(f"control constant-zero survives cap at depths {zero_surv == zero_all and zero_all}")
print(f"control all-ones dies at every depth: {ones_dead}")
fail |= zero_surv != zero_all or not ones_dead

nonc = [r for r in rs if r["word"] not in ("0", "1")]
surv = [r for r in nonc if r["first_empty"] is None]
print(f"C_left: nonconstant (rotation, depth) jobs {len(nonc)}, surviving cap: {surv}")

dmax = defaultdict(int)
for r in nonc:
    dmax[r["word"]] = max(dmax[r["word"]], r["d"])
kills, ratios = [], []
for w, d in dmax.items():
    r = by[(w, d)]
    delta = r["ones"] / r["p"]
    bound = 2 * d / delta + 20
    ratios.append(((r["first_empty"]) / (d / delta) if d else 0, w, d, r["first_empty"]))
    if r["first_empty"] is None or r["first_empty"] > bound:
        kills.append((w, d, r["first_empty"], bound))
print(f"scaling kills (first_empty > 2d/delta+20 at max depth): {kills}")
ratios.sort(reverse=True)
print("largest first_empty/(d/delta) at max depth:", ratios[:6])
print("smallest:", ratios[-4:])

# necklace view: max first_empty over rotations, by depth
def necklace(w):
    return min(w[k:] + w[:k] for k in range(len(w)))
neck = defaultdict(dict)
for r in nonc:
    n = necklace(r["word"])
    cur = neck[n].get(r["d"])
    fe = r["first_empty"]
    neck[n][r["d"]] = fe if cur is None else max(cur, fe)
print("\nnecklace  ones/p  max-over-rotations first_empty at d=0,4,8,12[,16,20]")
for n in sorted(neck, key=lambda s: (len(s), s)):
    if len(n) > 4 and len(n) != 8:
        continue
    ds = [0, 4, 8, 12, 16, 20]
    print(f"{n:9s} {n.count('1')}/{len(n)}  ", [neck[n].get(d) for d in ds if d in neck[n]])

# cross-method consistency with census blocks (bit t of block = c_t)
viol, checked, slack = [], 0, []
for W in (4, 6, 8, 10, 12):
    try:
        lines = open(f"data/blocks_w{W}.txt").read().split("\n")
    except FileNotFoundError:
        continue
    for line in lines:
        if not line:
            continue
        p, v, a = map(int, line.split())
        if a < 0 or p > 8:
            continue
        w = "".join(str(v >> t & 1) for t in range(p))
        if w in ("0", "1") or (w, W) not in by:
            continue  # constant or non-primitive block
        fe = by[(w, W)]["first_empty"]
        checked += 1
        slack.append(fe - (a + p))
        if fe < a + p:
            viol.append((W, w, a, fe))
print(f"\ncross-method: {checked} (word, W) pairs, violations of first_empty >= a+p: {viol}")
print(f"slack first_empty-(a+p): min {min(slack)} max {max(slack)}")
fail |= bool(viol) or checked == 0
sys.exit(1 if fail else 0)
