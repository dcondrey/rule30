"""Cumulative L_v(W) (max over seeds of bit length <= W of the last class time differing from the empty seed),
unsettled count and witness seed, from dw/*.json.  Usage: uv run python dtable.py [pattern]"""
import glob
import json
import sys

pat = sys.argv[1] if len(sys.argv) > 1 else "dw/*.json"
for fn in sorted(glob.glob(pat)):
    try:
        d = json.load(open(fn))
    except json.JSONDecodeError:
        continue
    mv, sv, un, out = -1, 0, 0, []
    for r in d["by_bitlength"]:
        if r["L_empty"] > mv:
            mv, sv = r["L_empty"], r["L_empty_seed"]
        un += r["unsettled"]
        out.append(f"{mv}" + ("*" if un else ""))
    print(f"{d['word']} r{d['residue']} R{d['rule']} H{d['H']}: L_v(W), W=0..{d['WMAX']}: " + " ".join(out)
          + f" | max seed {sv}")
