from __future__ import annotations

import argparse
import copy
import hashlib
import json
from fractions import Fraction
from itertools import product
from pathlib import Path

from verify_coverage import reject
from verify_front_rank_refinement import words
from verify_front_word_rank import recognizer, product_graph
from verify_second_origin_image import machine, START, FINAL
from verify_coupled_image_rank import domain, scope
from verify_coupled_universal_rank import check_control
from verify_colored_graph_rank import farkas
from verify_first_image_rank import image_product, refinements, cycle_row

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--residue", type=int, choices=range(4), required=True)
    residue = parser.parse_args().residue
    name = f"front_graph_result_{residue}.json"
    data = json.loads((HERE / name).read_text())
    for path, digest in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
    scope(data)
    assert data["residue"] == data["recognizer"]["residue"] == residue
    recognizer(data["recognizer"])
    words(data)
    cones, stable, pred, edges = domain(data)
    base = {case: image_product(*case, language=machine(), endpoints=(START, FINAL)) for case in product(range(2), repeat=3)}
    graphs = {case: product_graph(g, data["recognizer"], case[0]) for case, g in base.items()}
    color = 1 if residue & 1 else 2
    result = farkas(data, cones, stable, pred, graphs, color)
    refinements(data, cones, stable, pred, graphs, color)
    for c in data["complete_coupled_controls"]:
        check_control(c)
    negatives = []

    def bad_case(name, bad, check):
        reject(check, bad)
        negatives.append(name)

    validate = lambda d: farkas(d, cones, stable, pred, graphs, color)
    bad = copy.deepcopy(data)
    bad["witness"][0]["weight"] = str(2 * Fraction(bad["witness"][0]["weight"]))
    bad_case("front-domain exact rational multiplier altered", bad, validate)
    bad = copy.deepcopy(data)
    bad["bound"] = "0"
    bad_case("front-domain exact contradiction erased", bad, validate)
    bad = copy.deepcopy(data)
    index = next(i for i, item in enumerate(bad["witness"]) if item["label"][0] == "graph_edge")
    bad["witness"][index]["label"][7] ^= 1
    bad_case("complete front graph emitted letter changed", bad, validate)
    bad = copy.deepcopy(data)
    bad["live_cycles"][0]["base"][-1] ^= 1
    bad_case("pumped cycle fails to restore actual-front state", bad,
             lambda d: cycle_row(d["live_cycles"][0], cones, pred, graphs))
    bad = copy.deepcopy(data)
    bad["residue"] = (residue + 1) % 4
    bad_case("component proof promoted to another absolute clock", bad, words)
    bad = copy.deepcopy(data)
    bad["refinements"][0]["difference"] = str(Fraction(bad["refinements"][0]["difference"]) + 1)
    bad_case("exact pre-refinement countergain altered", bad,
             lambda d: refinements(d, cones, stable, pred, graphs, color))
    bad = copy.deepcopy(data)
    case = next(item["label"][1:4] for item in bad["witness"] if item["label"][0].startswith("graph_"))
    bad["complete_cases"].remove(case)
    bad_case("required complete descent case omitted", bad, validate)
    bad = copy.deepcopy(data)
    bad["all_onset_exclusion_proved"] = True
    bad_case("nonnegative front template refutation promoted to exclusion", bad, scope)
    bad = copy.deepcopy(data["complete_coupled_controls"][0])
    bad["right_rows_hex"][1] = "0x0"
    bad_case("front refutation discards complete lawful right evolution", bad, check_control)
    bad = copy.deepcopy(data["complete_coupled_controls"][0])
    bad["singleton_origin"] = True
    bad_case("front refutation relabels finite pair actual singleton", bad, check_control)
    sources = (Path(__file__), HERE / "verify_front_rank_refinement.py", HERE / "verify_front_word_rank.py", HERE / "verify_moving_front.py",
               HERE / "verify_second_origin_image.py", HERE / "verify_colored_graph_rank.py", HERE / "verify_first_image_rank.py",
               HERE / "verify_coupled_image_rank.py", HERE / "verify_coupled_universal_rank.py", HERE / "verify_left_rank.py",
               HERE / "verify_coverage.py", HERE / "RESULTS.md", HERE / "PREREGISTRATION.md")
    receipt = {"verified": True, "residue": residue, "nonnegative_actual_front_component_template_refuted": True,
               "signed_actual_front_component_template_refuted": False, "exact_farkas": result,
               "complete_cases": len(data["complete_cases"]), "candidate_counterexamples": len(data["refinements"]),
               "complete_coupled_controls": len(data["complete_coupled_controls"]), "all_onset_exclusion_proved": False,
               "representatives_closed": [], "negative_controls_rejected": len(negatives), "negative_controls": negatives,
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()}}
    save_path = HERE / f"front_graph_verification_{residue}.json"
    save_path.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: receipt[k] for k in ("verified", "residue", "exact_farkas", "complete_coupled_controls", "negative_controls_rejected")}))


if __name__ == "__main__":
    main()
