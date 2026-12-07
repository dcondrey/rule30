from __future__ import annotations

import hashlib
import json
from collections import deque
from pathlib import Path

from finite_bridge import origin

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
SUSTAIN = ROOT / "experiments/rule30/finite-row-sustain/generated/sustain_state.json"
DRIVE = (0, 0, 1, 1)


def bounded_rectangle_searches():
    count = 1 << 16
    mask = (1 << count) - 1
    variables = []
    for i in range(16):
        if i < 3:
            raw = bytes([(0xaa, 0xcc, 0xf0)[i]]) * (count // 8)
        else:
            stride = 1 << (i - 3)
            raw = (bytes(stride) + bytes([255]) * stride) * (count // (16 * stride))
        variables.append(int.from_bytes(raw, "little"))
    admissible = mask
    for i in range(14):
        admissible &= mask ^ ((mask ^ variables[i]) & variables[i+1] & (mask ^ variables[i+2]))

    def search(heads, allowed, depth):
        previous = [mask if t % 4 >= 2 else 0 for t in range(64)]
        current = [heads[t//4] if t % 4 == 0 else mask if t % 4 == 3 else 0 for t in range(63)]
        recent = deque(maxlen=7)
        for j in range(1, depth + 1):
            recent.append(mask ^ (current[0] | current[1] | current[2] | current[3]))
            if len(recent) == 7:
                possible = allowed
                for zero in recent:
                    possible &= zero
                if possible:
                    word = (possible & -possible).bit_length() - 1
                    return {"word": word, "first_depth": j-6, "last_depth": j}
            current, previous = [current[t+1] ^ (current[t] | previous[t])
                                 for t in range(len(current) - 1)], current
        return None

    free = search(variables, mask, 60)
    filtered = search(variables, admissible, 60)
    legal = variables[0] | variables[1]
    row, heads, history = variables, [], [variables]
    for t in range(61):
        if t % 4 == 0:
            heads.append(row[0])
        if t < 60:
            boundary = mask if DRIVE[t % 4] else 0
            row = [(row[i-1] if i else boundary)
                   ^ ((row[i] if i < len(row) else 0)
                      | (row[i+1] if i+1 < len(row) else 0)) for i in range(len(row) + 1)]
            history.append(row)
    assert len(history) == 61 and len(history[-1]) == 76
    return {"free_prefixes": count, "free_witness": free,
            "no010_prefixes": admissible.bit_count(), "no010_witness": filtered,
            "legal_states": legal.bit_count(), "legal_inverse_depth": 56,
            "legal_witness": search(heads, legal, 56), "complete_legal_rows_retained": len(history),
            "used_as_all_onset_coverage": False}


def driven(seed, horizon):
    rows = [seed]
    for t in range(horizon):
        row = rows[-1]
        rows.append(((row << 1) | DRIVE[t % 4]) ^ (row | (row >> 1)))
    return rows


def full_history(initial, horizon):
    rows = [initial]
    for _ in range(horizon):
        row = rows[-1]
        rows.append((row << 2) ^ ((row << 1) | row))
    return rows


def packed_completion(rows):
    horizon = len(rows) - 1
    center = sum(DRIVE[t % 4] << t for t in range(horizon + 1))
    response = sum((rows[t] & 1) << t for t in range(horizon))
    previous = center
    current = ((center >> 1) ^ (center | response)) & ((1 << horizon) - 1)
    columns = [center, current]
    for depth in range(2, horizon + 1):
        current, previous = (((current >> 1) ^ (current | previous))
                             & ((1 << (horizon - depth + 1)) - 1), current)
        columns.append(current)
    return columns


def defect_case(initial, half_width, horizon):
    seed = initial >> (half_width + 1)
    right = driven(seed, horizon)
    columns = packed_completion(right)
    actual = full_history(initial, horizon)
    errors = [(row >> (half_width + t) & 1) ^ DRIVE[t % 4]
              for t, row in enumerate(actual)]
    defects = [(initial >> half_width & 1) ^ DRIVE[0]]
    defects += [(column & 1) ^ ((initial >> (half_width - j) & 1)
                               if j <= half_width else 0)
                for j, column in enumerate(columns[1:], 1)]
    first = next((j for j, bit in enumerate(defects) if bit), None)
    assert first == next((j for j, bit in enumerate(errors) if bit), None)
    return {"initial_hex": hex(initial), "initial_low_position": -half_width,
            "initial_length": 2*half_width + 1, "horizon": horizon,
            "right_seed": str(seed), "right_rows_hex": [hex(row) for row in right],
            "inverse_columns_hex": [hex(column) for column in columns],
            "actual_full_rows_hex": [hex(row) for row in actual],
            "origin_defects": defects, "actual_center_errors": errors,
            "first_origin_defect": first, "first_center_mismatch": first,
            "later_vector_disagreements": [j for j, (a, b) in enumerate(zip(defects, errors)) if a != b],
            "infinite_center_compatibility": False}


def singleton_case(T):
    history = origin(T)
    case = defect_case(history[-1], T, 16)
    case.update(onset=T, singleton_origin=True,
                complete_singleton_history_hex=[hex(row) for row in history]
                + case["actual_full_rows_hex"][1:])
    return case


def sustain_case():
    state = json.loads(SUSTAIN.read_text())
    record = next(r for r in state["results"] if r.get("rule") == 30
                  and r.get("word") == "0011" and r.get("phase") == 0 and r.get("W") == 86)
    assert record["T"] == 100
    initial = sum(int(bit) << i for i, bit in enumerate(record["witness"]))
    case = defect_case(initial, 86, 104)
    assert case["first_center_mismatch"] == 101
    assert int(case["right_seed"]) & 3
    case.update(singleton_origin=False, source_record={k: record[k] for k in
                ("rule", "word", "phase", "W", "T", "witness")},
                zero_rectangle={"first_depth": 90, "last_depth": 96,
                                "first_time": 0, "last_time": 3},
                zero_initial_interval={"first_depth": 87, "last_depth": 99})
    return case


def legal_case(seed, kind, birth_gap=None):
    rows = driven(seed, 44)
    heads = [row & 1 for row in rows[::4]]
    if kind == "triggered three-one run is not a permanent latch":
        assert heads[:5] == [0, 1, 1, 1, 0]
    else:
        assert heads[:2] == [0, 1] and heads[birth_gap:birth_gap+2] == [0, 1]
    columns = packed_completion(rows[:41])
    initial = sum((columns[j] & 1) << (40 - j) for j in range(1, 41)) + (seed << 41)
    full = full_history(initial, 40)
    assert all((row >> (40 + t) & 1) == DRIVE[t % 4] for t, row in enumerate(full))
    return {"seed": seed, "right_rows_hex": [hex(row) for row in rows], "e": heads,
            "refuted_claim": kind, "birth_gap": birth_gap,
            "full_completion": {"initial_low_position": -40,
                                "initial_length": 41 + seed.bit_length(),
                                "rows_hex": [hex(row) for row in full],
                                "center_matches_through": 40},
            "singleton_origin": False, "infinite_center_compatibility": False}


def main():
    pulse = []
    for seed in range(512):
        if seed & 3:
            rows = driven(seed, 8)
            heads = [rows[t] & 1 for t in (0, 4, 8)]
            assert heads != [0, 1, 0]
            if heads[:2] == [0, 1]:
                assert rows[4] & 7 == 7
            pulse.append({"seed": seed, "heads": heads, "next_prefix3": rows[4] & 7,
                          "rows_hex": [hex(row) for row in rows]})
    data = {"pulse_cases": pulse, "singleton_cases": [singleton_case(T) for T in (3, 6, 20)],
            "legal_zero_rectangle": sustain_case(),
            "legal_event_counterexamples": [legal_case(48118, "triggered three-one run is not a permanent latch")]
            + [legal_case(seed, "births need not be separated by seven blocks", gap)
               for seed, gap in ((1019926, 4), (516771702, 6), (7621288510, 7))],
            "free_rectangle_words": [{"word": 202, "head_count": 16, "first_depth": 22, "last_depth": 28},
                                     {"word": 102, "head_count": 16, "first_depth": 26, "last_depth": 32}],
            "bounded_rectangle_searches": bounded_rectangle_searches(),
            "exploratory_observations": {"unverified_unsat_head_word": "011001100",
                                         "unverified_unsat_rectangle_last_depths": [32, 40, 56, 80],
                                         "unverified_unsat_birth_gaps": [3, 5],
                                         "legal_16bit_A0_search": {"states": 49152, "inverse_depth": 56,
                                                                   "zero_rectangles_found": 0},
                                         "terminated_rectangle_query": {"last_depth": 128, "session": 85778,
                                                                         "exit_code": 143, "answer": None},
                                         "used_as_mathematical_proof": False},
            "all_onset_exclusion_proved": False, "representatives_closed": [],
            "scope": "Exact legal pulse constraint, finite-origin reduction validation and legal counterexamples; no coverage rank",
            "source_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                              for path in (Path(__file__), HERE / "finite_bridge.py", HERE / "PREREGISTRATION.md",
                                           SUSTAIN, ROOT / "experiments/rule30/finite-row-sustain/sustain_sat.py")}}
    (HERE / "origin_defects.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps({"pulse_assignments": len(pulse), "births_checked": sum(c["heads"][:2] == [0, 1] for c in pulse),
                      "singleton_first_defects": [[c["onset"], c["first_origin_defect"]] for c in data["singleton_cases"]],
                      "legal_zero_rectangle": data["legal_zero_rectangle"]["zero_rectangle"],
                      "sustain_first_mismatch": data["legal_zero_rectangle"]["first_center_mismatch"],
                      "all_onset_exclusion_proved": False}))


if __name__ == "__main__":
    main()
