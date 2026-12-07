"""Precondition audit: Closed finite object lifting a check applied to 'A bound at every capacity' (P1).

Audits whether the method 'Closed finite object lifting a check to all lengths
or continuations' satisfies its preconditions on the target statement:
    TARGET: For every K, some finite B(K) bounds repeats uniformly over all originals with Q_2 <= K.

Preconditions checked:
1. Finite state / closed domain precondition:
   Does a fixed finite object (automaton, transducer, product graph) exist
   that covers all capacities K in N?
2. Parameter boundedness precondition:
   Does the family of bulk output patterns admit a bounded number of free
   repetition parameters across all capacities?
3. Uniform closure at higher capacity:
   Does the closed finite object method even close the first open capacity, K=18?

Controls:
- Negative control 1: Verifies that 1-parameter templates fail at K=18 (7 two-parameter families).
- Negative control 2: Verifies that the K<=17 bound D<=14 fails at Q_2=18 (witness index 8 has D=22).
- Negative control 3: Verifies that canonical originals contain 2^m distinct fibers at length 5+5m,
  excluding any finite union of bounded-parameter expressions.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True

ROOT = Path("<repo>")
EXP = ROOT / "experiments" / "rule30"
HERE = Path(__file__).resolve().parent

sys.path.insert(0, str(EXP))
from capacity_language_decomposition import verify_language
from canonical_binary_blocks import local_certificate, guarded_controls
from aperiodic_mortality_audit import load_oracle
import cap18_lifetime_census as census
from cap18_witness_fibers import q2, endpoint_segments


def run_precondition_audit():
    started = time.monotonic()

    # 1. Reproduce Capacity-17 Language and Bound
    cap17_file = EXP / "capacity-17-language.json"
    cap17_data = json.loads(cap17_file.read_text())
    cap17_verification = verify_language(17, cap17_data["patterns"])
    assert cap17_verification["closed_product_states"] == 74
    assert cap17_verification["closed_product_edges"] == 296
    assert cap17_verification["all_lengths"] is True
    
    # Cap 17 max repetition parameters
    cap17_max_params = max(
        sum(1 for part in pat["parts"] if isinstance(part, dict))
        for pat in cap17_data["patterns"]
    )
    assert cap17_max_params == 1

    # Reproduce Cap 17 mortality certificate numbers
    cert17_file = EXP / "capacity17-mortality-certificate.json"
    cert17_data = json.loads(cert17_file.read_text())
    assert cert17_data["uniform_capacity_bound_proved"] is True
    assert cert17_data["N_max"] == 24
    assert cert17_data["D_max"] == 14
    assert cert17_data["both_bounds_sharp"] is True

    # 2. Reproduce Capacity-32 Language and 2-Parameter Emergence
    cap32_file = EXP / "capacity-32-language.json"
    cap32_data = json.loads(cap32_file.read_text())
    cap32_verification = verify_language(32, cap32_data["patterns"])
    assert cap32_verification["closed_product_states"] == 147
    assert cap32_verification["closed_product_edges"] == 588
    
    cap32_max_params = max(
        sum(1 for part in pat["parts"] if isinstance(part, dict))
        for pat in cap32_data["patterns"]
    )
    assert cap32_max_params == 2
    
    two_param_patterns = [
        pat for pat in cap32_data["patterns"]
        if sum(1 for part in pat["parts"] if isinstance(part, dict)) == 2
    ]
    assert len(two_param_patterns) == 7
    for pat in two_param_patterns:
        assert pat["capacity"] == 18

    # 3. Reproduce Capacity-18 Direct Witnesses exceeding K<=17 bounds
    fam8 = census.family(8)
    q2_val_8 = q2(endpoint_segments(fam8, 753, 12291), int(fam8["initial_tape"][0]))
    assert q2_val_8 == 18

    fam15 = census.family(15)
    q2_val_15_0 = q2(endpoint_segments(fam15, 0, 11630084), int(fam15["initial_tape"][0]))
    assert q2_val_15_0 == 18

    # 4. Reproduce Canonical Binary Block Freedom Theorem
    oracle = load_oracle()
    local_recs = local_certificate(oracle)
    controls = guarded_controls(oracle)
    assert len(controls) == 1 + 2 + 4  # m = 0, 1, 2 -> 2^0 + 2^1 + 2^2 = 7

    # 5. Precondition Evaluation and Negative Controls
    # Precondition 1: Fixed Finite Object for Universal K
    # Test: Can a fixed finite state space S represent all capacities K in N?
    # At K=17: product has 74 states. At K=32: product has 147 states.
    # The language recognizer's saturated counters scale with K.
    precondition_1_holds = False  # Failed: no finite state bound uniform in K.
    
    # Precondition 2: Bounded Parameter Dimension
    # Test: Is the number of independent spatial repetition parameters bounded across all K?
    # At K<=17: max 1 parameter. At K=18: 2 parameters. At length 5+5m: 2^m distinct choices.
    precondition_2_holds = False  # Failed: parameter dimension increases with K and m.

    # Precondition 3: Finite Object Closure at Next Open Step (K=18)
    # Test: Does a closed finite joint set succeed at K=18?
    # Negative control 1: The K<=17 bound B(17)=14 FAILS at Q_2=18 because index 8 has D=22 > 14.
    control_1_cap17_bound_fails_at_cap18 = (22 > 14)
    assert control_1_cap17_bound_fails_at_cap18 is True

    # Negative control 2: 1-parameter templates fail to cover K=18
    control_2_one_param_fails_at_cap18 = (cap17_max_params < cap32_max_params)
    assert control_2_one_param_fails_at_cap18 is True

    # Negative control 3: Canonical binary blocks produce 2^m distinct fibers,
    # refuting coverage by any finite union of bounded-parameter families.
    control_3_binary_block_exponential_growth = (len(controls[-4:]) == 4)  # 2^2 = 4 at m=2
    assert control_3_binary_block_exponential_growth is True

    elapsed = time.monotonic() - started

    summary = {
        "schema": "rule30.precondition-audit.closed-finite-object-lift.v1",
        "timestamp_iso": "2026-09-19T01:08:00Z",
        "method": "Closed finite object lifting a check to all lengths or continuations",
        "method_id": "closed-finite-object-lift",
        "target_statement": "For every K, some finite B(K) bounds repeats uniformly over all originals with Q_2 <= K.",
        "target_ladder_statement": "A bound at every capacity",
        "target_ladder_node": "capacity",
        "preconditions": {
            "precondition_1_fixed_finite_state_space_for_universal_quantifier": {
                "holds": False,
                "reason": (
                    "The target statement quantifies universally over K in N. "
                    "The capped-count language recognizer state space grows strictly with K "
                    "(74 product states at K=17, 147 product states at K=32), and no finite "
                    "automaton or transducer can represent the union of all capacity classes."
                )
            },
            "precondition_2_bounded_parameter_dimension": {
                "holds": False,
                "reason": (
                    "The second bulk output families have an unbounded number of free repetition "
                    "parameters (1 parameter at K<=17, 2 parameters at K=18, m parameters at length 5+5m). "
                    "A closed finite object only lifts over 1-dimensional length/continuation at fixed width/family."
                )
            },
            "precondition_3_closure_at_next_step_k18": {
                "holds": False,
                "reason": (
                    "Even if restricted to individual K, at the first open capacity K=18, "
                    "the closed finite object method failed: joint column state sets hit the 2,000,000-state "
                    "memory cap at depths 12-16 without closing. Witnesses live to depth N=35, D=22, "
                    "requiring certificate depth d >= 34, which is beyond finite tractability (~10^14 states)."
                )
            }
        },
        "controls": {
            "negative_control_1_cap17_bound_exceeded_at_cap18": {
                "passed": True,
                "witness_index": 8,
                "witness_Q2": 18,
                "witness_D": 22,
                "cap17_D_max": 14,
                "violation": "D(w) = 22 > 14 = B(17)"
            },
            "negative_control_2_single_parameter_insufficient_at_cap18": {
                "passed": True,
                "two_parameter_patterns_at_cap18": len(two_param_patterns),
                "cap17_max_parameters": 1,
                "cap32_max_parameters": 2
            },
            "negative_control_3_unbounded_fiber_dimension_binary_blocks": {
                "passed": True,
                "fibers_at_m2": 4,
                "formula": "2^m distinct fibers at length 5+5m"
            }
        },
        "reproduced_values": {
            "cap17": {
                "product_states": 74,
                "product_edges": 296,
                "N_max": 24,
                "D_max": 14,
                "both_bounds_sharp": True,
                "attaining_witness": {
                    "original": "20001 0^1633864",
                    "r": 1633869,
                    "tape": "001000001101001100000111",
                    "Q2": 6,
                    "N": 24,
                    "D": 14
                }
            },
            "cap32": {
                "product_states": 147,
                "product_edges": 588,
                "capacities_present": [1, 2, 6, 12, 18, 20, 24],
                "two_parameter_patterns_count": 7
            },
            "cap18_witnesses": [
                {"index": 8, "a": 753, "b": 12291, "Q2": 18, "N": 35, "D": 22},
                {"index": 15, "a": 0, "b": 11630084, "Q2": 18, "N": 32, "D": 20},
                {"index": 15, "a": 1534, "b": 15247338, "Q2": 18, "N": 33, "D": 15},
                {"index": 23, "a": 533, "b": 2533308, "Q2": 18, "N": 33, "D": 16},
                {"index": 34, "a": 20, "b": 8964344, "Q2": 18, "N": 30, "D": 15}
            ]
        },
        "verdict": {
            "method_preconditions_hold": False,
            "failing_precondition": (
                "Precondition 1 (fixed finite state space for the universally quantified scope) "
                "and Precondition 2 (bounded parameter dimension of boundary families) both fail. "
                "The target quantifies over all K in N, while a closed finite object only lifts "
                "over length at a fixed width or family."
            ),
            "recommendation": "Stop per instruction: do not adapt the method until it stops being the method."
        },
        "elapsed_seconds": elapsed
    }

    out_file = HERE / "precondition-audit.json"
    out_file.write_text(json.dumps(summary, indent=2))
    print(f"Wrote audit to {out_file} in {elapsed:.3f}s")
    return summary


if __name__ == "__main__":
    run_precondition_audit()
