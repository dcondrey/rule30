"""Replay every cex_*.json: evaluate its replay expression and, for generic ranks, recompute both rank values."""
import glob
import json
import adv_generic_ranks as gr
from adv_returns import first_return

ok = True
for f in sorted(glob.glob("cex_*.json")):
    d = json.load(open(f))
    ns = {}
    stmt, _, expr = d["replay"].rpartition("; ")
    exec(stmt, ns)
    r = eval(expr, ns)
    extra = ""
    if f.startswith("cex_generic_"):
        R = getattr(gr, d["rank"])
        a, b = R(d["h"]), R(d["h_next"])
        same = (list(a) if isinstance(a, tuple) else a) == d["rank_h"] and (list(b) if isinstance(b, tuple) else b) == d["rank_h_next"]
        extra = " ranks_match=%s" % same
        r = r and same
    ok &= bool(r)
    print(f, bool(r), extra)
print("ALL_REPLAY_OK", ok)
