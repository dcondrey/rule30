"""Collect the closed tail words of tails.jsonl, confirmed by recheck.jsonl, drop those the catalog already excludes
(the predicate of ../two-sided-pin-sieve/common.py: catalog_exclusion), and write new-necklaces.json.

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project python -B summarize.py
"""
import collections, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "two-sided-pin-sieve"))
from common import catalog_exclusion, canonical

rows = [json.loads(l) for l in open(HERE / "tails.jsonl")]
chk = {json.loads(l)["w"]: json.loads(l) for l in open(HERE / "recheck.jsonl")}
closed = [r for r in rows if r["closed"]]
assert all(chk[r["w"]]["ok"] and all(x[4] for x in chk[r["w"]]["res"]) for r in closed)
new, covered = {}, {}
for r in closed:
    c = canonical(r["w"])
    src = catalog_exclusion(c)
    if src:
        covered[c] = src
    else:
        new.setdefault(c, {"tail": r["v"], "L": r["L"], "word": r["w"], "certificates": r["res"]})
fam = collections.defaultdict(list)
for c, d in new.items():
    fam[d["tail"]].append(d["L"])
out = {"tested": len(rows), "closed": len(closed), "already_catalog_excluded": len(covered),
       "new_necklaces": len(new),
       "by_period": dict(sorted(collections.Counter(len(c) for c in new).items())),
       "families": {v: sorted(Ls) for v, Ls in sorted(fam.items())},
       "necklaces": new}
(HERE / "new-necklaces.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps({k: out[k] for k in ("tested", "closed", "already_catalog_excluded", "new_necklaces", "by_period")}))
