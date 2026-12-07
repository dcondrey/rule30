"""Check the first-counter reduction across an exact unit predecessor."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import normalize
from raw_parent_reduction import numbered_raw_orbit, raw_orbit
from surplus_ancestry import ROWS
from zero_parent_reduction import exact_parent
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent


def certificate_rank(width: int, endpoint: int, original_horizon: int) -> int:
    assert width >= 2 and 0 <= endpoint <= original_horizon
    return 4 * ((original_horizon + 1) * (width // 4) + endpoint) + 3 - width % 4


def unit_ends(orbit: tuple) -> list[int]:
    return [k for k in range(1, len(orbit))
            if orbit[k][0] - orbit[k - 1][0] == 1]


def audit() -> dict:
    caps = cap_states()
    sources = []
    transfers = []
    for row in ROWS:
        observed = raw_orbit(row, 100)
        stop = next((k for k, (debt, core) in enumerate(observed)
                     if debt < 0 or core & 16383 in caps), None)
        checked = 100 if stop is None else stop
        last = checked - int(stop is not None)
        assert numbered_raw_orbit(row, checked) == observed[:checked + 1]
        repeats = []
        if row in (1154, 18907394):
            repeats = [[observed[k][0], observed[k + 1][0]] for k in (6, 21)]
            assert repeats[0] == repeats[1]
        if row == 3814:
            assert stop == 17 and observed[stop][1] & 16383 in caps
            assert all(debt >= 0 for debt, _ in observed[:stop + 1])
        sources.append({"raw_row": row, "normalized_core": normalize(row)[1],
                        "first_game_exit": stop, "checked_last_endpoint": last,
                        "repeated_intervals_at_6_and_21": repeats})

        for start in range(last):
            change = observed[start + 1][0] - observed[start][0]
            if change not in (0, 1):
                continue
            p, q = observed[start][1], observed[start + 1][1]
            if q & 3 != 2 or (change == 1 and q.bit_length() % 4 != 0):
                continue
            assert normalize(p) == (0, p) and p & 3 == 2
            assert normalize(q) == (0, q)
            assert exact_parent(q) == (p, change)
            available = last - start - 1
            tail = raw_orbit(q, available)
            tail_stop = next((k for k, (debt, core) in enumerate(tail)
                              if debt < 0 or core & 16383 in caps), None)
            tail_checked = available if tail_stop is None else tail_stop
            tail_last = tail_checked - int(tail_stop is not None)
            tail = tail[:tail_checked + 1]
            lifted = raw_orbit(p, tail_checked + 1)
            assert lifted[0] == (0, p)
            assert lifted[1:] == tuple((debt + change, core) for debt, core in tail)
            assert numbered_raw_orbit(q, tail_checked) == tail
            assert numbered_raw_orbit(p, tail_checked + 1) == lifted
            q_width, p_width = q.bit_length(), p.bit_length()
            assert p_width == q_width - 4 + 7 * change
            assert p_width // 4 == q_width // 4 - 1 + change
            old_ends = unit_ends(tail[:tail_last + 1])
            new_ends = unit_ends(lifted[:tail_last + 2])
            assert new_ends == ([1] if change else []) + [end + 1 for end in old_ends]
            thresholds = []
            for h in range(2, len(old_ends) + 1):
                old_n = old_ends[h - 1]
                new_h = h - 1 + change
                new_n = new_ends[new_h - 1]
                assert new_n == old_ends[h - 2] + 1 <= old_n
                old_rank = certificate_rank(q_width, old_n, available)
                new_rank = certificate_rank(p_width, new_n, available)
                assert new_rank < old_rank
                thresholds.append({"old_threshold": h, "new_threshold": new_h,
                                   "old_endpoint": old_n, "new_endpoint": new_n,
                                   "old_rank": old_rank, "new_rank": new_rank,
                                   "is_actual_bank_violation": h == q_width // 4 + 1})
            previous = exact_parent(p) if change else None
            transfers.append({"source": row, "start": start, "p": p, "q": q,
                              "change": change, "p_width": p_width, "q_width": q_width,
                              "p_allowance": p_width // 4, "q_allowance": q_width // 4,
                              "checked_q_endpoint": tail_last,
                              "unit_ends_q": old_ends, "unit_ends_p": new_ends,
                              "thresholds": thresholds,
                              "covered_by_104": bool(change == 1 and previous is not None
                                                     and previous[1] == 0)})

    arithmetic = []
    for residue in range(4):
        w = 16 + residue
        increment = (w + 3) // 4 - w // 4
        assert increment == int(residue != 0)
        arithmetic.append({"width_residue": residue,
                           "unit_parent_allowance_increment": increment,
                           "new_reduction_applies": residue == 0})
    assert exact_parent(4454) == (33674, 1)
    assert exact_parent(33674) is None
    return {"substance": "certified finite computation; universal reduction proved separately",
            "sources": sources, "transfers": transfers, "residue_arithmetic": arithmetic,
            "4454_exclusion": "width13 is1 mod4; exact unit parent33674 has no T parent",
            "core1_exclusion": "normalized core1 does not start01; raw130 was replayed",
            "core9_exclusion": "normalized core9 does not start01; both raw buffers were replayed"}


if __name__ == "__main__":
    report = audit()
    (HERE / "counter-allowance-reduction-verification.json").write_text(
        json.dumps(report, indent=2) + "\n")
    units = [case for case in report["transfers"] if case["change"] == 1]
    outside = [case for case in units if not case["covered_by_104"]]
    print(json.dumps({"sources": len(report["sources"]), "unit_transfers": len(units),
                      "zero_transfers": len(report["transfers"]) - len(units),
                      "thresholds": sum(len(case["thresholds"]) for case in report["transfers"]),
                      "actual_counter_thresholds": sum(test["is_actual_bank_violation"]
                          for case in report["transfers"] for test in case["thresholds"]),
                      "outside_104": len(outside), "first_outside_104": outside[:1]}))
