"""Check finite ancestral transfers with a retained surplus relay count."""

from __future__ import annotations

from functools import lru_cache
import json
from pathlib import Path

from counter_suffix_reduction import FIXTURES
from raw_parent_reduction import numbered_raw_orbit, raw_orbit
from zero_before_restoration import SOURCE_ROWS
from zero_parent_reduction import exact_parent
from defect_rank import assemble
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent
ROWS = tuple(dict.fromkeys(FIXTURES + SOURCE_ROWS + (562918, 19091814)))


def audit() -> dict:
    caps = cap_states()

    @lru_cache(None)
    def checked(row: int, horizon: int) -> tuple:
        observed = raw_orbit(row, horizon)
        stop = next((k for k, (debt, core) in enumerate(observed)
                     if debt < 0 or core & 16383 in caps), None)
        end = stop if stop is not None else horizon
        assert numbered_raw_orbit(row, end) == observed[:end + 1]
        return observed[:end + 1], end - int(stop is not None)

    sources = []
    transfers = []
    for row in ROWS:
        original, last = checked(row, 100)
        source_hits = 0
        for start in range(last):
            p = original[start][1]
            if p & 3 != 2:
                continue
            before, parent_last = checked(p, last - start)
            counts = [0]
            for k in range(1, parent_last + 1):
                counts.append(counts[-1] + int(before[k][0] - before[k - 1][0] == 1))
            for length in range(1, parent_last + 1):
                height, v = before[length]
                for m in range(height + 1):
                    surplus = height - m
                    drop = 4 * length - 7 * surplus
                    if drop <= 0:
                        continue
                    q = assemble(m, v)
                    if q & 3 != 2:
                        continue
                    assert p.bit_length() + drop == q.bit_length()
                    tail, child_last = checked(q, parent_last - length)
                    assert before[length:length + child_last + 1] == tuple(
                        (debt + surplus, core) for debt, core in tail[:child_last + 1])
                    last_change = before[length][0] - before[length - 1][0]
                    previous = None if length == 1 else before[length - 1][0] - before[length - 2][0]
                    is_root = last_change > m
                    covered104 = is_root and last_change == m + 1 and previous == 0
                    added = counts[length]
                    excess = added + q.bit_length() // 4 - p.bit_length() // 4
                    assert excess >= 0
                    units = 0
                    for end in range(child_last + 1):
                        if end:
                            units += int(tail[end][0] - tail[end - 1][0] == 1)
                        assert counts[length + end] == units + added
                        assert counts[length + end] - p.bit_length() // 4 == units - q.bit_length() // 4 + excess
                        if units > q.bit_length() // 4:
                            assert counts[length + end] > p.bit_length() // 4
                    transfers.append({"source": row, "source_start": start,
                                      "p": p, "q": q, "steps": length,
                                      "terminal_debt": height, "q_buffer": m,
                                      "surplus_relays": surplus, "width_drop": drop,
                                      "prepended_units": added,
                                      "q_is_quiet_root": is_root,
                                      "covered_by_104": covered104,
                                      "last_two_changes": [previous, last_change],
                                      "checked_q_endpoint": child_last,
                                      "counter_excess_increment": excess})
                    source_hits += 1
        sources.append({"raw_row": row, "checked_last_endpoint": last,
                        "transfers": source_hits})
    assert exact_parent(4454) == (33674, 1)
    assert exact_parent(33674) is None
    return {"substance": "certified finite computation; general transfer proved separately",
            "sources": sources, "transfers": transfers,
            "initial_4454_ancestry": {"parent": 33674, "parent_change": 1,
                                      "next_parent": None, "width_drop": -3}}


if __name__ == "__main__":
    report = audit()
    (HERE / "surplus-ancestry-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    extra = [case for case in report["transfers"]
             if case["q_is_quiet_root"] and not case["covered_by_104"]]
    print(json.dumps({"sources": len(report["sources"]),
                      "transfers": len(report["transfers"]),
                      "endpoints": sum(case["checked_q_endpoint"] + 1 for case in report["transfers"]),
                      "quiet_roots_outside_104": len(extra),
                      "examples": extra[:2]}))
