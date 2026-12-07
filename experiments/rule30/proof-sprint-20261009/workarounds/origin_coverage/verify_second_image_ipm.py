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
from verify_first_image_rank import image_product, refinements
from verify_colored_graph_rank import farkas

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def check(data, cones, stable, pred, graphs):
    scope(data)
    assert data["exact_status"] == "exact_infeasible"
    model = {**data["state"], "status": data["exact_status"], "bound": data["bound"], "witness": data["witness"]}
    assert model["color"] == 1
    for c in model["basis"] + model["refinements"]:
        assert c["word"][-1] == c["following"][-1] == 1
        assert member(machine(), tuple(reversed(c["word"])))
        assert member(machine(), tuple(reversed(c["following"])))
    refinements(model, cones, stable, pred, graphs, 1)
    for c in data["complete_coupled_controls"]:
        check_control(c)
    return farkas(model, cones, stable, pred, graphs, 1)


def main():
    data = json.loads((HERE / "second_image_ipm_probe.json").read_text())
    for name, digest in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    cones, stable, pred, edges = domain(data)
    graphs = {case: image_product(*case, color=1, language=machine(), endpoints=(START, FINAL))
              for case in product(range(2), repeat=3)}
    result = check(data, cones, stable, pred, graphs)
    negatives = []

    def bad_case(name, bad, fn):
        reject(fn, bad)
        negatives.append(name)

    validate = lambda d: check(d, cones, stable, pred, graphs)
    bad = copy.deepcopy(data)
    bad["witness"][0]["weight"] = str(2 * Fraction(bad["witness"][0]["weight"]))
    bad_case("L2 color1 exact Farkas multiplier altered", bad, validate)
    bad = copy.deepcopy(data)
    bad["bound"] = "0"
    bad_case("L2 color1 exact contradiction erased", bad, validate)
    bad = copy.deepcopy(data)
    item = next(x for x in bad["witness"] if x["label"][0] == "graph_edge")
    item["label"][-2][4] ^= 1
    bad_case("L2 color1 image-product target subset altered", bad, validate)
    bad = copy.deepcopy(data)
    item = next(x for x in bad["witness"] if x["label"][0] == "graph_terminal")
    item["label"][-1][3] = 2
    bad_case("L2 color1 opposite-parity terminal admitted", bad, validate)
    bad = copy.deepcopy(data)
    bad["state"]["refinements"][0]["difference"] = str(Fraction(bad["state"]["refinements"][0]["difference"]) + 1)
    bad_case("L2 color1 finite countergain altered", bad, validate)
    bad = copy.deepcopy(data)
    bad["state"]["color"] = 2
    bad_case("tested color1 refutation promoted to untested color2", bad, validate)
    bad = copy.deepcopy(data)
    bad["exact_status"] = "unresolved"
    bad_case("numerical status substituted for exact certificate", bad, validate)
    bad = copy.deepcopy(data)
    bad["all_onset_exclusion_proved"] = True
    bad_case("L2 rank-class refutation promoted to singleton exclusion", bad, scope)
    bad = copy.deepcopy(data)
    bad["prefix_edges_are_one_orbit"] = True
    bad_case("L2 local cones relabelled a temporal orbit", bad, scope)
    bad = copy.deepcopy(data["complete_coupled_controls"][0])
    bad["right_rows_hex"][1] = "0x0"
    bad_case("L2 full lawful evolving tail discarded", bad, check_control)
    bad = copy.deepcopy(data["complete_coupled_controls"][0])
    bad["infinite_center_compatibility"] = True
    bad_case("finite L2 control promoted to infinite agreement", bad, check_control)
    sources = (Path(__file__), HERE / "verify_second_origin_image.py", HERE / "verify_colored_graph_rank.py",
               HERE / "verify_first_image_rank.py", HERE / "verify_free_origin_image.py", HERE / "verify_coupled_image_rank.py",
               HERE / "verify_coupled_universal_rank.py", HERE / "verify_left_rank.py", HERE / "verify_coverage.py",
               HERE / "RESULTS.md", HERE / "PREREGISTRATION.md")
    receipt = {"verified": True, "nonnegative_L2_color1_birth_rank_refuted": True, "color2_refuted": False,
               "exact_farkas": result, "complete_graph_cases": len(data["state"]["complete_cases"]),
               "candidate_counterexamples": len(data["state"]["refinements"]),
               "complete_coupled_controls": len(data["complete_coupled_controls"]),
               "all_onset_exclusion_proved": False, "representatives_closed": [],
               "negative_controls_rejected": len(negatives), "negative_controls": negatives,
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {"second_image_ipm_probe.json": hashlib.sha256((HERE / "second_image_ipm_probe.json").read_bytes()).hexdigest()}}
    (HERE / "second_image_ipm_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: receipt[k] for k in ("verified", "exact_farkas", "complete_graph_cases",
                                            "complete_coupled_controls", "negative_controls_rejected")}))


if __name__ == "__main__":
    main()
