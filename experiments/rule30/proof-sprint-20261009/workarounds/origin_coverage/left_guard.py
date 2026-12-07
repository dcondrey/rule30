from __future__ import annotations

import hashlib
import json
import sys
from collections import deque
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "experiments/rule30"))
from period3_active_core import normalize_deep, pair_parity, quotient_step
from period3_signature import interior_step, signature
from finite_bridge import origin
from origin_defects import driven, full_history, packed_completion

DRIVE = (0, 0, 1, 1)
PINS = {1: 0, 2: 0, 3: 1}
FACTORS = tuple(factor for factor in product(range(3), repeat=3) if factor != (0, 0, 0))
BAD = frozenset(((0, 0, 1), (0, 1, 0), (0, 1, 1), (0, 1, 2),
                 (1, 0, 1), (1, 1, 0), (1, 1, 1), (1, 1, 2),
                 (2, 0, 1), (2, 1, 1), (2, 2, 0)))


def rank(core):
    dual = tuple(reversed(core))
    padded = dual + (0, 0)
    occurrences = [i for i in range(len(dual)) if padded[i:i+3] in BAD]
    return [len(occurrences), sum(len(dual)-i for i in occurrences)]


def invalid_core(context):
    return context[-2:] in ((1, 0), (1, 1)) or context == (0, 2, 2)


def free_zero_graph():
    initial = (0, 0, 0, 0, 0)
    reached, queue = {initial}, deque([initial])
    while queue:
        carry, i1, i2, o1, o2 = queue.popleft()
        for a in range(3):
            if invalid_core((i1, i2, a)):
                continue
            b = 2 if carry else int(a == 2)
            assert not invalid_core((o1, o2, b))
            target = (carry ^ int(a != 0), i2, a, o2, b)
            if target not in reached:
                reached.add(target)
                queue.append(target)
    for carry, i1, i2, o1, o2 in reached:
        for c in (0, 1):
            assert not invalid_core((o1, o2, 2 if carry else c))
    return {"initial": list(initial), "states": [list(s) for s in sorted(reached)],
            "free_Phi_zero_invariance_claimed": True}


def original_left(row, clock):
    return sum(((row >> (clock-j)) & 1) << (j-1) for j in range(1, clock+1))


def origin_case(T, blocks=16):
    history = origin(T)
    core, cores = (), [[]]
    for t, row in enumerate(history[:-1]):
        core = quotient_step(core, (row >> t) & 1)
        assert signature(core) == original_left(history[t+1], t+1)
        cores.append(list(core))
    right = driven(history[-1] >> (T+1), 4*blocks)
    future = full_history(history[-1], 4*blocks)
    left, left_cores = [original_left(history[-1], T)], [list(core)]
    for t in range(4*blocks):
        left.append(left_step(left[-1], DRIVE[t % 4]))
        core = quotient_step(core, DRIVE[t % 4])
        assert signature(core) == left[-1]
        left_cores.append(list(core))
    columns = packed_completion(right)
    defects = [(history[-1] >> T & 1)]
    defects += [(column & 1) ^ ((history[-1] >> (T-j) & 1) if j <= T else 0)
                for j, column in enumerate(columns[1:], 1)]
    errors = [(row >> (T+t) & 1) ^ DRIVE[t % 4] for t, row in enumerate(future)]
    return {"onset": T, "complete_singleton_history_hex": [hex(row) for row in history + future[1:]],
            "actual_origin_cores": cores, "driven_left_rows_hex": [hex(row) for row in left],
            "driven_left_cores": left_cores, "driven_right_rows_hex": [hex(row) for row in right],
            "inverse_columns_hex": [hex(column) for column in columns],
            "origin_defects": defects, "actual_center_errors": errors,
            "A0_entry_block": next(k for k, row in enumerate(right[::4]) if row & 3),
            "infinite_center_compatibility": False}


def factor_counts(core):
    dual = tuple(reversed(core)) + (0, 0)
    counts = {factor: 0 for factor in FACTORS}
    for i in range(len(dual) - 2):
        factor = dual[i:i+3]
        if factor != (0, 0, 0):
            counts[factor] += 1
    return [counts[factor] for factor in FACTORS]


