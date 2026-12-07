"""Merge census_part.py outputs for one width into census_<word>_parts.json (replacing that width); the main run owns census_<word>.json."""
import glob, json, sys
word, W = sys.argv[1], int(sys.argv[2])
files = sorted(glob.glob(f"parts/{word}_W{W}_*.json"))
parts = [p for f in files for p in json.load(open(f))["parts"]]
covered = sorted(tuple(p["lanes"]) for p in parts)
total = (1 << W) // 64
assert covered[0][0] == 0 and covered[-1][1] == total and all(a[1] == b[0] for a, b in zip(covered, covered[1:])), "lane ranges incomplete"
T = json.load(open(files[0]))["T"]
r = dict(word=word, W=W, T=T, seeds=1 << W,
         period_counts={q: sum(p["period_counts"][q] for p in parts) for q in parts[0]["period_counts"]},
         n_unsettled=sum(p["n_unsettled"] for p in parts),
         unsettled=[s for p in parts for s in p["unsettled"]][:50],
         recheck={k: v for p in parts for k, v in p.get("recheck", {}).items()})
b8 = max(parts, key=lambda p: p["max_onset8"]); bE = max(parts, key=lambda p: p["max_onset_empty"])
r.update(max_onset8=b8["max_onset8"], argmax_onset8=b8["argmax_onset8"],
         max_onset_empty=bE["max_onset_empty"], argmax_onset_empty=bE["argmax_onset_empty"],
         seconds=sum(json.load(open(f))["seconds"] for f in files), merged_from=len(files))
path = f"census_{word}_parts.json"
import os
res = json.load(open(path)) if os.path.exists(path) else []
res = [x for x in res if not (x["W"] == W and x["T"] == T)] + [r]
json.dump(res, open(path, "w"), indent=1)
print({k: r[k] for k in ("W", "period_counts", "n_unsettled", "max_onset_empty", "argmax_onset_empty", "max_onset8")})
