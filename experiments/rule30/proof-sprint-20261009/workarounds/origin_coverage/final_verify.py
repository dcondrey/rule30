from __future__ import annotations

import json
import subprocess
from pathlib import Path

from snapshot_gate import gate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def verified_receipt(name):
    data = json.loads((HERE / name).read_text())
    assert data["verified"]
    for relative, expected in data["source_sha256"].items():
        assert gate.digest(ROOT / relative) == expected, ("changed proof source", relative)
    for relative, expected in data["artifact_sha256"].items():
        assert gate.digest(HERE / relative) == expected, ("changed proof artifact", relative)
    return data


def main():
    previous = verified_receipt("verification.json")
    events = verified_receipt("origin_events_verification.json")
    streams = verified_receipt("stream_challenge_verification.json")
    defects = verified_receipt("origin_defects_verification.json")
    outgoing = verified_receipt("outgoing_drive_verification.json")
    left_rank = verified_receipt("left_rank_verification.json")
    coupled_rank = verified_receipt("coupled_image_rank_verification.json")
    signed_rank = verified_receipt("signed_coupled_rank_verification.json")
    signed_class = verified_receipt("signed_refinement_verification.json")
    first_origin = verified_receipt("free_origin_image_verification.json")
    first_rank = verified_receipt("first_image_verification.json")
    deep_color = verified_receipt("deep_color_verification.json")
    colored_rank = verified_receipt("colored_graph_verification.json")
    second_origin = verified_receipt("second_origin_image_verification.json")
    second_rank = verified_receipt("second_image_ipm_verification.json")
    signed_second = verified_receipt("signed_second_image_verification.json")
    recovered = verified_receipt("potential_face_verification.json")
    ancestry = verified_receipt("free_left_reachability_verification.json")
    front = verified_receipt("moving_front_verification.json")
    front_words = verified_receipt("front_word_verification.json")
    front_class = verified_receipt("front_graph_verification_1.json")
    front_origins = verified_receipt("front_counter_origins_verification.json")
    third_guard = verified_receipt("third_guard_verification.json")
    third_rank = verified_receipt("third_guard_rank_verification.json")
    third_origins = verified_receipt("third_guard_counter_origins_verification.json")
    two_carry = verified_receipt("two_carry_verification.json")
    carry_width = verified_receipt("carry_width_verification.json")
    additions = (signed_class, first_origin, first_rank, deep_color, colored_rank, second_origin, second_rank, signed_second, recovered,
                 ancestry, front, front_words, front_class, front_origins, third_guard, third_rank, third_origins, two_carry, carry_width)
    for new_receipt in additions:
        assert new_receipt["all_onset_exclusion_proved"] is False and new_receipt["representatives_closed"] == []
    assert signed_class["signed_template_refuted_on_L0_one_guard_lower_bound_domain"]
    assert first_origin["necessary_all_onset_first_image_proved"] and first_origin["first_image_proper"]
    assert first_rank["nonnegative_first_image_birth_rank_refuted"]
    assert deep_color["all_onset_color_by_parity_proved"]
    assert colored_rank["all_word_colored_rank_proved"] is False
    assert all(c["status"] == "exact_infeasible" for c in colored_rank["colors"])
    assert second_origin["necessary_all_onset_second_image_proved"] and second_origin["second_image_proper"]
    assert second_rank["nonnegative_L2_color1_birth_rank_refuted"] and second_rank["color2_refuted"] is False
    assert signed_second["signed_L2_uniform_all_word_lower_bound_proved"]
    assert signed_second["validation"]["universal_descent"] is False
    assert recovered["recovered_point_all_original_inequalities_proved"] and recovered["validation"]["universal_descent"] is False
    assert ancestry["exact_finite_predecessor_DAGs_proved"] and ancestry["current_signed_counterwords_free_origin_reachable"] is False
    assert front["all_onset_necessary_actual_front_entry_proved"] and front["signature_front_formula_all_lengths_proved"]
    assert front_words["complete_actual_front_word_recognizers_proved"] and front_words["color2_tested"] is False
    assert all("gain" in trial["validation"] for trial in front_words["results"])
    assert front_class["residue"] == 1 and front_class["nonnegative_actual_front_component_template_refuted"]
    assert front_class["signed_actual_front_component_template_refuted"] is False and front_class["exact_farkas"]["bound"] == "-1"
    assert front_origins["all_selected_controls_have_unique_singleton_clocks_proved"]
    assert front_origins["every_selected_word_excluded_from_actual_singleton_left"] and front_origins["every_selected_control_excluded_from_actual_singleton_state"]
    assert third_guard["all_onset_necessary_third_guard_condition_proved"]
    assert third_guard["signed_countercontrols_surviving"] == 0 and third_guard["farkas_transition_controls_surviving"] == 3
    assert third_rank["third_carry_normalization_zero_acceptance_proved"] and len(third_rank["results"]) == 4
    assert third_origins["every_selected_word_excluded_from_actual_singleton_left"] and third_origins["every_selected_control_excluded_from_actual_singleton_state"]
    assert two_carry["variables"] == 33836 and two_carry["exact_inequalities"] == 37996
    assert two_carry["all_word_lower_bound"] == "0" and two_carry["universal_descent"] is False
    assert two_carry["counter_gain"] == "2" and two_carry["counter_unique_singleton_clock"] == 73
    assert two_carry["counter_excluded_from_actual_singleton_left"] and two_carry["counter_excluded_from_actual_singleton_right"]
    assert carry_width["local_projection_transitions"] == 3840 and carry_width["finite_basis_words"] == 364
    assert carry_width["complete_pump_cycles"] == 346 and carry_width["negative_controls_rejected"] == 13
    assert [c["status"] for c in carry_width["results"]] == ["exact_feasible"] * 4
    assert [c["variables"] for c in carry_width["results"]] == [2156, 4268, 8492, 16940]
    assert [c["exact_inequalities"] for c in carry_width["results"]] == [14179, 16291, 20515, 28963]
    transfer = carry_width["counter_validation"]
    assert transfer["unique_singleton_clock"] == 53 and transfer["word_length"] == 27
    assert all(c["this_point_rejected"] for c in transfer["all_width_exact_gains"])
    assert transfer["counter_excluded_from_actual_singleton_left"] and transfer["counter_excluded_from_actual_singleton_right"]
    assert coupled_rank["nonnegative_image_domain_birth_rank_refuted"]
    assert coupled_rank["exact_farkas"]["bound"] == "-1"
    assert signed_rank["validation"]["universal_lower_bound_proved"]
    for receipt in (coupled_rank, signed_rank):
        assert receipt["all_onset_exclusion_proved"] is False and receipt["representatives_closed"] == []
    superseded = json.loads((HERE / "coupled_universal_rank_superseded.json").read_text())
    assert superseded["status"] == "superseded_by_independently_verified_exact_subset_refutation"
    assert superseded["all_onset_exclusion_proved"] is False and superseded["representatives_closed"] == []
    for name, expected in superseded["artifact_sha256"].items():
        assert gate.digest(HERE / name) == expected
    for filename, expected_status in (("second_image_simplex_superseded.json", "superseded_by_independently_replayed_exact_same_model_refutation"),
                                      ("signed_second_z3_superseded.json", "superseded_by_proved_actual_origin_domain_repair")):
        retired = json.loads((HERE / filename).read_text())
        assert retired["status"] == expected_status
        if filename == "signed_second_z3_superseded.json":
            assert retired["solver_outcome"] is None
            assert retired["termination_exit_code"] == 143
        else:
            assert retired["simplex_terminal_optimizer_outcome_claimed"] is False and retired["refuted_color"] == 1
        assert retired["all_onset_exclusion_proved"] is False and retired["representatives_closed"] == []
        for name, expected in retired["artifact_sha256"].items():
            assert gate.digest(HERE / name) == expected
    cut_retired = json.loads((HERE / "front_rank_cut_superseded.json").read_text())
    assert cut_retired["status"] == "superseded_by_complete_actual_front_case_constraints"
    assert cut_retired["small_exact_probe_solver_outcome"] is None and cut_retired["small_exact_probe_exit_code"] == 143
    assert cut_retired["all_onset_exclusion_proved"] is False and cut_retired["representatives_closed"] == []
    for name, expected in cut_retired["artifact_sha256"].items():
        assert gate.digest(HERE / name) == expected
    assert events["all_onset_exclusion_proved"] is False and events["representatives_closed"] == []
    assert streams["all_onset_exclusion_proved"] is False and streams["representatives_closed"] == []
    assert defects["all_onset_exclusion_proved"] is False and defects["representatives_closed"] == []
    assert outgoing["all_onset_exclusion_proved"] is False and outgoing["representatives_closed"] == []
    assert left_rank["all_onset_exclusion_proved"] is False and left_rank["representatives_closed"] == []
    assert left_rank["Phi_positive_strict_descent_proved"] and left_rank["all_onset_necessary_Phi_zero_entry_proved"]
    assert left_rank["all_finite_left_mortality_proved"] is False
    assert left_rank["canonical_singleton_free_Phi_zero_invariance_proved"]
    assert left_rank["strict_Phi_rank_positive_on_canonical_singleton_orbits"] is False
    frozen = json.loads((HERE / "frozen_input.json").read_text())
    snapshot = Path(frozen["snapshot"])
    checks = json.loads((HERE / "seven_checkers.json").read_text())
    assert checks["verified"] and checks["snapshot"] == str(snapshot)
    assert len(checks["checks"]) == 7 and all(check["exit_code"] == 0 for check in checks["checks"])
    old_checks = json.loads((ROOT / "experiments/rule30/p3-regeneration-transfer/query-restricted/consumer_final_verification.json").read_text())["checks"]
    for actual, old in zip(checks["checks"], old_checks):
        assert actual["command"] == old["command"]
        assert actual["receipt_sha256"] == gate.digest(snapshot / old["receipt"])
    landing = json.loads((HERE / "snapshot_landing.json").read_text())
    assert landing["verified"] and landing["snapshot"] == str(snapshot)
    live = json.loads((ROOT / "research_snapshot_verification.json").read_text())
    database_hash = gate.digest(ROOT / "data/research-metadata/rule30_research_db.jsonl")
    assert live["verified"] and live["database_sha256"] == database_hash == landing["database_sha256"]
    derived = set(landing["outputs"])
    for relative, expected in frozen["input_sha256"].items():
        if relative not in derived:
            assert gate.digest(ROOT / relative) == expected, ("source changed after freeze", relative)
    protection = gate.protection()
    original = ROOT / "experiments/rule30/proof-sprint-20261009/workarounds/original_returns"
    original_receipt = json.loads((original / "final_verification.json").read_text())
    assert original_receipt["verified"]
    for relative, expected in original_receipt["receipt_sha256"].items():
        assert gate.digest(original / relative) == expected, ("changed original-returns evidence", relative)
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    assert head == frozen["head"], "head changed after freeze; reconcile the landing"
    subprocess.run(["git", "diff", "--check"], cwd=ROOT, check=True)
    catalog = json.loads((HERE / "catalog_receipt.json").read_text())
    foreign = json.loads((HERE / "foreign_landing_resolution.json").read_text())
    assert foreign["retained_head"] == head
    names = ("RESULTS.md", "PREREGISTRATION.md", "verification.json", "relay_rewrite.json",
             "finite_bridge.json", "left_completion.json", "origin_events.json",
             "origin_events_verification.json", "seven_checkers.json", "snapshot_landing.json",
             "stream_challenge.py", "stream_challenge.json", "stream_challenge_verification.json",
             "verify_stream_challenge.py", "foreign_landing_resolution.json", "catalog_records.py",
             "origin_defects.py", "verify_origin_defects.py", "origin_defects.json", "origin_defects_verification.json",
             "outgoing_drive.py", "verify_outgoing_drive.py", "outgoing_drive.json", "outgoing_drive_verification.json",
             "left_guard.py", "left_guard.json", "left_rank.py", "left_rank.json", "verify_left_rank.py", "left_rank_verification.json",
             "coupled_birth_rank.py", "coupled_universal_rank.py", "verify_coupled_universal_rank.py",
             "coupled_image_rank.py", "coupled_image_rank.json", "verify_coupled_image_rank.py", "coupled_image_rank_verification.json",
             "coupled_universal_rank_superseded.json", "signed_coupled_rank.py", "signed_coupled_rank.json",
             "verify_signed_coupled_rank.py", "signed_coupled_rank_verification.json",
             "signed_refinement.py", "signed_refinement.json", "verify_signed_refinement.py", "signed_refinement_verification.json",
             "free_origin_image.py", "free_origin_image.json", "verify_free_origin_image.py", "free_origin_image_verification.json",
             "first_image_rank.py", "first_image_refinement.py", "first_image_refinement.json", "verify_first_image_rank.py", "first_image_verification.json",
             "deep_color.py", "deep_color.json", "verify_deep_color.py", "deep_color_verification.json",
             "colored_image_rank.py", "colored_image_rank.json", "colored_graph_refinement.py", "colored_graph_refinement.json",
             "verify_colored_graph_rank.py", "colored_graph_verification.json", "second_origin_image.py", "second_origin_image.json",
             "verify_second_origin_image.py", "second_origin_image_verification.json", "second_image_ipm_probe.py", "second_image_ipm_probe.json",
             "verify_second_image_ipm.py", "second_image_ipm_verification.json", "second_image_simplex_superseded.json",
             "signed_second_image.py", "signed_second_image.json", "verify_signed_second_image.py", "signed_second_image_verification.json",
             "potential_face.py", "signed_second_refinement.py", "verify_signed_second_refinement.py", "signed_second_z3_probe.py",
             "face_candidate.py", "potential_face_candidate_4.json", "verify_face_candidate.py", "potential_face_verification.json",
             "free_left_reachability.py", "free_left_reachability.json", "verify_free_left_reachability.py", "free_left_reachability_verification.json",
             "moving_front.py", "moving_front.json", "verify_moving_front.py", "moving_front_verification.json",
             "front_word_rank.py", "front_word_rank.json", "verify_front_word_rank.py", "front_word_verification.json",
             "front_rank_refinement.py", "front_rank_exact.py", "front_graph_refinement.py", "signed_second_z3_superseded.json",
             "front_graph_result_1.json", "verify_front_graph_rank.py", "front_graph_verification_1.json",
             "front_counter_origins.py", "front_counter_origins.json", "front_origin_defect_depths.json", "verify_front_counter_origins.py", "front_counter_origins_verification.json",
             "front_rank_cut_superseded.json",
             "THREE_GUARD_PREREGISTRATION.md", "THREE_GUARD_ORIGINS_PREREGISTRATION.md",
             "third_guard.py", "third_guard.json", "verify_third_guard.py", "third_guard_verification.json",
             "third_guard_rank.py", "third_guard_rank.json", "verify_third_guard_rank.py", "third_guard_rank_verification.json",
             "third_guard_counter_origins.py", "third_guard_counter_origins.json", "verify_third_guard_counter_origins.py", "third_guard_counter_origins_verification.json",
             "TWO_CARRY_PREREGISTRATION.md", "two_carry_rank.py", "two_carry_rank.json", "two_carry_validate.py", "two_carry_validation.json", "verify_two_carry_rank.py", "two_carry_verification.json", "third_guard_complete_input_1.json",
             "CARRY_WIDTH_PREREGISTRATION.md", "CARRY_WIDTH_VALIDATION_PREREGISTRATION.md", "CARRY_COUNTERTRANSFER_PREREGISTRATION.md",
             "carry_width.py", "carry_width.json", "carry_width_input.json", "carry_width_validate.py", "carry_width_validation.json", "verify_carry_width.py", "carry_width_verification.json", "two_carry_refinement_failure.json",
             "snapshot_gate.py", "final_verify.py")
    receipt = {"verified": True, "retained_head": head, "all_onset_exclusion_proved": False,
               "representatives_closed": [],
               "open_obligation": "For every T retain complete H_T and an infinitely compatible hypothetical0011 tail. Canonical cores are Phi-zero, necessarily enter the44-control image and actual predecessor prefix, and lie in proper origin images L1,L2. Complete ancestor DAGs exclude both saved27- and28-letter signed counterwords from every free origin. The actual nine-cell front supplies a proved all-onset clock predicate and four invariant components. Both saved signed tables fail its necessary larger word domain at33- and34-letter finite controls. A complete2456-row exact Farkas sum refutes nonnegative birth weights there at clock1. But all44 selected finite words and202 right controls fail their unique complete actual singleton origins through clock1881, defeating promotion of these results to actual-origin rank impossibility. Signed or history-aware ranks and stronger exact origin induction remain admissible. Prove uniform lower bound and universal origin-compatible birth progress, an adequate response window or direct contradiction retaining every H, full left word, full lawful right evolution, origin equation and clock. All three exclusions remain open; numerical errors and broader-domain refutations prove no goal impossibility, and the unchanged209-block theorem supplies no singleton coverage.",
               "proved_subclaims": ["exact finite-tail rewrite retaining the complete evolving tail",
                                    "finite-window exclusion bridge",
                                    "exact seven inverse columns and depth-fourteen event fault",
                                    "all-onset necessary A0-entry and response-change deadlines",
                                    "depth-twenty-one absolute-head and event-difference identity",
                                    "exact paired inverse-stream transition",
                                    "all-phase finite head-window endpoint theorem",
                                    "free A0 streams and event deadlines alone do not force a response window",
                                    "legal head births reset the first three cells to 111 and forbid 010",
                                    "all-onset necessary entry and return deadlines for the birth-reset set",
                                    "existing finite-origin reduction validated with complete singleton histories",
                                    "exact outgoing-drive factorization without XOR faults for arbitrary complete finite tails",
                                    "exact A0-strengthened homogeneous left prefix and four-step core duality",
                                    "strict positive-Phi defect descent and all-finite-core zero-defect entry",
                                    "all-time canonical-singleton Phi=0 under every free center history; the positive-Phi rank is inert on singleton orbits",
                                    "conditional all-onset singleton exclusion from a uniformly bounded-below lawful-birth rank",
                                    "necessary all-onset coupled entry into the 44-control image and actual predecessor-head left-prefix domain",
                                    "uniform all-length lower bound for the saved signed ordered coupled table, despite25 negative weights",
                                    "necessary all-time canonical membership in proper exact free-origin images L1 and L2",
                                    "all-length signature width and invariant deep color determined by onset parity",
                                    "uniform all-word lower bound-1 for a concrete signed L2 color1 table with four negative weights",
                                    "complete all-finite-history predecessor DAGs exclude both saved signed counterwords from any free or singleton origin",
                                    "actual singleton nine-cell front gives all-onset necessary phase entry and an all-length signature-front formula",
                                    "complete suffix-length front recognizers and their equivalent finite quotients",
                                    "four invariant absolute-clock components may use independent rank tables",
                                    "all44 new selected finite words and202 controls fail their unique actual singleton origins through clock1881"],
               "rejected_candidates": ["relay-fault integer descent",
                                       "repeated seven-column phase-three pin",
                                       "iteration of the depth-fourteen Rule 30 event formula at depth twenty-one",
                                       "six-change-difference spatial summary",
                                       "all-time complementation of the finite seed-38/seed-59 head prefixes",
                                       "adjacent zero inverse-block exclusion",
                                       "finite autonomous machine obtained from the local pair alphabet",
                                       "structural and event-deadline-only window coverage",
                                       "seven adjacent zero inverse blocks are impossible on legal finite tails",
                                       "triggered three-one head run gives a permanent latch",
                                       "legal birth gaps are at least seven blocks",
                                       "complete inverse-defect and center-error vectors are componentwise equal",
                                       "fixed prefix offsets satisfy the stated same-drive fault normalization",
                                       "a birth's first outgoing boundary word may be repeated without a proof",
                                       "normalized guarded left-core length decreases",
                                       "three accepted Phi-flat macros cannot change the first branch",
                                       "a nonnegative weighted strict nonzero-letter-count rank on the two-macro zero-defect domain",
                                       "fixed seven-cell offsets and nonnegative running-four-bit birth weights on every finite coupled pair, even after mandatory image entry",
                                       "the first specific signed bounded-below table satisfies universal birth descent",
                                       "signed running-four-bit additive birth ranks on the stated L0 one-guard lower-bound domain",
                                       "every Phi-zero core is reachable from a complete free left origin",
                                       "nonnegative additive ranks on the exact first-origin image, even with separate invariant colors",
                                       "nonnegative color1 additive ranks on the exact second-origin image",
                                       "the first specific signed L2 color1 table satisfies universal birth descent on L2",
                                       "both saved signed tables satisfy descent on the necessary actual nine-cell front word domain",
                                       "nonnegative additive birth weights on the necessary actual-front clock1 word domain"],
               "independent_local_transition_checks": previous["local_transitions"],
               "substantive_negative_controls_rejected": sum(receipt["negative_controls_rejected"]
                                                            for receipt in (previous, events, streams, defects, outgoing, left_rank,
                                                                            coupled_rank, signed_rank, *additions)),
               "restricted_pin_validation": previous["restricted_pin_check"],
               "new_spatial_validation": events["spatial_identity"],
               "legal_spatial_witnesses": events["legal_cases"],
               "origin_clock_window_controls": len(events["window_controls"]),
               "paired_stream_validation": streams["spatial_block_assignments"],
               "all_phase_window_controls": streams["all_phase_window_controls"],
               "joint_zero_witnesses": streams["legal_cases"],
               "nonconstant_legal_windows": streams["nonconstant_legal_windows"],
               "free_stream_negative_control": streams["free_stream_negative_control"],
               "legal_birth_reset_validation": defects["pulse_constraint"],
               "birth_return_reduction": {"requires_infinite_center_compatibility": True,
                                          "first_reset_bound": "7*floor((T+7)/4)",
                                          "successive_reset_bounds": "b+3<=b'<=4*b+3*C",
                                          "full_state_rank_proved": False},
               "origin_defect_controls": defects["origin_defect_controls"],
               "legal_seven_zero_counterexample": defects["legal_zero_rectangle"],
               "birth_clock_counterexamples": defects["legal_event_counterexamples"],
               "outgoing_drive_validation": outgoing["local_transfer_cones"],
               "prefix_offset_refutation": outgoing["prefix_potential_refutation"],
               "internal_drive_repetition_refutation": outgoing["birth_specialization"],
               "complete_controller_controls": outgoing["complete_cascade_controls"],
               "left_core_rank_validation": {key: left_rank[key] for key in ("carry_local_cases", "left_guard_cones",
                                             "potential_states", "potential_edges", "strictness_augmented_states", "finite_census")},
               "all_onset_zero_defect_entry": {"proved_necessary_condition": True,
                                               "universal_rank": "Phi counts eleven padded-dual BAD trigrams",
                                               "canonical_entry_time": 0,
                                               "positive_Phi_rank_inert_on_singleton_orbits": True,
                                               "zero_defect_mortality_proved": False},
               "canonical_free_zero_invariant": left_rank["free_step_zero_invariant"],
               "left_core_origin_controls": left_rank["complete_origin_controls"],
               "flat_change_controls": left_rank["flat_change_controls"],
               "nonnegative_coupled_rank_refutation": {key: coupled_rank[key] for key in
                     ("image_controls", "prefix_edges", "exact_farkas", "candidate_counterexamples", "complete_coupled_controls")},
               "signed_coupled_rank_validation": signed_rank["validation"],
               "signed_L0_template_refutation": signed_class["exact_farkas"],
               "exact_signed_counterword_origin_exclusions": ancestry["controls"],
               "actual_front_all_onset_necessary_entry": {key: front[key] for key in
                    ("all_onset_necessary_actual_front_entry_proved", "signature_front_formula_all_lengths_proved",
                     "four_macro_clock_components_invariant", "original_rule_front_local_states", "complete_five_letter_seed_orbits")},
               "saved_signed_front_domain_tests": front_words["results"],
               "all_onset_necessary_lawful_third_guard": {key: third_guard[key] for key in
                    ("all_onset_necessary_third_guard_condition_proved", "five_cell_cones_checked", "complete_controls_replayed", "signed_countercontrols_surviving", "farkas_transition_controls_surviving")},
               "saved_signed_three_guard_domain_tests": third_rank["results"],
               "third_guard_countercontrols_full_origin_excluded": third_origins["every_selected_control_excluded_from_actual_singleton_state"],
               "two_carry_finite_candidate_bound_and_counter": {key: two_carry[key] for key in
                    ("variables", "exact_inequalities", "all_word_lower_bound", "finite_basis_words", "complete_pump_cycles",
                     "counterword_length", "counter_gain", "counter_unique_singleton_clock", "counter_excluded_from_actual_singleton_left", "counter_excluded_from_actual_singleton_right", "universal_descent")},
               "projected_carry_finite_candidates_and_counter": {key: carry_width[key] for key in
                    ("local_projection_transitions", "finite_basis_words", "complete_pump_cycles", "results", "counter_validation")},
               "nonnegative_actual_front_clock1_template_refutation": front_class["exact_farkas"],
               "new_decisive_controls_full_origin_exclusions": {key: front_origins[key] for key in
                     ("decisive_words", "decisive_controls", "maximum_unique_clock", "minimum_front_width_detecting_selected_defects",
                      "maximum_front_width_detecting_selected_defects",
                      "every_selected_word_excluded_from_actual_singleton_left", "every_selected_control_excluded_from_actual_singleton_state")},
               "exact_origin_images": [{key: item[key] for key in
                     ("machine_states", "machine_edges", "missing_core", "canonical_origin_core_controls")}
                     for item in (first_origin, second_origin)],
               "all_onset_deep_color_and_width": {key: deep_color[key] for key in
                     ("signature_width_all_lengths_proved", "macro_deep_color_invariance_proved", "all_onset_color_by_parity_proved")},
               "colored_first_image_template_refutations": colored_rank["colors"],
               "nonnegative_second_image_color1_refutation": second_rank["exact_farkas"],
               "signed_second_image_validation": signed_second["validation"],
               "recovered_signed_second_image_validation": recovered["validation"],
               "large_rank_solver": {"status": superseded["status"], "optimizer_outcome_claimed": False},
               "exploratory_unsat_used_as_proof": defects["exploratory_unsat_used_as_proof"],
               "original_returns_evidence_unchanged": True,
               "existing_checkers_passed": len(checks["checks"]), "live_snapshot_verified": True,
               "frozen_snapshot": str(snapshot), "catalog_records": catalog["records"],
               "database_sha256": database_hash, "git_diff_check": True,
               **protection, "receipt_sha256": {name: gate.digest(HERE / name) for name in names}}
    receipt["open_obligation"] += " Infinite compatibility also necessarily imposes a third left macro with the head forced by mu(p mod32). Both saved signed tables fail this larger three-guard domain, but all four new finite controls fail their unique complete singleton origins. New tables and stronger origin induction remain admissible."
    receipt["proof_checkers_passed"] = 8 + len(additions)
    (HERE / "final_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({key: receipt[key] for key in ("verified", "all_onset_exclusion_proved", "representatives_closed", "substantive_negative_controls_rejected", "existing_checkers_passed", "protected_files", "original_returns_evidence_unchanged")}))


if __name__ == "__main__":
    main()
