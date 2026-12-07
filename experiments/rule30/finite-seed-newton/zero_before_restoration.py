"""Check the smaller-input transfer across a zero and a restoration."""

from __future__ import annotations

import json
from pathlib import Path

from buffered_suffix_reduction import ROWS
from defect_rank import assemble, normalize
from raw_parent_reduction import numbered_raw_orbit, quiet_parent, raw_orbit
from zero_parent_reduction import exact_parent
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent
SOURCE_ROWS = tuple(dict.fromkeys(ROWS + (3814, 18907394, 9626)))


def audit() -> dict:
    cases = []
    sources = []
    excluded = []
    for row in SOURCE_ROWS:
        observed = raw_orbit(row, 100)
        stop = next((k for k, (debt, core) in enumerate(observed)
                     if debt < 0 or core & 16383 in cap_states()), None)
        checked = stop if stop is not None else 100
        last = checked - 1 if stop is not None else checked
        assert numbered_raw_orbit(row, checked) == observed[:checked + 1]
        repeated = []
        if row in (1154, 18907394):
            repeated = [[observed[k][0], observed[k + 1][0]] for k in (6, 21)]
            assert repeated[0] == repeated[1]
            assert repeated[0][1] == repeated[0][0] + 1
        if row == 3814:
            assert stop == 17 and observed[stop][1] & 16383 in cap_states()
            assert all(debt >= 0 for debt, _ in observed[:stop + 1])
        hits = []
        for start in range(last - 1):
            if observed[start + 1][0] != observed[start][0]:
                continue
            change = observed[start + 2][0] - observed[start + 1][0]
            if change not in (1, 2):
                continue
            p, u, v = (observed[k][1] for k in range(start, start + 3))
            q = assemble(change - 1, v)
            if q & 3 != 2:
                excluded.append({"source": row, "start": start, "p": p,
                                 "change": change, "q": q,
                                 "reason": "q does not start01"})
                continue
            assert normalize(p) == (0, p) and p & 3 == 2
            assert normalize(q) == (change - 1, v)
            assert exact_parent(u) == (p, 0)
            assert exact_parent(v) == (u, change)
            assert quiet_parent(q) is None
            assert q.bit_length() == p.bit_length() + 1
            remaining = last - start - 2
            tail = raw_orbit(q, remaining)
            tail_stop = next((k for k, (debt, core) in enumerate(tail)
                              if debt < 0 or core & 16383 in cap_states()), None)
            tail_checked = tail_stop if tail_stop is not None else remaining
            tail_last = tail_checked - 1 if tail_stop is not None else tail_checked
            tail = tail[:tail_checked + 1]
            assert numbered_raw_orbit(q, tail_checked) == tail
            lifted = raw_orbit(p, tail_checked + 2)
            assert lifted[:2] == ((0, p), (0, u))
            assert lifted[2:] == tuple((debt + 1, core) for debt, core in tail)
            assert numbered_raw_orbit(p, tail_checked + 2) == lifted
            prefix_units = int(change == 1)
            parent_allowance = p.bit_length() // 4
            child_allowance = q.bit_length() // 4
            extra = prefix_units + int(q.bit_length() % 4 == 0)
            parent_units = prefix_units
            child_units = 0
            endpoints = []
            for end in range(tail_last + 1):
                if end:
                    child_units += int(tail[end][0] - tail[end - 1][0] == 1)
                    parent_units += int(lifted[end + 2][0] - lifted[end + 1][0] == 1)
                assert all(debt >= 0 and core & 16383 not in cap_states()
                           for debt, core in lifted[:end + 3])
                assert parent_units == child_units + prefix_units
                assert (parent_units - parent_allowance
                        == child_units - child_allowance + extra)
                if child_units > child_allowance:
                    assert parent_units > parent_allowance
                endpoints.append({"q_endpoint": end, "p_endpoint": end + 2,
                                  "q_units": child_units, "p_units": parent_units,
                                  "counter_excess_increment": extra})
            if tail_last >= 0:
                hits.append(len(cases))
                cases.append({"source": row, "start": start, "p": p, "u": u,
                              "v": v, "q": q, "change": change,
                              "p_width": p.bit_length(), "q_width": q.bit_length(),
                              "q_is_quiet_root": True,
                              "checked_q_endpoint": tail_last,
                              "q_first_exit_in_checked_prefix": tail_stop,
                              "p_allowance": parent_allowance,
                              "q_allowance": child_allowance,
                              "q_orbit": [list(state) for state in tail],
                              "p_orbit": [list(state) for state in lifted],
                              "endpoints": endpoints})
        sources.append({"raw_row": row, "sigma": normalize(row)[0],
                        "core": normalize(row)[1], "first_game_exit": stop,
                        "checked_last_endpoint": last, "cases": hits,
                        "repeated_unit_intervals_at_6_and_21": repeated})
    assert any((case["p"], case["u"], case["v"], case["q"])
               == (163362, 2434186, 2508, 321026) for case in cases)
    assert {case["change"] for case in cases} == {1, 2}
    return {"substance": "certified finite computation; universal transfer proved separately",
            "sources": sources, "cases": cases, "excluded": excluded}


if __name__ == "__main__":
    report = audit()
    (HERE / "zero-before-restoration-verification.json").write_text(
        json.dumps(report, indent=2) + "\n")
    print(json.dumps({"sources": len(report["sources"]),
                      "cases": len(report["cases"]),
                      "endpoints": sum(len(case["endpoints"]) for case in report["cases"]),
                      "unit_cases": sum(case["change"] == 1 for case in report["cases"]),
                      "double_cases": sum(case["change"] == 2 for case in report["cases"]),
                      "excluded_non01": len(report["excluded"])}))