def left_step(row, boundary):
    return (row >> 1) ^ (row | (row << 1)) ^ (boundary * (1 - (row & 1)))


def left_block(row):
    rows = [row]
    for boundary in DRIVE:
        rows.append(left_step(rows[-1], boundary))
    return rows


def macro(core):
    p = []
    interior = core
    for _ in range(4):
        p.append(pair_parity(interior))
        interior = interior_step(interior)
    if p != [p[0]]*4:
        return None
    return normalize_deep(interior + (2*p[0], 0, 0, 2))


def sequential_macro(core):
    for phase, boundary in enumerate(DRIVE):
        if phase in PINS and pair_parity(core) != PINS[phase]:
            return None
        core = quotient_step(core, boundary)
    return core


def trajectory(core, limit=32):
    words, values, rows = [core], [signature(core)], []
    for _ in range(limit):
        following = macro(words[-1])
        if following is None:
            return {"words": [list(word) for word in words], "signatures_hex": [hex(v) for v in values],
                    "physical_left_blocks_hex": rows, "terminated": True,
                    "successful_macros": len(words)-1}
        block = left_block(values[-1])
        assert values[-1] & 15 in (0, 15)
        assert block[-1] == signature(following)
        words.append(following)
        values.append(block[-1])
        rows.append([hex(v) for v in block])
    return {"words": [list(word) for word in words], "signatures_hex": [hex(v) for v in values],
            "physical_left_blocks_hex": rows, "terminated": False,
            "successful_macros": limit}


