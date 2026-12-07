"""Construct small witnesses for the new finite-ancestry right-tail theorem."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def advance(row: int, steps: int = 1) -> int:
    for _ in range(steps):
        row = (row << 2) ^ ((row << 1) | row)
    return row


def main() -> None:
    fibers = []
    for n, h in ((8, 2), (9, 2), (18, 7), (19, 7),
                 (8, 4), (9, 4), (18, 9), (19, 9)):
        age = n - h
        reference = advance(1, age)
        length = max(0, n - 2 * h - 1)
        mask = ((1 << length) - 1) << 1
        rows = []
        for payload in range(1 << length):
            ancestor = (reference & ~mask) | (payload << 1)
            row = advance(ancestor, h)
            future = []
            running = row
            for j in range(1, length + 1):
                running = advance(running)
                future.append((running >> (n + j)) & 1)
            rows.append({"payload": payload, "ancestor_hex": hex(ancestor),
                         "row_hex": hex(row), "future": future})
        fibers.append({"n": n, "h": h, "future_length": length,
                       "completions": rows})

    sharp = []
    for n in (8, 9, 18, 19):
        h = n // 2 - 1
        ancestor = advance(1, n - h) ^ 2
        row = advance(ancestor, h)
        sharp.append({"n": n, "h": h, "ancestor_hex": hex(ancestor),
                      "row_hex": hex(row),
                      "rightmost_disagreement": -n + 2 * h + 1})
    report = {
        "status": "constructed; requires independent checking",
        "fibers": fibers,
        "sharpness_witnesses": sharp,
        "builder_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "prior_censuses_rerun": False,
    }
    target = HERE / "witnesses.json"
    target.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"path": str(target), "fibers": len(fibers),
                      "completions": sum(len(x["completions"]) for x in fibers),
                      "sharpness_witnesses": len(sharp)}, indent=2))


if __name__ == "__main__":
    main()
