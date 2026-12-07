"""Verify a new local decoder, without a seed census or long evolution.

Seven initial cells are the complete cone for s(6,1). Dropping the last
cell at each step ensures that every computed cell has all its inputs.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path


def cone(initial: tuple[int, ...]) -> list[int]:
    row = initial
    trace = []
    for t in range(len(initial)):
        trace.append(row[0])
        row = tuple(
            ((t & 1) if i == 0 else row[i - 1]) ^ (row[i] | row[i + 1])
            for i in range(len(row) - 1)
        )
    return trace


def decode(rho: tuple[int, ...]) -> int:
    a, b, _, d = rho
    return a | (1 ^ (b | d))


def verify() -> dict:
    profiles: dict[tuple[int, ...], set[int]] = {}
    wrong_shift = []
    missing_current = []
    for initial in itertools.product((0, 1), repeat=7):
        full = cone(initial)
        rho = tuple(full[::2])
        q = full[1]
        assert q == decode(rho), (initial, full)
        profiles.setdefault(rho, set()).add(q)
        # These are deliberately incorrect decoders.
        if q != (rho[0] | (1 ^ (rho[1] | rho[2]))):
            wrong_shift.append(initial)
        if q != (1 ^ (rho[1] | rho[3])):
            missing_current.append(initial)

    assert len(profiles) == 8
    assert all(len(values) == 1 for values in profiles.values())
    assert wrong_shift and missing_current

    # Two finite right rows, followed by zeros. Their first three samples
    # agree, but their first omitted samples differ.
    witnesses = ((0, 0, 1, 0, 0, 0, 0), (0, 1, 1, 1, 0, 0, 0))
    traces = [cone(w) for w in witnesses]
    samples = [t[::2] for t in traces]
    assert samples[0][:3] == samples[1][:3] == [0, 0, 0]
    assert traces[0][1] == 0 and traces[1][1] == 1

    return {
        "status": "passed",
        "scope": "Alternating driven right half-line; exact local decoder only.",
        "complete_cones": 128,
        "maximum_time": 6,
        "decoder": "q[k] = rho[k] OR NOT(rho[k+1] OR rho[k+3])",
        "realizable_four_sample_profiles": {
            "".join(map(str, key)): next(iter(value))
            for key, value in sorted(profiles.items())
        },
        "anticipation_two_counterexample": [
            {"initial_right_prefix": list(w), "full_trace_through_6": t,
             "even_samples": r, "odd_sample_at_1": t[1]}
            for w, t, r in zip(witnesses, traces, samples)
        ],
        "negative_controls": {
            "replace_k_plus_3_by_k_plus_2": {
                "rejected_cones": len(wrong_shift),
                "first_witness": list(wrong_shift[0]),
            },
            "omit_rho_k_disjunct": {
                "rejected_cones": len(missing_current),
                "first_witness": list(missing_current[0]),
            },
        },
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "prize_problem_solved": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = verify()
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
