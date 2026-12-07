from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from itertools import product
from pathlib import Path

from colored_image_rank import colored_graph
from coupled_birth_rank import cones, exact_feasible
from coupled_image_rank import image_domain
from first_image_rank import graph
from second_image_rank import reverse_machine
from signed_second_image import lower_image
from signed_second_refinement import build
from signed_refinement import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def main():
    state = json.loads((HERE / "signed_second_refinement_state.json").read_text())
    recovered = json.loads((HERE / "signed_second_face_4.json").read_text())
    cone_rows = cones()
    stable, pred, edges = image_domain(cone_rows)
    M = reverse_machine()
    graphs = {case: colored_graph(graph(*case, M), 1) for case in product(range(2), repeat=3)}
    lowers = {(f, d): lower_image(f, d, 1, M) for f, d in product(range(2), repeat=2)}
    cases = state["complete_cases"][:15]
    model = build(state["basis"], cases, stable, pred, edges, graphs, lowers)
    assert model.digest() == recovered["model_sha256"]
    values = list(map(Fraction, recovered["values"]))
    exact_feasible(model, values)
    counter = state["refinements"][4]
    assert values[:49 * len(stable)] == list(map(Fraction, counter["candidate_rank_values"]))
    data = {"color": 1, "status": "exact_finite_feasible", "basis": state["basis"], "live_cycles": [],
            "complete_cases": cases, "variables": len(model.variables), "inequalities": len(model.rows),
            "model_sha256": model.digest(), "right_cones": cone_rows, "stable_controls": sorted(stable),
            "predecessor_heads": [[s, sorted(pred[s])] for s in sorted(stable)],
            "primal_values": [[key, str(x)] for key, x in zip(model.variables, values)],
            "counterexample": counter, "complete_coupled_control": counter["complete_coupled_control"],
            "producer_all_word_descent": False,
            "lower_graph_counts": [[list(case), len(g["live"]),
                                     sum(t in g["live"] for s in g["live"] for t, a in g["edges"][s]),
                                     len(g["terminals"])] for case, g in lowers.items()],
            "recovery_details": recovered["details"], "all_word_rank_proved": False,
            "all_onset_exclusion_proved": False, "representatives_closed": [], "prefix_edges_are_one_orbit": False}
    sources = (Path(__file__), HERE / "potential_face.py", HERE / "signed_second_refinement.py", HERE / "signed_second_image.py",
               HERE / "second_image_rank.py", HERE / "second_origin_image.py", HERE / "first_image_rank.py",
               HERE / "coupled_image_rank.py", HERE / "coupled_birth_rank.py", HERE / "PREREGISTRATION.md")
    data["source_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    save(HERE / "potential_face_candidate_4.json", data)


if __name__ == "__main__":
    main()
