"""One lane range of census_bitsliced.py at one width, for running a width across processes.

usage: census_part.py WORD W LANE_LO LANE_HI T OUT.json
Writes the same per-chunk record as census_bitsliced.analyse (argmax and unsettled ids are
global seed numbers). merge_parts.py combines the parts of a width into census_<word>.json.
"""
import json, sys, time
from census_bitsliced import run, analyse, empty_trace, exact_recheck

word, W, lo, hi, T, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
E = empty_trace(word, T)
parts, t0 = [], time.time()
for a in range(lo, hi, 16384):
    x1 = run(word, W, T, a, min(hi, a + 16384))
    r = analyse(word, W, T, x1, E)
    del x1
    off = a * 64
    r["argmax_onset8"] += off; r["argmax_onset_empty"] += off
    r["unsettled"] = [s + off for s in r["unsettled"]]
    r["recheck"] = {str(s): exact_recheck(word, s, 60000) for s in r["unsettled"][:10]}
    r["lanes"] = [a, min(hi, a + 16384)]
    parts.append(r)
    json.dump(dict(word=word, W=W, T=T, lanes=[lo, hi], seconds=round(time.time() - t0, 1), parts=parts), open(out, "w"))
    print(a, r["max_onset_empty"], r["n_unsettled"], round(time.time() - t0), flush=True)
