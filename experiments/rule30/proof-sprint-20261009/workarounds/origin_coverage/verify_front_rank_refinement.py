from __future__ import annotations

import copy
import hashlib
import json
from itertools import product
from pathlib import Path

from verify_coverage import reject
from verify_left_rank import sig
from verify_moving_front import high
from verify_front_word_rank import recognizer, product_graph
from verify_second_origin_image import machine, member, START, FINAL
from verify_coupled_image_rank import domain, scope
from verify_coupled_universal_rank import check_control
from verify_first_image_rank import image_product, farkas, refinements, potentials

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def words(data):
    residue = data["residue"]
    language = machine()
    assert residue in range(4)
    for c in data["basis"] + data["refinements"]:
        u = tuple(c["word"])
        row = sig(tuple(reversed(u)))
        assert len(u) >= 9 and row.bit_length() % 4 == residue
        assert high(row) == (275, 379, 19, 123)[residue]
        assert member(language, tuple(reversed(u)))


def main():
    base = {case: image_product(*case, language=machine(), endpoints=(START, FINAL)) for case in product(range(2), repeat=3)}
    results, saved = [], {}
    for residue in range(4):
        data = json.loads((HERE / f"front_rank_result_{residue}.json").read_text())
        for name, digest in data["source_sha256"].items():
            assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
        scope(data)
        assert data["residue"] == data["recognizer"]["residue"] == residue
        recognizer(data["recognizer"])
        words(data)
        cones, stable, pred, edges = domain(data)
        graphs = {case: product_graph(g, data["recognizer"], case[0]) for case, g in base.items()}
        refinements(data, cones, stable, pred, graphs)
        for c in data.get("complete_coupled_controls", ()):
            check_control(c)
        if data["status"] == "exact_infeasible":
            assert data["producer_all_word_descent"] is False
            outcome = farkas(data, cones, stable, pred, graphs)
        else:
            assert data["status"] == "exact_feasible" and data["producer_all_word_descent"] is True
            outcome = {"all_word_descent_cases": potentials(data, cones, stable, pred, graphs)}
        results.append({"residue": residue, "status": data["status"], "validation": outcome,
                        "basis_words": len(data["basis"]), "live_cycles": len(data["live_cycles"]),
                        "candidate_counterexamples": len(data["refinements"]),
                        "complete_coupled_controls": len(data.get("complete_coupled_controls", ()))})
        saved[residue] = data, cones, stable, pred, graphs
    negatives = []

    def bad_case(name, bad, check):
        reject(check, bad)
        negatives.append(name)

    for residue in range(4):
        data, cones, stable, pred, graphs = saved[residue]
        if data["status"] == "exact_infeasible":
            bad = copy.deepcopy(data)
            bad["witness"][0]["weight"] = "0"
            bad_case(f"clock{residue} positive Farkas multiplier erased", bad,
                     lambda d: farkas(d, cones, stable, pred, graphs))
        else:
            bad = copy.deepcopy(data)
            bad["descent_certificates"].pop()
            bad_case(f"clock{residue} complete descent case omitted", bad,
                     lambda d: potentials(d, cones, stable, pred, graphs))
    data, cones, stable, pred, graphs = next(value for value in saved.values() if value[0]["live_cycles"])
    bad = copy.deepcopy(data)
    bad["live_cycles"][0]["base"][-1] ^= 1
    bad_case("pump closes wrong actual-front recognizer state", bad, lambda d: farkas(d, cones, stable, pred, graphs))
    bad = copy.deepcopy(data)
    bad["residue"] = (bad["residue"] + 1) % 4
    bad_case("counterword promoted to another invariant clock", bad, words)
    bad = copy.deepcopy(data)
    bad["refinements"][0]["difference"] = "0"
    bad_case("exact fitted-rank countergain erased", bad, lambda d: refinements(d, cones, stable, pred, graphs))
    bad = copy.deepcopy(data)
    bad["all_onset_exclusion_proved"] = True
    bad_case("front-domain rank template result promoted to exclusion", bad, scope)
    bad = copy.deepcopy(data["refinements"][0]["complete_coupled_control"])
    bad["right_rows_hex"][1] = "0x0"
    bad_case("fitted-rank complete lawful right tail discarded", bad, check_control)
    bad = copy.deepcopy(data["refinements"][0]["complete_coupled_control"])
    bad["singleton_origin"] = True
    bad_case("fitted-rank finite control relabelled actual singleton", bad, check_control)
    sources = (Path(__file__), HERE / "verify_front_word_rank.py", HERE / "verify_moving_front.py", HERE / "verify_first_image_rank.py",
               HERE / "verify_second_origin_image.py", HERE / "verify_coupled_image_rank.py", HERE / "verify_coupled_universal_rank.py",
               HERE / "verify_left_rank.py", HERE / "verify_coverage.py", HERE / "RESULTS.md", HERE / "PREREGISTRATION.md")
    receipt = {"verified": True, "results": results,
               "nonnegative_front_domain_templates_refuted": all(r["status"] == "exact_infeasible" for r in results),
               "all_word_nonnegative_rank_proved": all(r["status"] == "exact_feasible" for r in results),
               "all_onset_exclusion_proved": False, "representatives_closed": [], "signed_front_domain_template_refuted": False,
               "negative_controls_rejected": len(negatives), "negative_controls": negatives,
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {f"front_rank_result_{r}.json": hashlib.sha256((HERE / f"front_rank_result_{r}.json").read_bytes()).hexdigest() for r in range(4)}}
    (HERE / "front_rank_refinement_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: receipt[k] for k in ("verified", "results", "negative_controls_rejected")}))


if __name__ == "__main__":
    main()
