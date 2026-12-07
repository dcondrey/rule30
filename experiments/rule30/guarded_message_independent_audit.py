"""Independent exact audit of stepwise min-of-bags upper counting messages.

This checker does not import the new main message checker. It uses the older
guarded transfer graph and independently compares its small-depth transitions
against the separate sequential column implementation. All arithmetic is
integer and all original-length/tape examples are explicitly bounded.

The accompanying proofs concern the least local envelope, positivity floors,
and exact final origin contraction. None establishes a uniform repeat rate.
"""
from __future__ import annotations

from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from constant_high_history_certificate import column_step
from cumulative_history_transfer import graph, origin, signature

OUT = HERE / "guarded-message-independent-audit.json"
WALL_SECONDS = 30


def projections(depth, bags):
    states = np.arange(2*4**depth, dtype=np.int64)
    result = []
    assert set().union(*map(set, bags)) == set(range(1, depth+1))
    for bag in bags:
        assert len(set(bag)) == len(bag) and all(1 <= j <= depth for j in bag)
        projected = states & 1
        for k, j in enumerate(bag):
            projected |= ((states >> (2*j-1)) & 3) << (2*k+1)
        result.append((projected, 2*4**len(bag)))
    return result


def close(full_message, projected_states):
    """Least min-of-bags majorant; one common full q precedes every input sum."""
    envelope = np.full(len(full_message), int(max(full_message)), dtype=np.int64)
    for projected, size in projected_states:
        table = np.zeros(size, dtype=np.int64)
        np.maximum.at(table, projected, full_message)
        np.minimum(envelope, table[projected], out=envelope)
    assert np.all(envelope >= full_message)
    return envelope


def terminal(depth, tape):
    target = signature(tuple(map(int, tape)))
    message = np.zeros(2*4**depth, dtype=np.int64)
    message[target:target+2] = 1
    return message


def origin_boundary_paths(delta, starts):
    """Keep all path occurrences for up to three exact boundary transfers.

    Repeated endpoint states deliberately remain repeated in this list. This
    independently checks a Counter implementation without aggregating paths.
    Only up to 128 spatial prefix paths are used, never complete r24 originals.
    """
    paths = [int(q) for q in starts]
    records = {}
    for b in range(1, 4):
        paths = [int(delta[q, x]) for q in paths for x in range(4)]
        assert len(paths) == 2*4**b <= 128
        records[b] = paths
    return records


def inspect_case(delta, tape, r, bags, deadline):
    depth = len(tape)
    assert len(delta) == 2*4**depth and 2*4**(r-1) < 2**63
    projected = projections(depth, bags)
    message = terminal(depth, tape)
    assert np.array_equal(close(message, projected), message)
    starts = [origin(depth, beta) for beta in (0, 1)]
    boundary_paths = origin_boundary_paths(delta, starts)
    boundary_bounds = {}
    rows, first_positive = [], None
    for t in range(r):
        assert time.monotonic() < deadline, "Incomplete: independent audit wall cap"
        low, high = int(min(message)), int(max(message))
        assert 0 <= low <= high <= 4**t
        rows.append({"spatial_transfers": t, "minimum": low, "maximum": high,
                     "origin_sum": int(message[starts].sum())})
        if low > 0 and first_positive is None:
            first_positive = {"transfers": t, "minimum": low,
                              "permanent_normalized_origin_floor": str(Fraction(low, 4**t))}
        remaining_boundary = r-1-t
        if remaining_boundary in boundary_paths:
            paths = boundary_paths[remaining_boundary]
            boundary_bounds[str(remaining_boundary)] = {
                "upper_count": int(message[paths].sum()),
                "compressed_spatial_transfers": t,
                "exact_boundary_paths_with_multiplicity": len(paths),
                "distinct_boundary_states": len(set(paths)),
            }
        if t == r-1:
            break
        # SUM is evaluated for the same full predecessor column q before ANY
        # forgotten-coordinate maximum is taken.
        before_final_closure = message[delta].sum(axis=1)
        message = close(before_final_closure, projected)
    exact_final = int(before_final_closure[starts].sum()) if r > 1 else rows[-1]["origin_sum"]
    assert exact_final <= rows[-1]["origin_sum"]
    if r > 1:
        assert boundary_bounds["1"]["upper_count"] == exact_final
    return {"depth": depth, "guarded_tape": tape, "original_length": r,
            "retained_temporal_pairs": bags, "A0_retained_in_every_bag": True,
            "steps": rows, "root_after_final_closure": rows[-1]["origin_sum"],
            "root_with_exact_final_origin_contraction": exact_final,
            "roots_with_exact_origin_boundary": boundary_bounds,
            "first_positive_message": first_positive}


