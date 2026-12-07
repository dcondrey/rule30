"""Cumulative (width <= r) tables from census.c JSON outputs.

Usage: uv run --offline --no-project python summarize.py OUT.json CENSUS.out [CENSUS.out ...]
Each census output's last line is its JSON summary (by seed bit length). Rows are cumulated over bit length
<= r; maxima keep the witnessing seed. UNRESOLVED lines are counted (first 50 kept); per-seed data is in the census CSV files.
"""
import sys, json

res = {}
for fn in sys.argv[2:]:
    lines = open(fn).read().strip().split("\n")
    d = json.loads(lines[-1])
    unres = [l for l in lines if l.startswith("UNRESOLVED")]
    rows = []; cum = None
    for b in d["by_bitlength"]:
        if cum is None:
            cum = {k: 0 for k in ("seeds", "proved", "observed", "unresolved", "infinite_slips")}
            cum.update({k: [-1, None] for k in ("max_entry_block", "A_max_entry_block", "proved_max_preperiod",
                                                  "proved_max_triggers", "proved_max_slips", "observed_max_preperiod",
                                                  "observed_max_triggers", "observed_max_slips")})
            cum["A_never_entered"] = 0; cum["words"] = {}
        for k in ("seeds", "proved", "observed", "unresolved", "infinite_slips", "A_never_entered"):
            cum[k] += b.get(k, 0)
        for k in ("max_entry_block", "A_max_entry_block", "proved_max_preperiod", "proved_max_triggers",
                  "proved_max_slips", "observed_max_preperiod", "observed_max_triggers", "observed_max_slips"):
            if k in b and b[k][0] > cum[k][0]:
                cum[k] = list(b[k])
        for wd, c in b["words"].items():
            cum["words"][wd] = cum["words"].get(wd, 0) + c
        rows.append(dict(width=b["bitlength"], **json.loads(json.dumps(cum))))
    res[fn] = dict(params={k: d[k] for k in d if k != "by_bitlength"}, cumulative=rows, unresolved_count=len(unres),
                   unresolved_lines_first_50=unres[:50])
    print(fn, d["word"])
    for r in rows:
        if r["width"] % 2 == 0 or r["width"] == rows[-1]["width"]:
            print(f"  r<={r['width']:2d} seeds={r['seeds']} P={r['proved']} O={r['observed']} U={r['unresolved']} "
                  f"entryD={r['max_entry_block']} A_never={r['A_never_entered']} A_entry={r['A_max_entry_block']} "
                  f"B_trig(P)={r['proved_max_triggers']} pre(P)={r['proved_max_preperiod']} slips(P)={r['proved_max_slips']} "
                  f"B_trig(O)={r['observed_max_triggers']} words={r['words']}")
json.dump(res, open(sys.argv[1], "w"), indent=1)
