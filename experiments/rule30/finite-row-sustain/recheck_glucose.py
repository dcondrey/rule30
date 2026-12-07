"""Second-solver recheck of the exact sustain times at W = 30, 35, ..., 60.

For each recorded exact (word, phase, W, T) in generated/sustain_state.json, the same
truth-table-generated CNF is rebuilt with Glucose 4 in place of CaDiCaL and must be
satisfiable at T and unsatisfiable at T + 1. Writes generated/recheck_glucose.json.
"""
from __future__ import annotations
import json, os, sys, time
from concurrent.futures import ProcessPoolExecutor

from pysat.solvers import Glucose4

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sustain_sat import Sustain  # noqa: E402


def check(r):
    enc = Sustain(30, r["W"], solver=Glucose4)
    t0 = time.time()
    sat_T = enc.sat(r["word"], r["phase"], r["T"])
    unsat_T1 = not enc.sat(r["word"], r["phase"], r["T"] + 1)
    enc.delete()
    return dict(word=r["word"], phase=r["phase"], W=r["W"], T=r["T"], sat_at_T=sat_T,
                unsat_at_T_plus_1=unsat_T1, seconds=round(time.time() - t0, 1))


if __name__ == "__main__":
    state = json.load(open(os.path.join(HERE, "generated", "sustain_state.json")))
    jobs = [r for r in state["results"] if r["rule"] == 30 and r["status"] == "exact"
            and r["W"] in range(30, 61, 5)]
    with ProcessPoolExecutor(max_workers=7) as ex:
        res = list(ex.map(check, jobs))
    for x in res:
        print(x, flush=True)
    ok = all(x["sat_at_T"] and x["unsat_at_T_plus_1"] for x in res)
    json.dump(dict(ok=ok, n=len(res), results=res),
              open(os.path.join(HERE, "generated", "recheck_glucose.json"), "w"), indent=1)
    print("all agree" if ok else "DISAGREEMENT", len(res))
