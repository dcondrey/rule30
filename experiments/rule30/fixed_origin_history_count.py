"""Exact ancestor-set counts for chronological tapes of the Z-frontier map.

Enumerates every legal start of each exact length 1..7. A polynomial GF(2)
scan is cross-checked at every attempted update against frozen cert33.py.
The output concerns legal auxiliary frontiers, not lone-seed reachability.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from collections import defaultdict
from itertools import product
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ORACLE = HERE / "panel" / "cert33.py"


def polynomial_step(word):
    u = v = previous = 0
    out = []
    for symbol in word:
        a, b = divmod(symbol, 2)
        v = v ^ previous ^ b ^ (previous * b)
        u = u ^ v ^ a ^ (v * a)
        out.append(2 * u + v)
        previous = a
    return (tuple(out + [3 - v]), v) if u == v else None


def load_oracle():
    spec = importlib.util.spec_from_file_location("history_count_cert33", ORACLE)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.direct_step


def frozen_step(word, oracle):
    aa, bb, survives, scalar = oracle(
        [symbol >> 1 for symbol in word],
        [symbol & 1 for symbol in word],
        1,
    )
    return (
        (tuple(2 * a + b for a, b in zip(aa, bb, strict=True)), scalar)
        if survives
        else None
    )


def text_word(word):
    return "".join(map(str, word))


def audit():
    oracle = load_oracle()
    all_candidates = {}
    rows = []
    attempted = 0
    histories = {}
    for length in range(1, 8):
        candidates = defaultdict(list)
        maximum_lifetime = 0
        for first in (2, 3):
            for tail in product(range(4), repeat=length - 1):
                word = (first,) + tail
                initial = text_word(word)
                tape = ""
                history = []
                candidates[tape].append(initial)
                for _ in range(100):
                    result = polynomial_step(word)
                    assert result == frozen_step(word, oracle), (initial, tape)
                    attempted += 1
                    if result is None:
                        break
                    successor, scalar = result
                    history.append([text_word(word), scalar, text_word(successor)])
                    tape += str(scalar)
                    candidates[tape].append(initial)
                    word = successor
                else:
                    raise AssertionError("Lifetime cap reached; census inconclusive")
                histories[initial] = history
                maximum_lifetime = max(maximum_lifetime, len(tape))
        repeat_tapes = sorted(
            (p for p in candidates if len(p) >= 2 and p[-1] == p[-2]),
            key=lambda p: (len(p), p),
        )
        plateaus = [
            p for p in repeat_tapes if candidates[p] == candidates[p[:-1]]
        ]
        rows.append(
            {
                "initial_length": length,
                "legal_starts": len(candidates[""]),
                "maximum_lifetime": maximum_lifetime,
                "repeat_edges": len(repeat_tapes),
                "plateau_repeat_edges": [
                    {"before": p[:-1], "after": p, "count": len(candidates[p])}
                    for p in plateaus
                ],
            }
        )
        all_candidates[length] = candidates

    expected = ["201", "211", "220", "221", "230", "231", "302", "312"]
    minimal = all_candidates[3]
    assert minimal["0"] == minimal["00"] == expected
    assert all(row["repeat_edges"] == 0 for row in rows[:2])
    sector_counts = {}
    for sector in (0, 1):
        before = [w for w in minimal["0"] if int(w[0]) % 2 == sector]
        after = [w for w in minimal["00"] if int(w[0]) % 2 == sector]
        assert before == after
        sector_counts[str(sector)] = len(before)
    assert sector_counts == {"0": 6, "1": 2}

    double = all_candidates[6]
    assert double["101"] == double["1011"] == double["10111"]
    assert len(double["101"]) == 36
    return {
        "passed": True,
        "domain": "All legal Z-frontiers of each EXACT initial length 1..7",
        "candidate_definition": "Original starts surviving every chronological tape guard",
        "seed_reachability_claimed": False,
        "legal_starts_checked": sum(row["legal_starts"] for row in rows),
        "attempted_updates_independently_cross_checked": attempted,
        "by_length": rows,
        "minimal_repeat_plateau": {
            "initial_length": 3,
            "before": "0",
            "after": "00",
            "count_before": 8,
            "count_after": 8,
            "initial_states": expected,
            "sector_counts_before_and_after": sector_counts,
            "two_update_replays": {w: histories[w][:2] for w in expected},
        },
        "two_repeat_plateau": {
            "initial_length": 6,
            "tapes": ["101", "1011", "10111"],
            "counts": [36, 36, 36],
            "initial_states": double["101"],
            "example_replay": histories[double["101"][0]][:5],
        },
        "source_sha256": {
            path.name: hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (Path(__file__).resolve(), ORACLE)
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "fixed-origin-history-count.json")
    args = parser.parse_args()
    result = audit()
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in (
        "passed", "legal_starts_checked", "attempted_updates_independently_cross_checked",
        "minimal_repeat_plateau", "two_repeat_plateau",
    )}, indent=2))


if __name__ == "__main__":
    main()
