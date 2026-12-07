"""Replay each maximising seed of dw/*.json (Rule 30, H 3000 files) on the plain-list simulator: the last class
time at which it differs from the empty seed must equal the census value.  Usage: uv run python replay_max.py"""
import glob
import json

from sim import last_diff

bad = 0
for fn in sorted(glob.glob("dw/*_H3000_R30.json")):
    d = json.load(open(fn))
    for r in d["by_bitlength"]:
        if r["w"] >= 8 and r["L_empty"] >= 0 and r["L_empty"] < 1500:
            got = last_diff(d["word"], d["residue"], [(r["L_empty_seed"] >> j) & 1 for j in range(r["w"])],
                            min(3000, r["L_empty"] + 600))
            ok = got == r["L_empty"]
            bad += not ok
            print(d["word"], d["residue"], "w", r["w"], "seed", r["L_empty_seed"], r["L_empty"], got, "ok" if ok else "MISMATCH")
print("mismatches", bad)
