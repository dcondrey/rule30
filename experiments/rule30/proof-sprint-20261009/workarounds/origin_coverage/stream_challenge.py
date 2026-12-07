from __future__ import annotations

import hashlib
import json
from pathlib import Path

from finite_bridge import capture, origin
from left_completion import completion

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def spatial_block(right, current, next_head):
    return ((current >> 1) | (next_head << 3)) ^ (current | right)


def legal_case(seed):
    row, rows, heads = seed, [seed], []
    first_capture = None
    for k in range(65):
        heads.append(row & 1)
        cap = capture(row)
        if cap is not None and first_capture is None:
            first_capture = {"block": k, "closed_prefix": cap}
        if k < 64:
            for boundary in (0, 0, 1, 1):
                row = ((row << 1) | boundary) ^ (row | (row >> 1))
                rows.append(row)
    columns = completion(heads, 128)
    pairs = [(j, k) for j in range(1, 129)
             for k in range((len(columns[j]) - 3) // 4)
             if not any(columns[j - 1][4*k:4*k+4])
             and not any(columns[j][4*k:4*k+4])]
    best = {"length": 0}
    for k in range(64):
        start = None
        for j in range(129):
            sample = columns[j][4*k:4*k+4]
            if len(sample) == 4 and not any(sample):
                if start is None:
                    start = j
                if j - start + 1 > best["length"]:
                    best = {"length": j - start + 1, "first_depth": start,
                            "last_depth": j, "block": k}
            else:
                start = None
    initial = sum(columns[j][0] << (128 - j) for j in range(1, 129)) + (seed << 129)
    full_rows = [initial]
    for _ in range(128):
        value = full_rows[-1]
        full_rows.append((value << 2) ^ ((value << 1) | value))
    assert all((value >> (128 + t)) & 1 == (0, 0, 1, 1)[t % 4]
               for t, value in enumerate(full_rows))
    return {"seed": seed, "right_rows_hex": [hex(value) for value in rows],
            "e": heads, "inverse_depth": 128, "first_zero_pair": list(min(pairs)),
            "zero_pair_count": len(pairs), "largest_checked_zero_run": best,
            "capture": first_capture,
            "full_completion": {"initial_low_position": -128,
                                "initial_length": 129 + seed.bit_length(),
                                "rows_hex": [hex(value) for value in full_rows],
                                "center_matches_through": 128},
            "singleton_origin": False, "infinite_center_compatibility": False}


def endpoints(T, a, r, q):
    return a + int(r > 0), 2*a + q + (T + 2*r - 1) // 4


def window_case(T, a, r, q):
    t0, Q = T + 4*a + r, 4*q
    U, m = 2*t0 + 2*Q, t0 + Q
    A, B = endpoints(T, a, r, q)
    count = (U - T) // 4 + 1
    e = [int(k % q == 0) for k in range(count)]
    columns = completion(e, m)
    compared = [columns[m][t0 - T], columns[m][t0 - T + Q]]
    assert compared[0] == compared[1]
    cropped = e.copy()
    cropped[B + q] ^= 1
    return {"onset": T, "first_block": a, "phase_offset": r, "block_period": q,
            "first_compared_head": A, "last_compared_head": B,
            "last_required_head": B + q, "response_onset": t0,
            "center_horizon": U, "inverse_depth": m, "e": e,
            "equal_inverse_edge_bits": compared, "short_interval_e": cropped,
            "short_interval_failure_time": T + 4*B,
            "response_kind": "Synthetic A0 inverse-cone control",
            "singleton_origin": False, "infinite_center_compatibility": False}


def nonconstant_case(case, T, a, q, singleton_right_origin):
    e = case["e"]
    A, B = endpoints(T, a, 0, q)
    assert all(e[k] == e[k + q] for k in range(A, B + 1))
    A1, B1 = endpoints(T, a, 0, 1)
    assert any(e[k] != e[k + 1] for k in range(A1, B1 + 1))
    t0 = T + 4*a
    data = {"seed": case["seed"], "onset": T, "first_block": a,
            "block_period": q, "first_compared_head": A, "last_compared_head": B,
            "last_required_head": B + q, "response_onset": t0,
            "center_horizon": 2*t0 + 8*q,
            "head_word": e[A:B+q+1], "existing_capture_block": case["capture"]["block"],
            "q1_window_at_same_start": False,
            "singleton_right_origin": singleton_right_origin,
            "infinite_center_compatibility": False}
    if singleton_right_origin:
        history = origin(T)
        assert history[-1] >> (T + 1) == case["seed"]
        data["complete_singleton_origin_rows_hex"] = [hex(value) for value in history]
        row = history[-1]
        for t in range(T, data["center_horizon"] + 1):
            if (row >> t) & 1 != (0, 0, 1, 1)[(t - T) % 4]:
                data["actual_first_center_mismatch"] = t
                break
            row = (row << 2) ^ ((row << 1) | row)
    return data


def free_stream_control():
    e = [k.bit_count() % 2 for k in range(512)]
    checks = []
    for a in range(33):
        for r in range(4):
            for q in range(1, 65):
                A, B = endpoints(6, a, r, q)
                mismatch = next(k for k in range(A, B + 1) if e[k] != e[k + q])
                checks.append([a, r, q, mismatch])
    assert all(any(e[k] != e[a] for k in range(a + 1, 2*a + 4)) for a in range(129))
    return {"onset": 6, "e_word": "".join(map(str, e)),
            "window_mismatch_witnesses": checks,
            "generator": "e_k=popcount(k) mod 2; fixed point of 0->01,1->10",
            "response_kind": "Synthetic unrestricted A0 inverse stream",
            "legal_finite_right_response_asserted": False,
            "singleton_origin": False, "infinite_center_compatibility": False,
            "theorem_scope": "For T>=5 this free stream has no adequate bridge window at any phase, by overlap-freeness; it does not refute legal-tail coverage"}


def main():
    cases = [legal_case(seed) for seed in (7, 38, 59, 94)]
    data = {"spatial_block_table": [spatial_block(R, C, head)
                                   for R in range(16) for C in range(16) for head in range(2)],
            "finite_autonomous_pair_machine": False,
            "legal_cases": cases,
            "window_controls": [window_case(T, a, r, q)
                                for T in (0, 1, 2, 3, 6, 20) for a in (0, 1)
                                for r in range(4) for q in (1, 2, 3, 7, 9)],
            "nonconstant_legal_windows": [nonconstant_case(cases[0], 3, 5, 9, True),
                                          nonconstant_case(cases[-1], 0, 5, 7, False)],
            "free_stream_negative_control": free_stream_control(),
            "all_onset_exclusion_proved": False, "representatives_closed": [],
            "scope": "Exact full-stream transition and all-phase bridge endpoints; refuted zero-pair invariant; no coverage/rank proof",
            "source_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                              for path in (Path(__file__), HERE / "left_completion.py",
                                           HERE / "finite_bridge.py", HERE / "PREREGISTRATION.md")}}
    (HERE / "stream_challenge.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps({"spatial_assignments": 512, "window_controls": len(data["window_controls"]),
                      "zero_pair_witnesses": [[c["seed"], c["first_zero_pair"]] for c in cases],
                      "nonconstant_windows": [[c["seed"], c["onset"], c["first_block"], c["block_period"]]
                                              for c in data["nonconstant_legal_windows"]],
                      "free_stream_window_failures": len(data["free_stream_negative_control"]["window_mismatch_witnesses"]),
                      "all_onset_exclusion_proved": False}))


if __name__ == "__main__":
    main()
