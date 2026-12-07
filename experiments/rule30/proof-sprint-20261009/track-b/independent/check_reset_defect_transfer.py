"""Check inverse defect cuts and anchored return witnesses; P1 remains open."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import runpy


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
FORWARD = ROOT / "experiments/rule30/right-response-target/check_targets.py"
INVERSE = ROOT / "experiments/rule30/local-manifold-coordinates/inverse_order_checks.py"
forward = runpy.run_path(str(FORWARD))
inverse = runpy.run_path(str(INVERSE))
step = forward["step_table"]
maps = inverse["inverse_pair_maps"]
RESET = re.compile(r"01(?:111)*0[01]")


def positions(row: int) -> list[int]:
    return [j + 1 for j in range(row.bit_length()) if (row >> j) & 1]


def word(row: int, high: int, low: int) -> str:
    return "".join(str((row >> (j - 1)) & 1) for j in range(high, low - 1, -1))


def inverse_trace(parent_u: int, parent_v: int, output_u: int,
                  output_v: int, high: int, low: int, boundary: int,
                  rule: int = 30) -> dict:
    transitions = maps(rule)
    states = []
    emissions = []
    a = 2 * ((parent_u >> (high - 1)) & 1) + ((parent_u >> high) & 1)
    b = 2 * ((parent_v >> (high - 1)) & 1) + ((parent_v >> high) & 1)
    states.append([a, b])
    for j in range(high, low - 1, -1):
        a = transitions[(output_u >> (j - 1)) & 1][a]
        b = transitions[(output_v >> (j - 1)) & 1][b]
        expected_u = 2 * (((parent_u >> (j - 2)) & 1) if j >= 2 else boundary)
        expected_v = 2 * (((parent_v >> (j - 2)) & 1) if j >= 2 else boundary)
        assert a == expected_u + ((parent_u >> (j - 1)) & 1)
        assert b == expected_v + ((parent_v >> (j - 1)) & 1)
        states.append([a, b])
        emissions.append((a >> 1) ^ (b >> 1))
    return {"pair_states": states, "emitted_defect_high_to_low": emissions}


def check_carriers() -> dict:
    counts = {}
    for rule in (30, 90):
        carriers = 0
        unequal_pairs = 0
        inverse_cuts = 0
        for u in range(64):
            for v in range(64):
                if u == v:
                    continue
                for boundary in (0, 1):
                    a, b = step(u, boundary, rule), step(v, boundary, rule)
                    old, new = positions(u ^ v), positions(a ^ b)
                    assert new[-1] == old[-1] + 1
                    unequal_pairs += 1
                    for j in old:
                        h = next(i for i in new if i >= j + 1)
                        assert all(((a ^ b) >> (i - 1)) & 1 == 0
                                   for i in range(j + 1, h))
                        if rule == 30:
                            assert RESET.search(word(a, h - 1, j + 1)) is None
                        carriers += 1
                    if rule == 30:
                        for high in range(1, max(a, b).bit_length() + 2):
                            for low in range(1, high + 1):
                                mask = ((1 << high) - 1) ^ ((1 << (low - 1)) - 1)
                                if (a ^ b) & mask or not RESET.search(word(a, high, low)):
                                    continue
                                assert ((u ^ v) >> (low - 1)) & 1 == 0
                                if low >= 2:
                                    assert ((u ^ v) >> (low - 2)) & 1 == 0
                                inverse_cuts += 1
        counts[str(rule)] = {"unequal_pair_updates": unequal_pairs,
                             "canonical_carrier_edges": carriers,
                             "actual_parent_reset_cuts": inverse_cuts}
    return counts


def driven_witness() -> dict:
    drive = (0, 0, 1)
    rows = [0]
    for t in range(80):
        rows.append(step(rows[-1], drive[t % 3], 30))
    gap, reset_time, return_time = 3, 21, 34
    assert rows[0] ^ rows[gap] == 1
    assert all(rows[t] != rows[t + gap] for t in range(78))
    a, b = rows[reset_time], rows[reset_time + gap]
    assert a & 15 == b & 15 == 4
    trace = inverse_trace(rows[20], rows[23], a, b, 4, 1, drive[20 % 3])
    assert trace["pair_states"] == [[3, 0], [3, 0], [1, 2], [2, 3], [3, 3]]
    assert trace["emitted_defect_high_to_low"] == [1, 1, 0, 0]
    masked = lambda t: (1 - drive[t % 3]) * ((rows[t] ^ rows[t + gap]) & 1)
    assert masked(19) == masked(return_time) == 1
    assert all(masked(t) == 0 for t in range(20, return_time))
    history = []
    for t in range(20, return_time + 1):
        defect = rows[t] ^ rows[t + gap]
        history.append({"clocks": [t, t + gap], "u": rows[t],
                        "v": rows[t + gap], "boundary": drive[t % 3],
                        "leftmost_defect": positions(defect)[0],
                        "masked_defect": masked(t)})
    gates = []
    for current, following in zip(history, history[1:]):
        j = current["leftmost_defect"]
        if j == 1:
            continue
        common = (current["u"] >> (j - 2)) & 1
        assert common == (current["v"] >> (j - 2)) & 1
        advanced = following["leftmost_defect"] == j - 1
        assert advanced == (common == 0)
        gates.append({"clocks": current["clocks"], "front": j,
                      "common_preceding_cell": common, "leftward_advance": advanced})
    return {"period_word": list(drive), "physical_terminal_seed": 0,
            "q": 1, "initial_rows": [0, rows[gap]],
            "initial_defect_sources": [1], "reset_clocks": [21, 24],
            "reset_word_high_to_low": "0100", "inverse_scan": trace,
            "complete_quiet_interval": [20, 33],
            "first_masked_return_clocks": [34, 37], "history": history,
            "interior_gate_history": gates,
            "source_count_rank_at_clocks_20_21_34": [1, 1, 1],
            "visible_source_count_at_reset_and_return": [0, 1]}


def singleton_witness() -> dict:
    origin = 160
    rows = [1 << origin]
    for _ in range(157):
        row = step(rows[-1], 0, 30)
        assert row == forward["step_packed"](rows[-1], 0, 30)
        rows.append(row)
    centers = [(row >> origin) & 1 for row in rows]
    right = [row >> (origin + 1) for row in rows]
    gap, reset_time, return_time = 125, 22, 32
    assert centers[21:33] == centers[146:158]
    assert right[22] & 15 == right[147] & 15 == 5
    trace = inverse_trace(right[21], right[146], right[22], right[147], 4, 1, centers[21])
    assert trace["pair_states"] == [[0, 3], [0, 3], [2, 1], [3, 2], [1, 1]]
    assert trace["emitted_defect_high_to_low"] == [1, 1, 0, 0]
    masked = lambda t: (1 - centers[t]) * ((right[t] ^ right[t + gap]) & 1)
    assert all(masked(t) == 0 for t in range(reset_time, return_time))
    assert masked(return_time) == 1
    history = []
    for t in range(21, 33):
        history.append({"clocks": [t, t + gap],
                        "centers": [centers[t], centers[t + gap]],
                        "right_low_eight": [right[t] & 255, right[t + gap] & 255],
                        "masked_defect": masked(t)})
    return {"physical_terminal_seed": "delta_0", "coordinate_origin_bit": origin,
            "fixed_boundary_coordinate": -origin - 1,
            "verified_full_orbit_through": 157, "gap": gap,
            "reset_clocks": [22, 147], "reset_word_high_to_low": "0101",
            "inverse_scan": trace, "equal_center_clock_interval": [21, 32],
            "first_masked_return_clocks": [32, 157], "history": history,
            "scope": "Finite center agreement, not an eventually periodic center."}


def source_masks_after(tags: dict[int, int], u: int, v: int,
                       width: int) -> dict[int, int]:
    result = {}
    for j in range(1, width + 1):
        mask = (tags.get(j - 1, 0)
                ^ ((1 ^ ((u >> j) & 1)) * tags.get(j, 0))
                ^ ((1 ^ ((v >> (j - 1)) & 1)) * tags.get(j + 1, 0)))
        if mask:
            result[j] = mask
    return result


def source_order_witness() -> dict:
    drive, gap = (0, 0, 1), 9
    rows = [0]
    for t in range(373):
        row = step(rows[-1], drive[t % 3], 30)
        assert row == forward["step_packed"](rows[-1], drive[t % 3], 30)
        rows.append(row)
    roots = positions(rows[gap])
    assert roots == [3, 4, 5, 7] and rows[gap] == 92
    tags = {j: 1 << k for k, j in enumerate(roots)}
    branches = {}
    swap = None
    leading_source_checks = 0
    for t in range(365):
        if t == 63:
            branches = {19: 1, 20: 2}
        u, v = rows[t], rows[t + gap]
        difference = u ^ v
        leading = [0] * len(roots)
        for j, mask in tags.items():
            for k in range(len(roots)):
                if mask & (1 << k):
                    leading[k] = max(leading[k], j)
        assert leading == [j + t for j in roots]
        leading_source_checks += len(roots)
        for j in range(1, max(u, v).bit_length() + 1):
            assert tags.get(j, 0).bit_count() % 2 == ((difference >> (j - 1)) & 1)
        if t == 364:
            assert drive[t % 3] == 0 and difference & 1 == 1
            assert tags.get(1) == 7 and branches.get(1) == 3
            observation = {"clocks": [364, 373], "phase": 1, "unary_k": 121,
                           "actual_rows": [u, v], "full_initial_source_mask": tags[1],
                           "post_swap_branch_mask": branches[1], "masked_defect": 1}
            break
        width = max(rows[t + 1], rows[t + gap + 1]).bit_length()
        child = source_masks_after(tags, u, v, width)
        if t == 62:
            assert [tags.get(19), tags.get(20)] == [1, 4]
            assert [child.get(19), child.get(20)] == [4, 1]
            assert (v >> 18) & 1 == 0
            swap = {"input_clocks": [62, 71], "output_clocks": [63, 72],
                    "cells": [19, 20], "actual_rows": [u, v],
                    "actual_output_rows": [rows[63], rows[72]],
                    "input_source_masks": [1, 4], "output_source_masks": [4, 1],
                    "crossed_edge_coefficients": [1, 1]}
        tags = child
        if t >= 63:
            branches = source_masks_after(branches, u, v, width)
    assert swap is not None
    return {"period_word": list(drive), "physical_terminal_seed": 0,
            "q": 3, "initial_rows": [0, rows[gap]], "initial_source_cells": roots,
            "swap": swap, "later_observation": observation,
            "leading_source_column_checks": leading_source_checks,
            "scope": "Refutes physical-order singleton-label nesting, not arbitrary LIFO recognition."}


def main() -> None:
    prior_path = HERE / "run_reset_compression_checks.json"
    prior = json.loads(prior_path.read_text())
    for path in (FORWARD, INVERSE):
        relative = str(path.relative_to(ROOT))
        assert hashlib.sha256(path.read_bytes()).hexdigest() == prior["source_sha256"][relative]
    result = {
        "scope": "Inverse reset cut and global escaping carriers; reset-source consumption refuted; P1 open.",
        "imported_receipt": str(prior_path.relative_to(ROOT)),
        "imported_receipt_sha256": hashlib.sha256(prior_path.read_bytes()).hexdigest(),
        "new_carrier_checks": check_carriers(),
        "first_driven_reset_return_witness": driven_witness(),
        "joint_singleton_reset_return_witness": singleton_witness(),
        "observable_source_order_swap_witness": source_order_witness(),
        "source_sha256": {
            str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (Path(__file__), FORWARD, INVERSE)
        },
    }
    destination = HERE / "reset_defect_transfer_checks.json"
    destination.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"receipt": str(destination.relative_to(ROOT)),
                      "new_carrier_checks": result["new_carrier_checks"],
                      "driven_return_clocks": [34, 37],
                      "singleton_return_clocks": [32, 157]}))


if __name__ == "__main__":
    main()
