"""Period-two sustain overhang of Rule 120 (f = l XOR (c AND r)) by SAT, one phase, widths ascending to Wmax.

The closest control in the left-permutive family (PERIOD2_DECISION.md addendum 3): K(W) stayed in [0, 6] to
W = 24 with no trend, against Rule 30's drift. Pre-registered readings, fixed before the run: K bounded (a plateau
or a periodic pattern in W across 25..60, as rules 90 and 210 show with period six) or drifting (new record values
appearing across the range). T_01(W, f) >= W holds for every left-permutive rule (unique left completion), so the
ascent starts at the previous width's T, as period2_sustain.py does for Rule 30. Each result is appended to
logs/rule120_sustain_f{phase}.json as soon as it exists (resumable); a budget result records the last SAT depth as
a lower bound only. Usage: rule120_sustain.py phase Wmax Kcap seconds_per_width"""
import sys, os, time, json
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "finite-row-sustain")))
from sustain_sat import solve_T
phase, Wmax, Kcap, budget = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
RULE = 120
HERE = os.path.dirname(os.path.abspath(__file__))
state_path = os.path.join(HERE, "logs", f"rule120_sustain_f{phase}.json")
state = json.load(open(state_path)) if os.path.exists(state_path) else {"rule": RULE, "phase": phase, "results": []}
done = {r["W"]: r for r in state["results"]}
W = 0
T_lo = -1
while W in done and done[W]["status"] == "exact":
    T_lo = done[W]["T"]; W += 1
while W <= Wmax:
    r = solve_T(RULE, "01", phase, W, max(T_lo, W), W + Kcap, time.time() + budget)
    state["results"] = [x for x in state["results"] if x["W"] != W] + [r]
    json.dump(state, open(state_path, "w"), indent=1)
    print(f"rule {RULE} f{phase} W={W} T={r['T']} K={r['T'] - W} status={r['status']} {r['seconds']}s", flush=True)
    if r["status"] != "exact":
        break
    T_lo = r["T"]; W += 1
