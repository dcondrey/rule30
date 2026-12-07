"""Re-test the empty seed of every 'empty-unsettled' residue of a screen file at horizon H with periods q <= Q
(class steps), and an independent plain-list check at a shorter horizon for the first N residues.
Usage: uv run python empty_check.py screen.jsonl H Q N out.jsonl"""
import json
import subprocess
import sys
from pathlib import Path

from sim import x1_trace

HERE = Path(__file__).resolve().parent
src, H, Q, N, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
rows = [json.loads(l) for l in open(HERE / src) if json.loads(l)["class"] == "empty-unsettled"]
still = 0
with open(HERE / out, "w") as fh:
    for i, r in enumerate(rows):
        d = json.loads(subprocess.run([str(HERE / "enum_width"), r["word"], str(r["residue"]), "0", str(H), "30", str(Q)],
                                      capture_output=True, text=True, check=True, timeout=600).stdout)
        uns = d["by_bitlength"][0]["unsettled"] > 0
        still += uns
        b = d["by_bitlength"][0]
        rec = {"word": r["word"], "residue": r["residue"], "H": H, "Q": Q, "empty_unsettled": uns,
               "empty_const": b["const0"] + b["const1"] > 0, "empty_periodic_nonconst": b["periodic"] > 0, "L_settle": b["L_settle"]}
        if i < N:  # independent: plain-list trace, second half has no period q <= 64 in class steps
            p = len(r["word"])
            tr = x1_trace(r["word"], [], 2000)[r["residue"]::p]
            h = len(tr) // 2
            per = next((q for q in range(1, 65) if all(tr[j] == tr[j + q] for j in range(h, len(tr) - q))), None)
            rec["plain_list_H2000_period"] = per
        fh.write(json.dumps(rec) + "\n")
print(len(rows), "re-tested;", still, "still unsettled at H", H, "Q", Q)
