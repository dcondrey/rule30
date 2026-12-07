"""Rule 90 and Rule 210 controls for the sustain time, same words, widths and encoder.

Phase 0 of 0001, 0011 and 0111, W = 0, 4, ..., 40, Tcap 3000, two minutes per width.
Writes generated/controls_rules_90_210.json.
"""
from __future__ import annotations
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sustain_sat import solve_T  # noqa: E402

out = []
for rule in (90, 210):
    for word in ("0001", "0011", "0111"):
        for W in range(0, 41, 4):
            r = solve_T(rule, word, 0, W, -1, 3000, time.time() + 120)
            out.append(r)
            print(rule, word, "W", W, "T", r["T"], "K", r["T"] - W, r["status"], flush=True)
            if r["status"] != "exact":
                break
json.dump(out, open(os.path.join(HERE, "generated", "controls_rules_90_210.json"), "w"), indent=1)
