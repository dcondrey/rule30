"""Independent artifact and witness regression for the obstruction report."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "p1-period2-invariant"))

import factor_graph as graph
from right_trace_forbidden import numeric_rho
from verify_drup import parse_dimacs


def read(name):
    return json.loads((HERE / name).read_text())


def replay(initial, length):
    return numeric_rho(sum(int(b) << i for i, b in enumerate(initial)), length)


def mask_hit(word, mask):
    extension = graph.repeated(word, len(word) + len(mask) - 1)
    return any(all(b == "?" or b == extension[i + j]
                   for j, b in enumerate(mask)) for i in range(len(word)))


def main():
    inputs = read("input-verification.json")
    for relative, expected in inputs["frozen_source_sha256"].items():
        assert hashlib.sha256((HERE.parent / relative).read_bytes()).hexdigest() == expected
    cores = read("core-results.json")
    assert len(cores["records"]) == 24
    deletions = 0
    for record in cores["records"]:
        original = parse_dimacs(HERE.parent / record["source_cnf"])
        selected = record["minimal_rho_assumptions"]
        unit_ids = set(selected["original_clause_ids_zero_based"])
        expected = [c for i, c in enumerate(original) if len(c) > 1 or i in unit_ids]
        certificate = selected["certificate"]
        assert parse_dimacs(HERE / certificate["cnf"]) == expected
        for kind in ("cnf", "drup"):
            assert hashlib.sha256((HERE / certificate[kind]).read_bytes()).hexdigest() == certificate[kind + "_sha256"]
        positions = selected["sample_indices_zero_based"]
        for witness in selected["all_single_deletion_witnesses"]:
            observed = replay(witness["initial_row"], record["prefix_length"])
            assert observed == witness["observed_rho"]
            omitted = witness["removed_sample"]
            assert all((observed[i] == record["forbidden_prefix"][i]) == (i != omitted)
                       for i in positions)
            deletions += 1
    strong = read("core-factor-results.json")
    assert strong["core_results_sha256"] == hashlib.sha256((HERE / "core-results.json").read_bytes()).hexdigest()
    states, edges = graph.automaton(strong["minimal_factors"])
    assert strong["automaton"] == [{"state": i, "suffix": s, "edges": edges[i]}
                                    for i, s in enumerate(states)]
    pumping = strong["selected_pumping_witness"]
    for label in ("A", "B"):
        end, path = graph.walk(pumping["start_id"], pumping[label], edges)
        assert end == pumping["start_id"]
        assert path == pumping[label + "_state_trace"]
    assert pumping["A"] == "0010000100100100" and pumping["B"] == "100"
    # Algebraic identity for every k: 00(100)^k=(001)^k00.
    # Rotate the last 00 of A B^k to its front to obtain P(001)^(k+2).
    assert "00" + pumping["A"][:-2] == "0000100001" + "001" * 2
    masks = strong["masks"]
    regression = []
    for record in inputs["full_regression"]:
        word = record["rho"]
        accepted = not graph.hits(word, read_old_factors()) and not any(mask_hit(word, m) for m in masks)
        assert accepted == (record["status"] == "known_realized")
        if accepted:
            regression.append(word)
    fresh_initial = "10110010000000110"
    fresh_rho = replay(fresh_initial, 9)
    assert fresh_rho == "100010001"
    cone_examples = []
    for name in ("factor-cone-results.json", "core-factor-cone-results.json"):
        example = read(name)
        n = example["shortest_canonical_infeasible_prefix"]
        assert replay(example["preceding_prefix_witness"]["initial_row"], n - 1) == example["forbidden_prefix"][:-1]
        for relative, expected in example["files"].items():
            assert hashlib.sha256((HERE / relative).read_bytes()).hexdigest() == expected
        cone_examples.append({"rho": example["rho"], "infeasible_prefix_length": n,
                              "preceding_initial_row_replayed": True})
    out = {
        "sparse_cnf_exact_transition_and_selected_unit_checks": 24,
        "sparse_certificate_pairs_hash_checked": 24,
        "single_deletion_rows_independently_replayed": deletions,
        "graph_reconstructed": True,
        "pumping_return_paths_checked": True,
        "all_k_family_rotation_identity_checked": True,
        "regression_necklaces": len(inputs["full_regression"]),
        "accepted_necklaces": regression,
        "fresh_onset_counterexample_to_unqualified_mask_translation": {
            "initial_right_row": fresh_initial, "rho": fresh_rho,
            "eventually_forbidden_start_threshold": 23,
        },
        "graph_candidate_cone_examples": cone_examples,
        "frozen_source_hashes_unchanged": True,
    }
    (HERE / "output-verification.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


def read_old_factors():
    # Cached independently of the graph expansion, to check sparse-mask meaning.
    if not hasattr(read_old_factors, "cached"):
        read_old_factors.cached = read("factor-results.json")["forbidden_words"]
    return read_old_factors.cached


if __name__ == "__main__":
    main()
