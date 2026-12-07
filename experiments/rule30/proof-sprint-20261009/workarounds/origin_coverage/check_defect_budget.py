from __future__ import annotations

import json
from pathlib import Path

from verify_coverage import DRIVE, cells, full_step, integer, local


HERE = Path(__file__).resolve().parent


def prefix(e, width):
    return integer([int(j % 7 < 6) if e else int(j % 7 == 4)
                    for j in range(width)])


def left_update(value, center):
    xs = [center] + cells(value, value.bit_length()) + [0, 0]
    return integer([local(xs[j + 2], xs[j + 1], xs[j])
                    for j in range(len(xs) - 2)])


def macro(value):
    for center in DRIVE:
        value = left_update(value, center)
    return value


def complete_history(left, right, horizon):
    clock = max(left.bit_length(), right.bit_length())
    initial_clock = clock
    row = (right << (clock + 1)) | integer(list(reversed(cells(left, clock))))
    saved = []
    for elapsed in range(horizon + 1):
        assert (row >> clock) & 1 == DRIVE[elapsed % 4]
        actual_left = integer(list(reversed(cells(row, clock))))
        actual_right = row >> (clock + 1)
        saved.append({"elapsed": elapsed, "clock": clock, "row": str(row),
                      "left": actual_left, "right": actual_right})
        if elapsed != horizon:
            row = full_step(row, clock)
            clock += 1
    return {"initial_clock": initial_clock, "singleton_origin": False,
            "center_matches_through": horizon, "rows": saved}


def verify():
    assert macro(4032) == 56511
    isolated = 1 << 8
    for _ in range(4):
        isolated = left_update(isolated, 0)
    assert isolated == 401 << 4
    families = []
    for n in (3, 4, 5, 7):
        m = 7 * n
        left = 4032 + (1 << m)
        successor = 56511 + (401 << (m - 4))
        assert macro(left) == successor
        history = complete_history(left, 14, 12)
        assert history["rows"][4]["left"] == successor
        assert [r["right"] for r in history["rows"][::4]][:3] == [14, 239, 3623]
        before = (left ^ prefix(0, m + 1)).bit_count()
        after = (successor ^ prefix(1, m + 5)).bit_count()
        assert (before, after) == (n + 5, 6 * n - 11)
        assert after - before == 5 * n - 16
        history["defect_counts"] = [before, after]
        families.append(history)

    history = complete_history(233408, 94, 20)
    summary = []
    for row in history["rows"][::4][:5]:
        left, right = row["left"], row["right"]
        e = right & 1
        width = left.bit_length()
        assert left & 15 == 15 * e
        p = prefix(e, width)
        count = (left ^ p).bit_count()
        summary.append([left, right, e, count, count - p.bit_count()])
    assert summary == [
        [233408, 94, 0, 9, 7],
        [3650751, 1479, 1, 7, -12],
        [58402767, 24241, 1, 11, -12],
        [934521872, 379746, 0, 13, 9],
        [14952201168, 6183114, 0, 17, 12],
    ]
    return {"scope": "Explicit nonsingleton counterexamples to two defect-count candidates; no singleton descent refutation",
            "birth_family": families, "signed_count_history": history,
            "signed_count_summary": summary,
            "checks": {"family_instances": len(families), "full_rows": 73,
                       "fixed_seed_center_horizon": 20}}


if __name__ == "__main__":
    result = verify()
    (HERE / "defect_budget_checks.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result["checks"], sort_keys=True))
