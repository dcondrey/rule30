"""(L-order) beyond the document's range: K uniformly random hard-core words (no 11 factor) of length n,
both c, seed fixed.  Reports every (W, c) on which any of the six greedy orders falls below the maximum
matching, with the size/oldest order singled out (the document claims it never falls below on n <= 14, 18).
usage: check_order_sample.py n K seed.  Exit 1 iff size/oldest falls below the maximum on some sampled word."""
import random
import sys
from ref_core import analyse, ORDERS, s

n, K, seed = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rng = random.Random(seed)

# uniform sampling of words without 11: count[k][last] = number of completions of length k after a symbol 'last'
cnt = [[0, 0, 0] for _ in range(n + 1)]   # index: 0 = start, 1 = last was 1, 2 = last was 2
for last in range(3):
    cnt[0][last] = 1
for k in range(1, n + 1):
    for last in range(3):
        cnt[k][last] = (cnt[k - 1][1] if last != 1 else 0) + cnt[k - 1][2]


def sample():
    w = []
    last = 0
    for k in range(n, 0, -1):
        w1 = cnt[k - 1][1] if last != 1 else 0
        w2 = cnt[k - 1][2]
        x = 1 if rng.random() * (w1 + w2) < w1 else 2
        w.append(x)
        last = x
    return tuple(w)


words = set()
while len(words) < K:
    words.add(sample())
words = sorted(words)
stat = {c: dict(words=0, sat=0, fresh=0, kill=0, nested=0, below={o: 0 for o in ORDERS}, minslack=99) for c in (2, 3)}
bad = []
for W in words:
    for c in (2, 3):
        a = analyse(W, c)
        if a is None:
            continue
        t = stat[c]
        t["words"] += 1
        sat = a["m"] >= a["r"]
        t["sat"] += sat
        t["minslack"] = min(t["minslack"], a["m"] - a["r"])
        if a["fresh"] is not None:
            t["fresh"] += 1
            t["kill"] += sat
        if a["nested"] is not None:
            t["nested"] += 1
        for o, v in a["greedy"].items():
            if v < a["m"]:
                t["below"][o] += 1
                print(f"below-max {o[0]}/{o[1]}: W={s(W)} c={c} run={a['r']} forced={s(a['Q'])} matching={a['m']} greedy={v}")
                if o == ("size", "oldest"):
                    bad.append((s(W), c, a["r"], a["m"], v))
                    for j, Dj in enumerate(a["D"]):
                        print(f"      step {j}: D_j={Dj} 2pos={a['adj'][j]}")
print(f"n={n}: {len(words)} distinct random hard-core words (seed {seed}; total hard-core words {cnt[n][0]})")
for c in (2, 3):
    t = stat[c]
    print(f"  c={c}: words(run>=1) {t['words']} sat {t['sat']} fresh-fails {t['fresh']} kill {t['kill']} nested-fails {t['nested']} min(m-r) {t['minslack']}; "
          + "below-max " + ", ".join(f"{so}/{pk} {v}" for (so, pk), v in t["below"].items()))
print("RESULT:", "size/oldest never below the maximum matching" if not bad else f"size/oldest BELOW MAX on {bad}")
sys.exit(1 if bad else 0)
