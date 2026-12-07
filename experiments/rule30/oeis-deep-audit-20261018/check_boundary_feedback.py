"""Check the specific boundary term lost by replacing Rule 30 with A074890."""

from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def halfline_step(q: int) -> int:
    return (q | (q << 1)) ^ (q >> 1)


def scalar_step(cells: set[int]) -> set[int]:
    return {
        i for i in range(min(cells) - 1, max(cells) + 2)
        if (30 >> (4 * (i - 1 in cells) + 2 * (i in cells) + (i + 1 in cells))) & 1
    }


def main() -> None:
    for left, center, right in itertools.product((0, 1), repeat=3):
        require(left ^ (center | right)
                == (left ^ center) ^ ((1 - center) & right), "Local feedback identity")
    source = HERE / "sources-rule30/A074890.seq"
    expected = []
    for line in source.read_text().splitlines():
        if line[:2] in ("%S", "%T", "%U"):
            expected.extend(int(x) for x in line.split(" ", 2)[2].split(",") if x)
    cells, unforced, rows = {0}, 1, []
    horizon = 12
    for t in range(horizon + 1):
        full = sum(1 << (t - i) for i in cells)
        q = full >> t
        center, right = int(0 in cells), int(1 in cells)
        feedback = (1 - center) & right
        next_cells = scalar_step(cells)
        next_full = sum(1 << (t + 1 - i) for i in next_cells)
        require(next_full >> (t + 1) == halfline_step(q) ^ feedback,
                f"Forced half-row identity at t={t}")
        require(unforced == expected[t], f"A074890 prefix differs at t={t}")
        rows.append({"time": t, "true_left_half": q, "unforced_A074890": unforced,
                     "center": center, "right_neighbor": right, "feedback": feedback})
        cells, unforced = next_cells, halfline_step(unforced)
    first_feedback = next(row["time"] for row in rows if row["feedback"])
    first_difference = next(row["time"] for row in rows
                            if row["true_left_half"] != row["unforced_A074890"])
    require(first_feedback == 10 and first_difference == 11, "Boundary witness changed")
    require(rows[11]["true_left_half"] == 3558
            and rows[11]["unforced_A074890"] == 3559, "Specific mismatch changed")
    paths = [source, HERE / "sources-rule30/A387312.seq",
             Path(__file__).resolve(), HERE / "RULE30-LEADS.md"]
    receipt = {
        "status": "PASS",
        "scope": "Eight local truth-table cases and the specific first boundary-feedback witness; no asymptotic or all-period claim.",
        "local_truth_table_cases": 8,
        "last_observation_time": horizon,
        "first_nonzero_feedback_time": first_feedback,
        "first_unforced_mismatch_time": first_difference,
        "rows": rows,
        "source_sha256": {
            str(path.relative_to(HERE)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in paths
        },
    }
    (HERE / "boundary-feedback-verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({key: receipt[key] for key in
                      ("status", "local_truth_table_cases", "first_nonzero_feedback_time",
                       "first_unforced_mismatch_time")}))


if __name__ == "__main__":
    main()
