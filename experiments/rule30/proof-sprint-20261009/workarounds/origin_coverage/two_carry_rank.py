from __future__ import annotations

import hashlib
import json
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

from coupled_birth_rank import Model, cones, exact_feasible
from coupled_image_rank import image_domain
from finite_bridge import block
from left_rank import PREFIXES, generator_action, word_action
from signed_refinement import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def features(word, d, e):
    q1, counts = 15 * d, Counter()
    q2, _ = word_action(PREFIXES[d], 15 * e, 4)
    for a in word:
        counts[q1, q2, a] += 1
        q1, b = generator_action(a, q1, 4)
        q2, _ = generator_action(b, q2, 4)
    assert q1 == q2 == 0
    return counts


def build(state, stable, pred, edges):
    model = Model()
    for s in sorted(stable):
        model.var(("offset", s))
        for q1, q2, a in product(range(16), range(16), range(3)):
            model.var(("weight", s, q1, q2, a))
    for i, c in enumerate(state["live_cycles"]):
        s, p = c["s"], c["p"]
        assert (s, p) in edges and c["f"] in pred[s]
        terms = []
        for source, a, target, b in c["edges"]:
            terms += [(("weight", p, source[1], source[-1], b), 1),
                      (("weight", s, source[0], source[1], a), -1)]
        model.row(terms, 0, ("live_cycle", i, c["f"], s, p, c["r"]))
    for s in sorted(stable):
        for q1, q2, a in product(range(16), range(16), range(3)):
            model.row([(("weight", s, q1, q2, a), -1)], 0, ("nonnegative", s, q1, q2, a))
    for i, c in enumerate(state["basis"]):
        d, e = c["branches"]
        g = c["third_branch"]
        f = PREFIXES.index(tuple(c["word"][:4]))
        before, after = features(c["word"], d, e), features(c["following"], e, g)
        for (s, p), r in sorted(edges.items()):
            assert block(s & 31) & 1 == p & 1
            if f not in pred[s] or (s & 1, p & 1, block(p & 31) & 1) != (d, e, g):
                continue
            terms = [(("offset", p), 1), (("offset", s), -1)]
            terms += [(("weight", p, q1, q2, a), n) for (q1, q2, a), n in after.items()]
            terms += [(("weight", s, q1, q2, a), -n) for (q1, q2, a), n in before.items()]
            model.row(terms, -int(d == 0 and e == 1), ("transition", i, f, s, p, r))
    return model


def main():
    state = json.loads((HERE / "third_guard_complete_input_1.json").read_text())
    cone_rows = cones()
    stable, pred, edges = image_domain(cone_rows)
    model = build(state, stable, pred, edges)
    data = {"residue": 1, "basis": state["basis"], "live_cycles": state["live_cycles"],
            "right_cones": cone_rows, "stable_controls": sorted(stable),
            "predecessor_heads": [[s, sorted(pred[s])] for s in sorted(stable)],
            "variables": len(model.variables), "inequalities": len(model.rows), "model_sha256": model.digest(),
            "all_word_rank_proved": False, "all_onset_exclusion_proved": False, "representatives_closed": [],
            "prefix_edges_are_one_orbit": False}
    print(json.dumps({k: data[k] for k in ("variables", "inequalities", "model_sha256")}), flush=True)
    objective = np.array([int(key[0] == "weight") for key in model.variables], dtype=float)
    result = linprog(objective, A_ub=model.sparse(), b_ub=np.array(model.rhs, dtype=float),
                     bounds=[(None, None)] * len(objective), method="highs",
                     options={"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9})
    data.update(status="unresolved", solver_status=result.status, solver_message=result.message)
    if result.success:
        values = [Fraction(float(v)).limit_denominator(10**8) for v in result.x]
        try:
            exact_feasible(model, values)
        except AssertionError as error:
            data.update(reconstruction_error=str(error), floating_values=[repr(float(v)) for v in result.x])
        else:
            data.update(status="exact_finite_candidate", values=[str(v) for v in values],
                        uniform_lower_bound=str(min(values[model.indices["offset", s]] for s in stable)))
    sources = (Path(__file__), HERE / "left_rank.py", HERE / "finite_bridge.py", HERE / "TWO_CARRY_PREREGISTRATION.md")
    data["source_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    data["artifact_sha256"] = {"third_guard_complete_input_1.json": hashlib.sha256((HERE / "third_guard_complete_input_1.json").read_bytes()).hexdigest()}
    save(HERE / "two_carry_rank.json", data)
    print(json.dumps({k: data.get(k) for k in ("status", "solver_status", "uniform_lower_bound", "reconstruction_error")}), flush=True)


if __name__ == "__main__":
    main()
