"""Period-two sustain overhang across the left-permutive family f(l, c, r) = l XOR g(c, r).

Rule 30 is g = c OR r. For every g (16 rules) the unique-left-completion argument gives T_01(W, f) >= W, so the
overhang K = T - W is defined the same way. SAT (sustain_sat.solve_T, any rule) for W = 0..Wmax, both phases, T
capped at W + Kcap: 'cap' means a row sustains the alternating centre through the cap (a finite row with a long
alternating centre exists; for linear g it is for ever). Reading: which g drift, which are bounded, which admit
sustaining rows. Usage: rule_family_sustain.py Wmax Kcap seconds_per_run [gi,gi,...]
Only rules with f(0,0,0) = 0 (even Wolfram numbers) keep a quiescent zero background; for odd rules the encoder's
forced-zero exterior is a different system and their rows are not comparable."""
import sys, os, time, json
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "finite-row-sustain")))
from sustain_sat import solve_T
Wmax, Kcap, budget = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
GIS = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else list(range(16))
names = {0: "0", 1: "NOT(c OR r)", 2: "NOT c AND r", 3: "NOT c", 4: "c AND NOT r", 5: "NOT r", 6: "c XOR r", 7: "NOT(c AND r)",
         8: "c AND r", 9: "NOT(c XOR r)", 10: "r", 11: "NOT c OR r", 12: "c", 13: "c OR NOT r", 14: "c OR r", 15: "1"}
out = {}
for gi in GIS:
    g = {(c, r): (gi >> (2 * c + r)) & 1 for c in (0, 1) for r in (0, 1)}
    rule = sum(((l ^ g[(c, r)]) << (4 * l + 2 * c + r)) for l in (0, 1) for c in (0, 1) for r in (0, 1))
    row = []
    for W in range(0, Wmax + 1):
        Ks = []
        for f in (0, 1):
            try:
                r = solve_T(rule, "01", f, W, W, W + Kcap, time.time() + budget)
            except RuntimeError as e:
                Ks.append("ERR"); continue
            Ks.append(f"{r['T'] - W}{'+' if r['status'] != 'exact' else ''}")
        row.append("/".join(Ks))
    out[rule] = row
    print(f"rule {rule:3d}  g = {names[gi]:14s} K(W,0)/K(W,1) for W=0..{Wmax} ('+' = cap or budget): {' '.join(row)}", flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs", f"rule_family_sustain_W{Wmax}_{'_'.join(map(str, GIS))}.json"), "w"))
