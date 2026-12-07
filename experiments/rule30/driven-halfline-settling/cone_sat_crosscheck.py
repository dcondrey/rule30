"""Second and third independent refutations of each cone-SAT certificate.

Past depth 26 no enumeration can confirm a certificate and simulation covers only the
seeds tried, so the universality of a cone-SAT closure rests on a solver reporting
UNSAT. This script re-refutes every certificate with solvers from different codebases
than the CaDiCaL used to find it, so a closure stands on three implementations rather
than one.

WHY NOT A DRUP PROOF.  The house standard for an UNSAT in this tree is a DRUP proof
replayed by p1-period2-invariant/verify_drup.py (r30-m2p-cycle-length-unsat), and
drat-trim is not installed here. That route was tried and does not work for these
formulas, which is recorded rather than quietly dropped: pysat's Cadical153 with
with_proof=True emits a proof whose 133 lemma additions all check as RUP but whose final
empty clause does not propagate to a conflict against the retained database, so
verify_drup.py raises "proof contains no checked empty clause". The proof is therefore
not DRUP-replayable by the in-tree checker, and the target must be added as a unit
clause rather than an assumption even to get that far, since under assumptions the final
conflict carries the negated assumption instead of the empty clause. Cross-solver
agreement is the available substitute and is weaker than a checked proof: it is evidence
that no single implementation's bug produced the UNSAT, not a proof object.

Kill condition: any solver returning SAT where CaDiCaL returned UNSAT, which would mean
a certificate is not a certificate.
"""
from __future__ import annotations
import argparse, json, time

import pysat.solvers as PS

from cone_sat import ConeFormula

SOLVERS = ("Kissat404", "Glucose42", "Minisat22")


def refute(word, t, value, solver_name):
    """Assert x_1(t) = 1 - value as a unit clause; UNSAT means the value is certified."""
    w = tuple(int(c) for c in word)
    cf = ConeFormula(w, t, 30)
    lit = cf._lit(cf.v(1, t), 1 - value)
    cls = cf.clauses + [[lit]]
    cons = getattr(PS, solver_name)
    t0 = time.time()
    with cons(bootstrap_with=cls) as s:
        sat = s.solve()
    return {"sat": bool(sat), "seconds": round(time.time() - t0, 2),
            "variables": cf.pool.top, "clauses": len(cls)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sweep", nargs="+",
                    default=["cone-sat-stage-b.json"])
    ap.add_argument("--solvers", default=",".join(SOLVERS))
    ap.add_argument("--json", default="cone-sat-crosscheck.json")
    a = ap.parse_args()
    solvers = [s.strip() for s in a.solvers.split(",") if s.strip()]

    closed = {}
    for path in a.sweep:
        for k, v in json.load(open(path)).get("stage_b", {}).items():
            if v.get("verdict") == "CLOSED":
                closed[k] = v

    out, kills = {}, []
    for word in sorted(closed, key=lambda k: closed[k]["depth"]):
        v = closed[word]
        rot = v["rotation"]
        per, secs = {}, 0.0
        for r, cert in sorted(((int(k), tuple(x))
                               for k, x in v["certificate"].items())):
            t, val = cert
            got = {}
            for sn in solvers:
                res = refute(rot, t, val, sn)
                got[sn] = res
                secs += res["seconds"]
                if res["sat"]:
                    kills.append({"word": word, "residue": r, "t": t,
                                  "value": val, "solver": sn})
            per[str(r)] = {"t": t, "value": val,
                           "unsat_all": all(not g["sat"] for g in got.values()),
                           "by_solver": got}
        ok = all(x["unsat_all"] for x in per.values())
        out[word] = {"rotation": rot, "depth": v["depth"],
                     "residues": len(per), "confirmed": ok,
                     "seconds": round(secs, 1), "detail": per}
        print(f"  {word:10} depth {v['depth']:3} residues {len(per):2} "
              f"confirmed={ok} [{round(secs,1)}s]", flush=True)

    res = {"sweeps": a.sweep, "solvers": solvers, "n_closed": len(closed),
           "confirmed": sum(1 for x in out.values() if x["confirmed"]),
           "kills": kills, "pass": not kills, "words": out,
           "drup_attempt": ("pysat Cadical153 with_proof emits a proof whose lemma "
                            "additions check as RUP but whose empty clause is not RUP "
                            "against the retained database, so verify_drup.py rejects "
                            "it; no drat-trim here. Cross-solver agreement replaces it "
                            "and is weaker than a checked proof.")}
    json.dump(res, open(a.json, "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "words"}, indent=1))
    if kills:
        raise SystemExit("CROSSCHECK FAILED")


if __name__ == "__main__":
    main()