def grouping_control(deadline):
    """Delayed compression can beat the optimal STEPWISE local envelope."""
    depth, tape = 3, "000"
    delta, _ = graph(depth)
    sequential_cases = 0
    for q in range(len(delta)):
        for x in range(4):
            assert delta[q, x] == column_step(q, depth, x)
            sequential_cases += 1
    projected = projections(depth, [(1,), (2,), (3,)])
    exact = terminal(depth, tape)
    greedy = exact.copy()
    starts = [origin(depth, beta) for beta in (0, 1)]
    records = []
    for t in range(1, 4):
        assert time.monotonic() < deadline
        exact = exact[delta].sum(axis=1)
        greedy = close(greedy[delta].sum(axis=1), projected)
        delayed = close(exact, projected)
        assert np.all(delayed <= greedy)
        records.append({"transfers": t,
                        "exact_origin_sum": int(exact[starts].sum()),
                        "greedy_origin_sum": int(greedy[starts].sum()),
                        "delayed_closure_origin_sum": int(delayed[starts].sum()),
                        "q0_greedy": int(greedy[0]), "q0_delayed": int(delayed[0])})
    assert records[1]["q0_greedy"] == 1 and records[1]["q0_delayed"] == 0
    assert records[2]["greedy_origin_sum"] == 30
    assert records[2]["delayed_closure_origin_sum"] == records[2]["exact_origin_sum"] == 0
    return {"depth": depth, "guarded_tape": tape, "bags": [[1], [2], [3]],
            "sequential_column_cases": sequential_cases, "records": records,
            "conclusion": "Greedy optimality is restricted to stepwise local majorization; delaying compression strictly improves this example."}


