"""H1 screen: every free zero residue of every open word of period <= PMAX (../two-sided-pin-sieve/cones.json),
exhaustive seeds of width <= W at horizon H via enum_width.  Classes:
  empty-unsettled   the empty seed's class trace has no period q <= 64 on its second half
  narrow-late       some seed of width <= W differs from the empty seed at a class time >= H - 200, or is unsettled
  narrow-agree      every seed of width <= W agrees with the empty seed after L_v < H - 200
Usage: uv run python screen.py PMAX W H RULE out.jsonl"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PMAX, W, H, RULE, OUT = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
cones = json.loads((HERE.parent / "two-sided-pin-sieve" / "cones.json").read_text())["words"]
rows = []
with open(HERE / OUT, "w") as fh:
    for w, r in cones.items():
        p = len(w)
        if p > PMAX:
            continue
        free = [int(k) for k, v in r["residues"][str(p)].items() if v is None]
        for res in free:
            d = json.loads(subprocess.run([str(HERE / "enum_width"), w, str(res), str(W), str(H), str(RULE)],
                                          capture_output=True, text=True, check=True, timeout=600).stdout)
            bl = d["by_bitlength"]
            empty_uns = bl[0]["unsettled"] > 0
            Lv = max(b["L_empty"] for b in bl)
            uns = sum(b["unsettled"] for b in bl)
            first_late = next((b["w"] for b in bl if b["L_empty"] >= H - 200 or b["unsettled"]), None)
            cls = "empty-unsettled" if empty_uns else ("narrow-late" if first_late is not None else "narrow-agree")
            rec = {"word": w, "residue": res, "class": cls, "L_v": Lv, "unsettled": uns, "first_late_width": first_late}
            fh.write(json.dumps(rec) + "\n")
            rows.append(rec)
from collections import Counter
print(Counter(r["class"] for r in rows))
for r in rows:
    if r["class"] != "empty-unsettled":
        print(r)
