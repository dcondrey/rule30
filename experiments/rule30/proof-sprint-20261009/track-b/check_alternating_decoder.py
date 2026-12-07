"""Clock-faithful finite controls for the alternating one-counter interface."""
from __future__ import annotations

from functools import cache
import hashlib
import itertools
import json
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SOURCE = ROOT / "experiments/rule30/right-response-target/check_targets.py"
step = runpy.run_path(str(SOURCE))["step_packed"]


def accepts(word: tuple[int, ...], desired: int, rule: int) -> bool:
    @cache
    def query(j: int, k: int, value: int) -> bool:
        assert j >= 1 and 0 <= k <= len(word)
        if k == 0:
            return value == 0
        for left, center, right in itertools.product((0, 1), repeat=3):
            if ((rule >> (4 * left + 2 * center + right)) & 1) != value:
                continue
            left_ok = left == word[k - 1] if j == 1 else query(j - 1, k - 1, left)
            if (left_ok and query(j, k - 1, center)
                    and query(j + 1, k - 1, right)):
                return True
        return False

    return query(1, len(word), desired)


def main() -> None:
    checks = 0
    counts = []
    for rule in (30, 90):
        for length in range(9):
            accepted = 0
            rows = set()
            for word in itertools.product((0, 1), repeat=length):
                row = 0
                for bit in word:
                    row = step(row, bit, rule)
                rows.add(row)
                zero = accepts(word, 0, rule)
                one = accepts(word, 1, rule)
                assert zero != one
                assert one == bool(row & 1)
                accepted += one
                checks += 1
            assert rows == set(range(1 << length))
            assert accepted == (0 if length == 0 else 1 << (length - 1))
            counts.append({"rule": rule, "length": length, "accepted": accepted})
    receipt = {
        "scope": "Finite alternating-clock checks; K30 context-freeness and P1 remain open.",
        "query_word_checks": checks,
        "word_length_acceptance_counts": counts,
        "source_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                          for path in (Path(__file__).resolve(), SOURCE)},
    }
    (HERE / "alternating_decoder_checks.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"query_word_checks": checks, "status": receipt["scope"]}))


if __name__ == "__main__":
    main()
