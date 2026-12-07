"""Check one graph-derived word in the actual cone, not a period census."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
RUNG2 = HERE.parent / "ladder-rung2"
sys.path.insert(0, str(RUNG2))

from periodic_neighbor_probe import (
    Glucose3,
    canonical,
    check_proof,
    cone_cnf,
    feasibility,
    numeric_rho,
    repeat,
)


def query(word):
    variables, clauses = cone_cnf(word)
    with Glucose3(bootstrap_with=clauses, with_proof=True) as solver:
        sat = solver.solve()
        if sat:
            model = set(solver.get_model())
            initial = "".join(str(int(i in model)) for i in range(1, 2 * len(word)))
            seed = sum(int(b) << i for i, b in enumerate(initial))
            assert numeric_rho(seed, len(word)) == word
            return {"sat": True, "initial_row": initial, "numeric_rho_verified": True}
        return {"sat": False, "variables": variables, "clauses": clauses,
                "proof": solver.get_proof()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", action="store_true", help="Check the strengthened mask graph witness")
    args = parser.parse_args()
    stem = "core-factor" if args.core else "factor"
    graph = json.loads((HERE / f"{stem}-results.json").read_text())
    word = graph["selected_pumping_witness"]["rho"]
    lo, hi = 0, 16
    cache = {}

    def feasible(n):
        if n not in cache:
            cache[n] = query(repeat(word, n))
        return cache[n]["sat"]

    while feasible(hi):
        lo, hi = hi, 2 * hi
        assert hi <= 128, "Bounded candidate check exhausted; no conclusion"
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if feasible(mid):
            lo = mid
        else:
            hi = mid
    assert feasible(lo) and not feasible(hi)
    forbidden = repeat(word, hi)
    assert not feasibility(forbidden)["feasible"]
    assert feasibility(forbidden[:-1])["feasible"]
    result = cache[hi]
    checked = check_proof([canonical(c) for c in result["clauses"]], result["proof"])
    assert checked["checked"] and checked["empty_seen"]
    directory = HERE / f"{stem}-cones"
    directory.mkdir(exist_ok=True)
    cnf, drup = directory / f"h{len(word)}-{word}.cnf", directory / f"h{len(word)}-{word}.drup"
    cnf.write_text(f"p cnf {result['variables']} {len(result['clauses'])}\n" +
                   "".join(" ".join(map(str, c)) + " 0\n" for c in result["clauses"]))
    drup.write_text("\n".join(result["proof"]) + "\n")
    out = {"registration": "One exact cone check of the graph-derived pumping witness; not a census",
           "rho": word, "h": len(word), "m_period": 2 * len(word),
           "right_realizable": False, "q420_witness": False,
           "shortest_canonical_infeasible_prefix": hi, "forbidden_prefix": forbidden,
           "preceding_prefix_witness": cache[lo], "independent_z3_boundary_agrees": True,
           "variables": result["variables"], "clauses": len(result["clauses"]),
           "proof_check": checked,
           "files": {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                     for p in (cnf, drup)}}
    (HERE / f"{stem}-cone-results.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
