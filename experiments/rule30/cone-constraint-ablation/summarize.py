"""Print cumulative (width <= W) maxima from enum_width JSON lines.  Usage: summarize.py FILE.jsonl"""
import json
import sys

for line in open(sys.argv[1]):
    d = json.loads(line)
    print(f"# {d['word']} r{d['residue']} rule {d['rule']} H {d['H']} empty tail {d['empty_tail'][-24:]}")
    mv = ms = -1; sv = None
    un = c0 = c1 = per = 0
    for r in d["by_bitlength"]:
        if r["L_empty"] > mv:
            mv, sv = r["L_empty"], r["L_empty_seed"]
        if r["L_settle"] > ms:
            ms = r["L_settle"]
        un += r["unsettled"]; c0 += r["const0"]; c1 += r["const1"]; per += r["periodic"]
        print(f"W={r['w']:2d} L_v={mv:5d} (seed {sv}) L_settle={ms:5d} unsettled={un} const0={c0} const1={c1} periodic={per}")