def main():
    started = time.monotonic()
    deadline = started+WALL_SECONDS
    grouping = grouping_control(deadline)
    delta8, _ = graph(8)
    eight = []
    expected_roots = [32839186, 6219076, 1249176, 216684, 196488]
    expected_final = [32822344, 6185378, 863808, 216684, 196488]
    for width, root, final in zip(range(1, 6), expected_roots, expected_final):
        bags = [tuple(range(j, j+width)) for j in range(1, 8-width+2)]
        case = inspect_case(delta8, "00001111", 14, bags, deadline)
        assert case["root_after_final_closure"] == root
        assert case["root_with_exact_final_origin_contraction"] == final
        eight.append(case)
    assert eight[0]["first_positive_message"] == {
        "transfers": 8, "minimum": 15296, "permanent_normalized_origin_floor": "239/1024"}
    assert eight[1]["first_positive_message"]["transfers"] == 12
    assert eight[1]["first_positive_message"]["minimum"] == 754560

    delta9, _ = graph(9)
    seven = [tuple(range(j, j+7)) for j in range(1, 4)]
    bridge = (1, 2, 3, 4, 7, 8, 9)
    cases = ((seven, 5094846684, 5094846684, 4503077388, 3741235704),
             (seven+[bridge], 4051343556, 3952981782, 3548111298, 2705778216),
             ([tuple(range(j, j+8)) for j in range(1, 3)],
              951964326, 951964326, 904166226, 895675266))
    nine = []
    for bags, root, final, boundary_two, boundary_three in cases:
        case = inspect_case(delta9, "000111000", 24, bags, deadline)
        assert case["root_after_final_closure"] == root
        assert case["root_with_exact_final_origin_contraction"] == final
        assert case["roots_with_exact_origin_boundary"]["2"]["upper_count"] == boundary_two
        assert case["roots_with_exact_origin_boundary"]["3"]["upper_count"] == boundary_three
        nine.append(case)
    full_tape = "00011100001111111100"
    d = sum(a == b for a, b in zip(full_tape, full_tape[1:]))
    assert len(full_tape) == 20 and d == 15 and full_tape.startswith("000111000")
    threshold = 2**(2*24-1-d)
    assert threshold == 2**32
    assert nine[1]["root_with_exact_final_origin_contraction"] < threshold
    assert nine[0]["root_after_final_closure"] > threshold
    assert nine[0]["roots_with_exact_origin_boundary"]["3"]["upper_count"] < threshold

    sources = (Path(__file__), HERE / "cumulative_history_transfer.py",
               HERE / "constant_high_history_certificate.py")
    result = {
        "schema": "rule30.guarded-message-independent-audit.v1", "complete": True,
        "scope": {"bounded_exact_upper_certificates_verified": True,
                  "least_stepwise_envelope_proved": True,
                  "optimality_among_all_final_upper_bounds_claimed": False,
                  "fixed_depth_positivity_floor_proved": True,
                  "depth_uniform_positivity_floor_proved": False,
                  "unrestricted_repeat_rate_proved": False,
                  "period_two_excluded": False},
        "proof_obligations": {
            "least_envelope": "min_j L_j u_j >= F iff every L_j u_j >= F, iff every u_j >= M_j F. Hence C(F)=min_j L_j M_j F is the pointwise least representable majorant.",
            "stepwise_optimality": "C and T are monotone. Induction makes H_0=C(1_accept), H_(k+1)=C(T H_k) no larger than any sequence in this class satisfying those local domination inequalities.",
            "shared_hidden_state": "Compute F(q)=SUM_x H(delta(q,x)) before maximizing over q in each projection fiber; forgotten coordinates are common to all four inputs.",
            "all_guards_at_leaf": "The exact tape signature retains every chronological guard; bag coverage of every temporal pair makes C(1_accept)=1_accept.",
            "positivity_floor": "If min H_t=m>0, monotonicity and T(1)=4 imply H_(t+s)>=4^s*m. The normalized sum at the two origins is at least m/4^t for every later original length.",
            "exact_final_origin": "The last step may be contracted at the two actual origin states before closure: SUM_beta T(H_(r-2))(origin_beta) is a valid upper count and does not exceed the closed root.",
            "exact_boundary_block": "More generally SUM_(beta,x_1,...,x_b) H_(r-1-b)(delta(...delta(origin_beta,x_1)...,x_b)) bounds the original count. Every path occurrence retains multiplicity. The verifier checks b<=3 using at most128 spatial prefix paths, with no full-original enumeration.",
            "delayed_compression": "C T^b H <= (C T)^b H for every nonnegative H and b>=1; the grouping control exhibits strict inequality.",
        },
        "grouping_counterexample": grouping,
        "n8_r14_controls": eight,
        "n9_r24_prefix_controls": nine,
        "twenty_scalar_tape_application": {
            "original_length": 24, "full_tape": full_tape, "repeats": d,
            "certified_guarded_prefix": "000111000",
            "reason_prefix_upper_bound_applies": "C_24(full_tape) is a subset of C_24(prefix), with the same original length and every prefix guard preserved.",
            "candidate_count_threshold": threshold,
            "bridge_bound_after_final_closure": nine[1]["root_after_final_closure"],
            "bridge_bound_with_exact_final_origin": nine[1]["root_with_exact_final_origin_contraction"],
            "contiguous_seven_bound_with_three_exact_boundary_steps": nine[0]["roots_with_exact_origin_boundary"]["3"]["upper_count"],
            "bridge_bound_with_three_exact_boundary_steps": nine[1]["roots_with_exact_origin_boundary"]["3"]["upper_count"],
            "interpretation": "Three exact boundary steps alone make contiguous width-seven bags satisfy the instance threshold; the separated bridge bag strengthens that certificate further.",
            "full_history_exact_count_recomputed": False,
            "prefix_exact_count_recomputed": False,
        },
        "source_sha256": {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in sources},
    }
    assert time.monotonic()-started < WALL_SECONDS
    OUT.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"output": str(OUT), "n8_cases": len(eight), "n9_cases": len(nine),
                      "bridge_bound": nine[1]["root_after_final_closure"],
                      "bridge_exact_final_origin_bound": nine[1]["root_with_exact_final_origin_contraction"],
                      "bridge_exact_three_boundary_bound": nine[1]["roots_with_exact_origin_boundary"]["3"]["upper_count"],
                      "uniform_repeat_rate_proved": False,
                      "seconds": round(time.monotonic()-started, 3)}))


if __name__ == "__main__":
    main()
