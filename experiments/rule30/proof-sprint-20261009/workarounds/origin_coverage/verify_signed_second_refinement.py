from __future__ import annotations

import copy
import hashlib
import json
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path

from verify_coverage import reject
from verify_second_origin_image import machine, member, START, FINAL
from verify_coupled_image_rank import domain, scope, keys, transition
from verify_coupled_universal_rank import check_control
from verify_first_image_rank import image_product
from verify_colored_graph_rank import inequality as graph_inequality
from verify_signed_second_image import lower_image, point

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def history(data, cones, stable, pred):
    assert data["color"] == 1 and data["color2_tested"] is False
    for c in data["refinements"]:
        f, s, p, r = [c[k] for k in ("f", "s", "p", "r")]
        assert f in pred[s] and cones[s, r] == p and c["word"][-1] == c["following"][-1] == 1
        assert member(machine(), tuple(reversed(c["word"])))
        x = dict(zip(keys(stable), map(Fraction, c["candidate_rank_values"])))
        assert len(x) == len(c["candidate_rank_values"]) == 49 * len(stable)
        row, bound = transition(c, s, p)
        assert sum(x[key] * a for key, a in row.items()) == Fraction(c["difference"]) > bound == c["bound"]
        check_control(c["complete_coupled_control"])


def farkas(data, cones, stable, pred, graphs, lowers):
    assert data["status"] == "exact_infeasible" and data["color"] == 1
    total, bound, kinds = Counter(), Fraction(0), Counter()
    for c in data["basis"]:
        assert member(machine(), tuple(reversed(c["word"]))) and c["word"][-1] == 1
    for item in data["witness"]:
        kind, *args = item["label"]
        assert kind != "nonnegative"
        weight = Fraction(item["weight"])
        assert weight > 0
        if kind == "image_lower_edge":
            s, f, source, a, target = args
            source, target = tuple(source), tuple(target)
            assert s in stable and f in pred[s]
            g = lowers[f, s & 1]
            assert source in g["live"] and target in g["live"] and (target, a) in g["edges"][source]
            row = Counter({("lower_image", s, f, target): 1})
            row["lower_image", s, f, source] -= 1
            row["weight", s, source[0], a] -= 1
            rhs = 0
        else:
            row, rhs = graph_inequality(data, item["label"], cones, stable, pred, graphs, 1)
        for key, value in row.items():
            total[key] += weight * value
        bound += weight * rhs
        kinds[kind] += 1
    assert all(v == 0 for v in total.values()) and bound == Fraction(data["bound"]) < 0
    return {"rows": len(data["witness"]), "bound": str(bound), "row_types": dict(kinds)}


def main():
    data = json.loads((HERE / "signed_second_refinement.json").read_text())
    for name, digest in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    scope(data)
    cones, stable, pred, edges = domain(data)
    graphs = {case: image_product(*case, color=1, language=machine(), endpoints=(START, FINAL))
              for case in product(range(2), repeat=3)}
    lowers = {(f, d): lower_image(f, d, 1) for f, d in product(range(2), repeat=2)}
    history(data, cones, stable, pred)
    for c in data.get("complete_coupled_controls", ()):
        check_control(c)
    assert data["status"] in ("exact_infeasible", "exact_finite_feasible"), "no mathematical refinement outcome"
    if data["status"] == "exact_infeasible":
        result = farkas(data, cones, stable, pred, graphs, lowers)
    else:
        result = point(data, cones, stable, pred, graphs, lowers)
        assert result["universal_descent"] is True
    negatives = []

    def bad_case(name, bad, fn):
        reject(fn, bad)
        negatives.append(name)

    if data["status"] == "exact_infeasible":
        validate = lambda d: farkas(d, cones, stable, pred, graphs, lowers)
        bad = copy.deepcopy(data)
        bad["witness"][0]["weight"] = str(2 * Fraction(bad["witness"][0]["weight"]))
        bad_case("signed L2 rational multiplier altered", bad, validate)
        bad = copy.deepcopy(data)
        bad["bound"] = "0"
        bad_case("signed L2 exact contradiction erased", bad, validate)
        bad = copy.deepcopy(data)
        item = next(x for x in bad["witness"] if x["label"][0] == "image_lower_edge")
        item["label"][-1][3] ^= 1
        bad_case("signed L2 lower-image edge altered", bad, validate)
        bad = copy.deepcopy(data)
        item = next(x for x in bad["witness"] if x["label"][0] == "graph_edge")
        item["label"][-2][4] ^= 1
        bad_case("signed L2 paired-image edge altered", bad, validate)
        bad = copy.deepcopy(data)
        s = min(stable)
        bad["witness"].append({"row": -1, "weight": "1", "label": ["nonnegative", s, 0, 0]})
        bad_case("signed coefficients silently forced nonnegative", bad, validate)
    else:
        bad = copy.deepcopy(data)
        bad["descent_certificates"].pop()
        bad_case("signed L2 universal prefix case omitted", bad, lambda d: point(d, cones, stable, pred, graphs, lowers))
    bad = copy.deepcopy(data)
    bad["refinements"][0]["difference"] = str(Fraction(bad["refinements"][0]["difference"]) + 1)
    bad_case("signed L2 rejected-table gain altered", bad, lambda d: history(d, cones, stable, pred))
    bad = copy.deepcopy(data)
    bad["color2_tested"] = True
    bad_case("signed color1 result promoted to untested color2", bad, lambda d: history(d, cones, stable, pred))
    bad = copy.deepcopy(data)
    bad["all_onset_exclusion_proved"] = True
    bad_case("signed L2 result promoted to singleton exclusion", bad, scope)
    bad = copy.deepcopy(data)
    bad["prefix_edges_are_one_orbit"] = True
    bad_case("signed L2 cones spliced into one orbit", bad, scope)
    bad = copy.deepcopy(data["refinements"][0]["complete_coupled_control"])
    bad["right_rows_hex"][1] = "0x0"
    bad_case("signed L2 full lawful countertail discarded", bad, check_control)
    bad = copy.deepcopy(data["refinements"][0]["complete_coupled_control"])
    bad["singleton_origin"] = True
    bad_case("signed L2 nonsingleton countercontrol relabelled", bad, check_control)
    sources = (Path(__file__), HERE / "verify_signed_second_image.py", HERE / "verify_second_origin_image.py",
               HERE / "verify_signed_coupled_rank.py", HERE / "verify_colored_graph_rank.py", HERE / "verify_first_image_rank.py",
               HERE / "verify_coupled_image_rank.py", HERE / "verify_coupled_universal_rank.py", HERE / "verify_left_rank.py",
               HERE / "verify_coverage.py", HERE / "RESULTS.md", HERE / "PREREGISTRATION.md")
    receipt = {"verified": True, "status": data["status"], "validation": result,
               "signed_L2_color1_template_refuted": data["status"] == "exact_infeasible", "color2_tested": False,
               "complete_graph_cases": len(data["complete_cases"]), "candidate_counterexamples": len(data["refinements"]),
               "complete_coupled_controls": len(data.get("complete_coupled_controls", ())),
               "all_onset_exclusion_proved": False, "representatives_closed": [],
               "negative_controls_rejected": len(negatives), "negative_controls": negatives,
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {"signed_second_refinement.json": hashlib.sha256((HERE / "signed_second_refinement.json").read_bytes()).hexdigest()}}
    (HERE / "signed_second_refinement_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: receipt[k] for k in ("verified", "status", "validation", "complete_graph_cases",
                                            "candidate_counterexamples", "negative_controls_rejected")}))


if __name__ == "__main__":
    main()
