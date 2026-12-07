"""Independent check of the period-two sustain results.

(a) Every SAT witness row in logs/period2_sustain_state*.json is replayed with sustain_sat.simulate_centre
    (exact integers, truth table applied as masks, no CNF): its centre column must equal (t + f) mod 2 for
    t = 0..T. This certifies every lower bound T_01(W, f) >= T independently of the solver.
(b) At every (phase, W) that both the SAT sweep and the enumeration of right halves (logs/extremal_01.json)
    cover, the two maxima must agree. The enumeration is an independent algorithm (left completion of every
    right half), so agreement checks the SAT upper bounds (UNSAT answers) at those widths.
(c) Prints the table K(W, f) = T - W for both phases, with the maximum over phases.
Upper bounds at widths beyond the enumeration rest on CaDiCaL's UNSAT answers alone."""
import json, glob, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "finite-row-sustain")))
from sustain_sat import simulate_centre

sat = {}
for p in sorted(glob.glob(os.path.join(HERE, "logs", "period2_sustain_state*.json"))):
    for r in json.load(open(p))["results"]:
        if r["status"] in ("exact", "budget"):   # a budget result's witness certifies the lower bound T only
            sat[(r["phase"], r["W"])] = r
replayed = 0
for (f, W), r in sorted(sat.items()):
    row = r["witness"]
    assert len(row) == 2 * W + 1, (f, W, len(row))
    bits = sum(int(ch) << i for i, ch in enumerate(row))   # ch i is cell x = i - W
    col = simulate_centre(30, bits, W, r["T"])
    target = [(t + f) % 2 for t in range(r["T"] + 1)]
    if col != target:
        raise SystemExit(f"WITNESS REPLAY FAILED f{f} W={W} T={r['T']}")
    replayed += 1
nb = sum(1 for r in sat.values() if r["status"] == "budget")
print(f"(a) {replayed} SAT witness rows replayed by exact simulation: every one holds the column through its T"
      f" ({nb} of them from budget-limited runs, where T is a lower bound only)")
agree = 0
p = os.path.join(HERE, "logs", "extremal_01.json")
if os.path.exists(p):
    for e in json.load(open(p))["results"]:
        k = (e["phase"], e["W"])
        if k in sat and not e["capped"]:
            if sat[k]["T"] != e["T"]:
                raise SystemExit(f"SAT/ENUMERATION DISAGREE at f{k[0]} W={k[1]}: sat T={sat[k]['T']} enum T={e['T']}")
            agree += 1
print(f"(b) SAT and right-half enumeration agree at {agree} (phase, W) pairs")
Ws = sorted({W for (_, W) in sat})
print("(c) W | K(W,0) | K(W,1) | K(W) = max | T(W)")
for W in Ws:
    k0 = sat.get((0, W)); k1 = sat.get((1, W))
    K0 = k0["T"] - W if k0 else None; K1 = k1["T"] - W if k1 else None
    Ks = [k for k in (K0, K1) if k is not None]
    tag = " (budget: lower bounds)" if any(sat[(f, W)]["status"] == "budget" for f in (0, 1) if (f, W) in sat) else ""
    print(f"   {W:4d} | {K0 if K0 is not None else '-':>6} | {K1 if K1 is not None else '-':>6} | {max(Ks):>3} | {W + max(Ks)}{tag}")
