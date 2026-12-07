from __future__ import annotations

import copy
import hashlib
import json
from fractions import Fraction
from itertools import product
from pathlib import Path

from verify_coverage import reject
from verify_second_origin_image import machine, member, START, FINAL
from verify_coupled_image_rank import domain, scope
from verify_coupled_universal_rank import check_control
from verify_first_image_rank import image_product, refinements, potentials
from verify_colored_graph_rank import farkas

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def check_result(data, cones, stable, pred, graphs, color):
    assert data["color"] == color
    language = machine()
    for c in data["basis"] + data["refinements"]:
        assert c["word"][-1] == c["following"][-1] == color
        assert member(language, tuple(reversed(c["word"])))
        assert member(language, tuple(reversed(c["following"])))
    refinements(data, cones, stable, pred, graphs, color)
    for c in data.get("complete_coupled_controls", ()):
        check_control(c)
    counts = [[list(case), len(g["live"]), sum(t in g["live"] for s in g["live"] for t, a, b in g["edges"][s]),
               len(g["terminals"])] for case, g in graphs.items()]
    assert data["graph_counts"] == counts
    if data["status"] == "exact_infeasible":
        assert data["producer_all_word_descent"] is False
        result = farkas(data, cones, stable, pred, graphs, color)
    else:
        assert data["status"] == "exact_feasible" and data["producer_all_word_descent"] is True
        result = {"universal_descent_cases": potentials(data, cones, stable, pred, graphs)}
    return {"color": color, "status": data["status"], "validation": result, "graph_counts": counts,
            "complete_graph_cases": len(data["complete_cases"]), "candidate_counterexamples": len(data["refinements"]),
            "complete_coupled_controls": len(data.get("complete_coupled_controls", ()))}


def main():
    data = json.loads((HERE / "second_image_rank.json").read_text())
    for name, digest in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    scope(data)
    cones, stable, pred, edges = domain(data)
    assert [c["color"] for c in data["colors"]] == [1, 2]
    graphs_by_color, results = {}, []
    for b, c in enumerate(data["colors"], 1):
        graphs = {case: image_product(*case, color=b, language=machine(), endpoints=(START, FINAL))
                  for case in product(range(2), repeat=3)}
        graphs_by_color[b] = graphs
        results.append(check_result(c, cones, stable, pred, graphs, b))
    negatives = []

    def bad_case(name, bad, check):
        reject(check, bad)
        negatives.append(name)

    for b, c in enumerate(data["colors"], 1):
        graphs = graphs_by_color[b]
        check = lambda d: check_result(d, cones, stable, pred, graphs, b)
        if c["status"] == "exact_infeasible":
            bad = copy.deepcopy(c)
            bad["witness"][0]["weight"] = str(2 * Fraction(bad["witness"][0]["weight"]))
            bad_case(f"L2 color {b} exact multiplier altered", bad, check)
            bad = copy.deepcopy(c)
            bad["bound"] = "0"
            bad_case(f"L2 color {b} contradiction erased", bad, check)
            bad = copy.deepcopy(c)
            item = next(x for x in bad["witness"] if x["label"][0] == "graph_edge")
            item["label"][-2][4] ^= 1
            bad_case(f"L2 color {b} image-product edge altered", bad, check)
            bad = copy.deepcopy(c)
            item = next(x for x in bad["witness"] if x["label"][0] == "graph_terminal")
            item["label"][-1][3] = 3 - b
            bad_case(f"L2 color {b} opposite-parity terminal admitted", bad, check)
        else:
            bad = copy.deepcopy(c)
            bad["descent_certificates"].pop()
            bad_case(f"L2 color {b} universal case omitted", bad, check)
        bad = copy.deepcopy(c)
        bad["refinements"][0]["difference"] = str(Fraction(bad["refinements"][0]["difference"]) + 1)
        bad_case(f"L2 color {b} exact countergain erased", bad, check)
    bad = copy.deepcopy(data)
    bad["all_onset_exclusion_proved"] = True
    bad_case("second-image tables promoted to all three exclusions", bad, scope)
    bad = copy.deepcopy(data)
    bad["prefix_edges_are_one_orbit"] = True
    bad_case("second-image graph edges spliced into one physical orbit", bad, scope)
    control = copy.deepcopy(data["colors"][0]["refinements"][0]["complete_coupled_control"])
    control["right_rows_hex"][1] = "0x0"
    bad_case("second-image full lawful right tail dropped", control, check_control)
    sources = (Path(__file__), HERE / "verify_second_origin_image.py", HERE / "verify_colored_graph_rank.py",
               HERE / "verify_first_image_rank.py", HERE / "verify_free_origin_image.py", HERE / "verify_coupled_image_rank.py",
               HERE / "verify_coupled_universal_rank.py", HERE / "verify_left_rank.py", HERE / "verify_coverage.py",
               HERE / "RESULTS.md", HERE / "PREREGISTRATION.md")
    receipt = {"verified": True, "colors": results, "all_word_second_image_colored_rank_proved":
               all(c["status"] == "exact_feasible" for c in data["colors"]),
               "all_onset_exclusion_proved": False, "representatives_closed": [],
               "negative_controls_rejected": len(negatives), "negative_controls": negatives,
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {"second_image_rank.json": hashlib.sha256((HERE / "second_image_rank.json").read_bytes()).hexdigest()}}
    (HERE / "second_image_rank_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: receipt[k] for k in ("verified", "colors", "all_word_second_image_colored_rank_proved",
                                            "negative_controls_rejected")}))


if __name__ == "__main__":
    main()
