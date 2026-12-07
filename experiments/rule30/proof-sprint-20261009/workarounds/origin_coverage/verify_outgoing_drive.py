from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

from verify_coverage import cells, finite_step, full_step, integer, reject, shrink
from verify_origin_defects import generic_inverse, verify_right

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def scalar_controlled(value, word):
    xs = cells(value, max(1, value.bit_length()))
    history = [value]
    for t in range(4):
        xs = finite_step(xs, (word >> t) & 1)
        history.append(integer(xs))
    return history


def check_tables(data):
    total, self_loops = 0, 0
    assert set(data["tables"]) == {"3", "7"}
    for width in (3, 7):
        saved = data["tables"][str(width)]
        assert len(saved) == 16 * (1 << width) * 16
        for alpha in range(16):
            for u in range(1 << width):
                for r in range(16):
                    xs = cells(u, width) + cells(r, 4)
                    beta = []
                    for t in range(4):
                        beta.append(xs[width-1])
                        xs = shrink(xs, (alpha >> t) & 1)
                    entry = saved[(alpha*(1 << width)+u)*16+r]
                    assert entry == [integer(xs), integer(beta)]
                    combined = scalar_controlled(u + (r << width), alpha)
                    inner = scalar_controlled(r, integer(beta))
                    assert combined[-1] == integer(xs) + (inner[-1] << width)
                    total += 1
        if width == 7:
            for u in range(128):
                if not u & 3:
                    continue
                for r in range(256):
                    combined = scalar_controlled(u + (r << width), 12)[-1]
                    inner = scalar_controlled(r, 12)[-1]
                    self_loops += (combined & 127) == u and (combined >> 7) > inner
    assert data["increasing_self_loop_count"] == self_loops == 0
    assert data["prefix_potential_self_loop"] is None
    return total


def check_cycle(graph):
    assert graph["vertices"] == 96 and graph["edges"] == 24576
    assert graph["whole_orbit_rank_proved"] is False
    assert graph["cycle_is_one_legal_orbit"] is False
    assert graph["potential"] is None
    cycle = graph["positive_cycle"]
    assert len(cycle) == 2
    increment = 0
    for i, edge in enumerate(cycle):
        u, p, r = edge["prefix"], edge["next_prefix"], edge["tail"]
        assert u & 3 and edge["next_prefix"] == cycle[(i+1) % len(cycle)]["prefix"]
        combined = scalar_controlled(u + 128*r, 12)
        tail = scalar_controlled(r, 12)
        assert combined == [int(value, 16) for value in edge["combined_rows_hex"]]
        assert tail == [int(value, 16) for value in edge["unfaulted_tail_rows_hex"]]
        assert combined[-1] & 127 == p
        q = (combined[-1] >> 7) ^ tail[-1]
        delta = (combined[-1] >> 7) - tail[-1]
        assert q == edge["fault"] and delta == edge["tail_increment"]
        increment += delta
    assert increment == 26 and increment > 0
    return {"edges": 2, "tail_increment_sum": increment,
            "combined_seeds": [edge["prefix"] + 128*edge["tail"] for edge in cycle],
            "scope": "Refutes fixed prefix offsets in the specified normalization inequality"}


def check_births(data):
    cases = data["birth_output_cones"]
    assert [case["tail_prefix"] for case in cases] == [r for r in range(16) if r & 3]
    for case in cases:
        r = case["tail_prefix"]
        rows = scalar_controlled(6 + 8*r, 12)
        outgoing = integer([(row >> 2) & 1 for row in rows[:4]])
        assert case["prefix"] == rows[-1] & 7 == 7
        assert case["outgoing_drive_word"] == outgoing == 13
        assert rows[-1] >> 3 == scalar_controlled(r, outgoing)[-1]
    witness = data["repeated_birth_drive_counterexample"]
    assert witness["seed"] == 14
    for seed in range(14):
        if seed & 3 and seed & 1 == 0:
            assert scalar_controlled(seed, 12)[-1] & 1 == 0
    first = scalar_controlled(14, 12)
    second = scalar_controlled(first[-1], 12)
    assert witness["right_rows_hex"] == [hex(row) for row in first + second[1:]]
    outgoing = [integer([(row >> 2) & 1 for row in rows[:4]]) for rows in (first, second)]
    assert witness["outgoing_drive_words"] == outgoing == [13, 9]
    actual, repeated = second[-1] >> 3, scalar_controlled(first[-1] >> 3, outgoing[0])[-1]
    assert int(witness["actual_tail_hex"], 16) == actual == 452
    assert int(witness["repeated_word_tail_hex"], 16) == repeated == 454 and repeated != actual
    assert actual == scalar_controlled(first[-1] >> 3, outgoing[1])[-1]
    return {"birth_cones": len(cases), "minimal_A0_birth_repetition_counterexample_seed": 14,
            "actual_tail": actual, "repeated_word_tail": repeated}


