from __future__ import annotations

import copy
import hashlib
import json
from fractions import Fraction
from itertools import product
from pathlib import Path

from verify_coverage import reject
from verify_second_origin_image import machine, START, FINAL
from verify_coupled_image_rank import domain, scope
from verify_coupled_universal_rank import check_control
from verify_first_image_rank import image_product
from verify_signed_second_image import point, lower_image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def main():
    data = json.loads((HERE / "potential_face_candidate_4.json").read_text())
    for name, digest in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    scope(data)
    cones, stable, pred, edges = domain(data)
    graphs = {case: image_product(*case, color=1, language=machine(), endpoints=(START, FINAL))
              for case in product(range(2), repeat=3)}
    lowers = {(f, d): lower_image(f, d, 1) for f, d in product(range(2), repeat=2)}
    result = point(data, cones, stable, pred, graphs, lowers)
    negatives = []

    def bad_case(name, bad, fn):
        reject(fn, bad)
        negatives.append(name)

    validate = lambda d: point(d, cones, stable, pred, graphs, lowers)
    bad = copy.deepcopy(data)
    i = next(i for i, (key, v) in enumerate(bad["primal_values"]) if key[0] == "lower_image")
    bad["primal_values"].pop(i)
    bad_case("recovered exact lower-bound state omitted", bad, validate)
    bad = copy.deepcopy(data)
    bad["counterexample"]["difference"] = str(Fraction(bad["counterexample"]["difference"]) + 1)
    bad_case("recovered exact rank gain altered", bad, validate)
    bad = copy.deepcopy(data)
    bad["producer_all_word_descent"] = True
    bad_case("recovered finite point promoted to universal descent", bad, validate)
    bad = copy.deepcopy(data)
    bad["complete_cases"].pop()
    bad_case("recovered complete descent case omitted", bad, validate)
    bad = copy.deepcopy(data)
    bad["color"] = 2
    bad_case("recovered color1 point promoted to untested color2", bad, validate)
    bad = copy.deepcopy(data)
    bad["all_onset_exclusion_proved"] = True
    bad_case("exact numerical repair promoted to singleton exclusion", bad, scope)
    bad = copy.deepcopy(data["complete_coupled_control"])
    bad["right_rows_hex"][1] = "0x0"
    bad_case("recovered full legal countertail discarded", bad, check_control)
    bad = copy.deepcopy(data["complete_coupled_control"])
    bad["singleton_origin"] = True
    bad_case("recovered finite countercontrol relabelled singleton", bad, check_control)
    sources = (Path(__file__), HERE / "verify_signed_second_image.py", HERE / "verify_second_origin_image.py",
               HERE / "verify_signed_coupled_rank.py", HERE / "verify_colored_graph_rank.py", HERE / "verify_first_image_rank.py",
               HERE / "verify_coupled_image_rank.py", HERE / "verify_coupled_universal_rank.py", HERE / "verify_left_rank.py",
               HERE / "verify_coverage.py", HERE / "RESULTS.md", HERE / "PREREGISTRATION.md")
    receipt = {"verified": True, "recovered_point_all_original_inequalities_proved": True, "validation": result,
               "all_onset_exclusion_proved": False, "representatives_closed": [],
               "negative_controls_rejected": len(negatives), "negative_controls": negatives,
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {"potential_face_candidate_4.json": hashlib.sha256((HERE / "potential_face_candidate_4.json").read_bytes()).hexdigest()}}
    (HERE / "potential_face_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: receipt[k] for k in ("verified", "validation", "negative_controls_rejected")}))


if __name__ == "__main__":
    main()
