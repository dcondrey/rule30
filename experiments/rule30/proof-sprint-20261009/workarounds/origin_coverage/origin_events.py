from __future__ import annotations

import hashlib
import json
from pathlib import Path

from finite_bridge import CAP_PATH, capture, origin
from left_completion import DRIVE, completion

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
ANCHOR_DIFFERENCE_ANF = (0, 7, 9, 11, 14, 16, 20, 26, 29)


def candidate(e):
    row = [e[i] ^ e[i + 1] for i in range(5, 0, -1)]
    for _ in range(2):
        row = [row[i] ^ (row[i + 1] | row[i + 2]) for i in range(len(row) - 2)]
    return 1 ^ row[0]


def legal_case(seed):
    row, right_rows, heads, cap_case = seed, [seed], [], None
    for k in range(65):
        heads.append(row & 1)
        closed = capture(row)
        if closed is not None and cap_case is None:
            cap_case = {"block": k, "row": str(row), "closed_prefix": closed}
        if k >= 7 and cap_case is not None:
            break
        for boundary in DRIVE:
            row = ((row << 1) | boundary) ^ (row | (row >> 1))
            right_rows.append(row)
    else:
        raise RuntimeError(f"seed {seed} did not capture within the registered 64 blocks")
    columns = completion(heads[:8], 28)
    initial = sum(columns[j][0] << (28 - j) for j in range(1, 29)) + (seed << 29)
    full_rows = [initial]
    for _ in range(28):
        value = full_rows[-1]
        full_rows.append((value << 2) ^ ((value << 1) | value))
    assert all((value >> (28 + t)) & 1 == DRIVE[t % 4] for t, value in enumerate(full_rows))
    return {"seed": seed, "right_rows_hex": [hex(value) for value in right_rows],
            "e": heads, "capture": cap_case, "phase_3_depth_21": columns[21][3],
            "candidate_phase_3_depth_21": candidate(heads[:7]),
            "full_completion": {"initial_low_position": -28,
                                "initial_length": 29 + seed.bit_length(),
                                "rows_hex": [hex(value) for value in full_rows],
                                "center_matches_through": 28},
            "singleton_origin": False, "infinite_center_compatibility": False}


def window_case(onset, first_block, value):
    entry_deadline = (onset + 7) // 4
    last_block = 2 * first_block + entry_deadline
    response_onset = onset + 4 * first_block
    upper = 2 * response_onset + 8
    count = (upper - onset) // 4 + 1
    e = [k % 2 if k < first_block else value for k in range(count)]
    depth = response_onset + 4
    columns = completion(e, depth)
    compared = [columns[depth][4 * first_block], columns[depth][4 * first_block + 4]]
    assert compared[0] == compared[1]
    cropped = e.copy()
    cropped[last_block] ^= 1
    failing_comparison = onset + 4 * (last_block - 1)
    assert response_onset <= failing_comparison <= 2 * response_onset + 3
    return {"onset": onset, "first_block": first_block, "constant_e": value,
            "entry_deadline": entry_deadline, "last_required_block": last_block,
            "response_onset": response_onset, "center_horizon": upper,
            "e": e, "inverse_depth": depth, "equal_inverse_edge_bits": compared,
            "short_interval_e": cropped, "short_interval_failure_time": failing_comparison,
            "singleton_origin_rows_hex": [hex(row) for row in origin(onset)],
            "response_kind": "Synthetic A0 inverse-cone control; not an actual singleton right response",
            "infinite_center_compatibility": False}


def main():
    truth = []
    for word in range(128):
        e = [word >> i & 1 for i in range(7)]
        truth.append(completion(e, 21)[21][3])
    cases = [legal_case(seed) for seed in (7, 38, 59, 94)]
    pair = [case for case in cases if case["seed"] in (38, 59)]
    assert pair[0]["e"][:7] == [1 ^ bit for bit in pair[1]["e"][:7]]
    assert pair[0]["phase_3_depth_21"] != pair[1]["phase_3_depth_21"]
    first_complement_failure = next(k for k in range(len(pair[1]["e"]))
                                    if (pair[0]["e"][k] if k < len(pair[0]["e"])
                                        else int(pair[0]["capture"]["closed_prefix"]["mask"][0]))
                                    == pair[1]["e"][k])
    data = {"drive": list(DRIVE), "depth_21_truth_table": truth,
            "anchor_difference_variables": ["e1", "d1", "d2", "d3", "d4"],
            "anchor_difference_anf_masks": list(ANCHOR_DIFFERENCE_ANF),
            "legal_cases": cases, "same_finite_difference_pair": [38, 59],
            "first_complement_failure_block": first_complement_failure,
            "window_cases": [window_case(T, a, e) for T in (0, 1, 2, 3, 6, 20)
                             for a in (0, 1) for e in (0, 1)],
            "scope": "Exact spatial identities and necessary origin-clock event deadlines; no coverage or representative exclusion",
            "all_onset_exclusion_proved": False,
            "source_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                              for path in (Path(__file__), HERE / "left_completion.py",
                                           HERE / "finite_bridge.py", CAP_PATH)}}
    (HERE / "origin_events.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps({"spatial_assignments": len(truth), "legal_seeds": [case["seed"] for case in cases],
                      "same_difference_pair": [38, 59], "first_complement_failure_block": first_complement_failure,
                      "window_examples": len(data["window_cases"]), "all_onset_exclusion_proved": False}))


if __name__ == "__main__":
    main()