def main():
    guard = [{"input": value, "rows_hex": [hex(row) for row in left_block(value)],
              "trace": [row & 1 for row in left_block(value)[:4]],
              "accepted": value in (0, 15)} for value in range(16)]
    lengths, growth = [], None
    accepted_examples = {0: None, 1: None}
    two_macros = 0
    increases = [0]*len(FACTORS)
    decreases = [0]*len(FACTORS)
    dominance = None
    longest = None
    rank_statistics = {"phi_drops": 0, "flat_positive_phi_position_drops": 0, "zero_phi_steps": 0}
    position_example = None
    flat_counts = {a: [0, 0, 0] for a in (1, 2)}
    flat_increases = {}
    flat_two_counts = {a: [0, 0, 0] for a in (1, 2)}
    flat_two_increases, flat_two_changes, flat_two_pairs = {}, {}, {}
    for length in range(11):
        words = [()] if length == 0 else (prefix + rest for prefix in ((1,), (2,))
                                          for rest in product(range(3), repeat=length-1))
        tested, accepted, changes = 0, 0, {}
        for word in words:
            tested += 1
            following = macro(word)
            assert following == sequential_macro(word)
            if following is not None:
                accepted += 1
                branch = signature(word) & 1
                if accepted_examples[branch] is None:
                    accepted_examples[branch] = list(word)
                delta = len(following) - length
                changes[delta] = changes.get(delta, 0) + 1
                assert left_block(signature(word))[-1] == signature(following)
                before_rank, after_rank = rank(word), rank(following)
                assert after_rank[0] <= before_rank[0]
                if after_rank[0] < before_rank[0]:
                    rank_statistics["phi_drops"] += 1
                elif before_rank[0] > 0:
                    assert after_rank[1] <= before_rank[1] - 2*before_rank[0]
                    rank_statistics["flat_positive_phi_position_drops"] += 1
                    if position_example is None:
                        position_example = trajectory(word)
                else:
                    assert after_rank == before_rank == [0, 0]
                    rank_statistics["zero_phi_steps"] += 1
                    if word:
                        for a in (1, 2):
                            diff = following.count(a)-word.count(a)
                            flat_counts[a][1+(diff > 0)-(diff < 0)] += 1
                            if diff > 0 and a not in flat_increases:
                                flat_increases[a] = trajectory(word)
                if delta > 0 and growth is None:
                    growth = trajectory(word)
                if macro(following) is not None:
                    two_macros += 1
                    if before_rank[0] == 0 and word:
                        pair = str(signature(word) & 1)+str(signature(following) & 1)
                        flat_two_pairs[pair] = flat_two_pairs.get(pair, 0)+1
                        for a in (1, 2):
                            diff = following.count(a)-word.count(a)
                            flat_two_counts[a][1+(diff > 0)-(diff < 0)] += 1
                            if diff > 0 and a not in flat_two_increases:
                                flat_two_increases[a] = trajectory(word)
                            if diff == 0 and pair[0] != pair[1] and a not in flat_two_changes:
                                flat_two_changes[a] = trajectory(word)
                    before, after = factor_counts(word), factor_counts(following)
                    for i, (a, b) in enumerate(zip(before, after)):
                        increases[i] += b > a
                        decreases[i] += b < a
                    if all(b >= a for a, b in zip(before, after)) and dominance is None:
                        dominance = {"trajectory": trajectory(word), "before": before, "after": after}
                    if longest is None:
                        longest = trajectory(word)
                    else:
                        run = trajectory(word)
                        if run["successful_macros"] > longest["successful_macros"]:
                            longest = run
        lengths.append({"length": length, "tested": tested, "accepted": accepted,
                        "length_changes": changes})
    pumps = []
    for n in (0, 1, 2, 4, 8, 16, 32, 64):
        word = (1,) + (0,)*(4*n+3)
        following = macro(word)
        assert following is not None and len(following) == len(word) + 2
        pumps.append({"n": n, "trajectory": trajectory(word)})
    sources = [Path(__file__), HERE / "PREREGISTRATION.md", HERE / "finite_bridge.py", HERE / "origin_defects.py",
               ROOT / "experiments/rule30/period3_active_core.py",
               ROOT / "experiments/rule30/period3_signature.py",
               ROOT / "experiments/rule30/tp3-image-rank/RESULTS-CORE-DUALITY.md"]
    data = {"drive": list(DRIVE), "physical_pins": PINS, "guard_cases": guard,
            "normalized_length_census": lengths, "first_growth_trajectory": growth,
            "shortest_accepted_words": accepted_examples,
            "length_growth_family_controls": pumps,
            "rank_statistics": rank_statistics,
            "free_zero_invariant": free_zero_graph(),
            "position_drop_trajectory": position_example,
            "flat_letter_count_probe": {"decrease_equal_increase": flat_counts,
                                        "increase_witnesses": flat_increases,
                                        "bounded_length": 10, "used_as_universal_rank_proof": False},
            "flat_two_macro_count_probe": {"decrease_equal_increase": flat_two_counts,
                                           "branch_pairs": flat_two_pairs,
                                           "increase_witnesses": flat_two_increases,
                                           "flat_changed_branch": flat_two_changes,
                                           "bounded_length": 10, "used_as_universal_rank_proof": False},
            "origin_controls": [origin_case(T) for T in (6, 20)],
            "factor_rank_probe": {"factors": [list(factor) for factor in FACTORS],
                                  "two_macro_transitions": two_macros,
                                  "increase_counts": increases, "decrease_counts": decreases,
                                  "dominance_witness": dominance,
                                  "longest_census_trajectory": longest,
                                  "used_as_universal_rank_proof": False},
            "all_onset_exclusion_proved": False, "representatives_closed": [],
            "all_finite_left_mortality_proved": False,
            "scope": "Exact strengthened left guard and four-step core specialization; length rank test",
            "source_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                              for path in sources}}
    (HERE / "left_guard.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps({"length_census": lengths, "shortest_accepted_words": accepted_examples,
                      "first_growth_trajectory": growth,
                      "pump_controls": [[p["n"], p["trajectory"]["successful_macros"], p["trajectory"]["terminated"]]
                                        for p in pumps],
                      "factor_rank_probe": data["factor_rank_probe"],
                      "all_finite_left_mortality_proved": False}))


if __name__ == "__main__":
    main()