def check_cascade(case):
    assert case["infinite_center_compatibility"] is False
    seed, width, blocks = int(case["seed"]), case["width"], case["blocks"]
    assert width in (3, 7) and blocks == 16
    right = [int(value, 16) for value in case["right_rows_hex"]]
    assert len(right) == 4*blocks+1
    verify_right(right, seed)
    prefixes = [row & ((1 << width)-1) for row in right[::4]]
    tails = [row >> width for row in right[::4]]
    assert prefixes == case["prefixes"] and tails == [int(value, 16) for value in case["tails_hex"]]
    outgoing = []
    inner = []
    for k in range(blocks):
        beta = integer([(right[4*k+t] >> (width-1)) & 1 for t in range(4)])
        outgoing.append(beta)
        history = scalar_controlled(tails[k], beta)
        assert history == [row >> width for row in right[4*k:4*k+5]]
        inner.append([hex(row) for row in history])
        assert right[4*k+4] == prefixes[k+1] + (history[-1] << width)
    assert outgoing == case["outgoing_drive_words"] and inner == case["complete_inner_histories_hex"]
    if case["singleton_origin"]:
        T = case["onset"]
        assert T in (6, 20)
        history = [int(value, 16) for value in case["complete_singleton_history_hex"]]
        assert len(history) == T+4*blocks+1 and history[0] == 1 and history[T] >> (T+1) == seed
        for t in range(len(history)-1):
            assert history[t+1] == full_step(history[t], t)
        errors = [(row >> (T+t) & 1) ^ ((12 >> (t % 4)) & 1)
                  for t, row in enumerate(history[T:])]
        columns = generic_inverse(right)
        assert case["inverse_columns_hex"] == [hex(integer(column)) for column in columns]
        defects = [(history[T] >> T & 1)]
        defects += [columns[j][0] ^ (history[T] >> (T-j) & 1 if j <= T else 0)
                    for j in range(1, len(columns))]
        assert case["origin_defects"] == defects and case["actual_center_errors"] == errors
        first = next((j for j, bit in enumerate(errors) if bit), None)
        assert case["first_mismatch"] == first == next((j for j, bit in enumerate(defects) if bit), None)
        assert first == (6 if T == 6 else 4)
    else:
        assert seed == 14
    return {"seed": str(seed), "width": width, "singleton_origin": case["singleton_origin"],
            "complete_right_rows": len(right), "complete_inner_rows": 5*blocks}


def main():
    data = json.loads((HERE / "outgoing_drive.json").read_text())
    assert data["all_onset_exclusion_proved"] is False and data["representatives_closed"] == []
    for name, expected in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected
    total = check_tables(data)
    graph = check_cycle(data["prefix_potential_graph"])
    births = check_births(data)
    cases = [check_cascade(case) for case in data["complete_cascade_controls"]]
    negatives = []

    def reject_named(name, checker, bad):
        reject(checker, bad)
        negatives.append(name)

    bad = copy.deepcopy(data)
    bad["tables"]["3"][0][1] ^= 1
    reject_named("changed outgoing phase", check_tables, bad)
    bad = copy.deepcopy(data["prefix_potential_graph"])
    bad["positive_cycle"][0]["tail_increment"] = -12
    reject_named("tail increase relabeled as descent", check_cycle, bad)
    bad = copy.deepcopy(data["prefix_potential_graph"])
    bad["cycle_is_one_legal_orbit"] = True
    reject_named("independent graph edges promoted to one orbit", check_cycle, bad)
    bad = copy.deepcopy(data)
    bad["repeated_birth_drive_counterexample"]["outgoing_drive_words"][1] = 13
    reject_named("first outgoing drive repeated without a proof", check_births, bad)
    bad = copy.deepcopy(data["complete_cascade_controls"][0])
    bad["tails_hex"][1] = hex(int(bad["tails_hex"][1], 16) & 15)
    reject_named("high tail truncated", check_cascade, bad)
    bad = copy.deepcopy(data["complete_cascade_controls"][0])
    bad["prefixes"][1] ^= 1
    reject_named("evolving prefix defect discarded", check_cascade, bad)
    bad = copy.deepcopy(data["complete_cascade_controls"][1])
    bad["complete_singleton_history_hex"][2] = "0x0"
    reject_named("changed complete singleton history", check_cascade, bad)
    bad = copy.deepcopy(data["complete_cascade_controls"][1])
    bad["origin_defects"] = [0]*len(bad["origin_defects"])
    reject_named("origin equations suppressed", check_cascade, bad)
    bad = copy.deepcopy(data["complete_cascade_controls"][0])
    bad["infinite_center_compatibility"] = True
    reject_named("finite control promoted to infinite compatibility", check_cascade, bad)
    sources = [HERE / name for name in ("outgoing_drive.py", "verify_outgoing_drive.py", "verify_coverage.py",
               "verify_origin_defects.py", "origin_defects.py", "finite_bridge.py", "PREREGISTRATION.md", "RESULTS.md")]
    receipt = {"verified": True, "local_transfer_cones": total,
               "prefix_potential_refutation": graph, "birth_specialization": births,
               "complete_cascade_controls": cases, "negative_controls_rejected": len(negatives),
               "negative_controls": negatives, "all_onset_exclusion_proved": False,
               "representatives_closed": [], "scope": "Exact representation and negative results; no full-state rank",
               "source_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                                 for path in sources},
               "artifact_sha256": {"outgoing_drive.json": hashlib.sha256((HERE / "outgoing_drive.json").read_bytes()).hexdigest()}}
    (HERE / "outgoing_drive_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({key: receipt[key] for key in ("verified", "local_transfer_cones", "prefix_potential_refutation",
                      "birth_specialization", "complete_cascade_controls", "negative_controls_rejected",
                      "all_onset_exclusion_proved")}))


if __name__ == "__main__":
    main()
