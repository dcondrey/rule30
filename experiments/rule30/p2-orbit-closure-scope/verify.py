"""Exact finite controls for the written temporal-orbit-closure scope theorem."""
from pathlib import Path
import argparse
import hashlib
import json
import math

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def control_word(pairs):
    bits = [1]
    for k in range(1, pairs + 1):
        bits += [0] * k + [1] * k
    return bits


def packed_cone_center(left, depth):
    """Increasing physical coordinates occupy increasing bit positions."""
    word = sum(bit << (i + depth) for i, bit in left.items() if -depth <= i <= depth)
    width = 2 * depth + 1
    while width > 1:
        width -= 2
        word = (word ^ ((word >> 1) | (word >> 2))) & ((1 << width) - 1)
    return word


def construct_left(trace):
    initial = {0: trace[0]}
    for t in range(1, len(trace)):
        value_with_zero = packed_cone_center(initial, t)
        initial[-t] = value_with_zero ^ trace[t]
    return initial


def numbered_rule_trace(initial, steps):
    """Independent scalar evolution over the whole finite support."""
    occupied = {i for i, bit in initial.items() if bit}
    trace = []
    for t in range(steps):
        trace.append(int(0 in occupied))
        if not occupied:
            continue
        occupied = {
            i for i in range(min(occupied) - 1, max(occupied) + 2)
            if (30 >> (4 * int(i - 1 in occupied)
                       + 2 * int(i in occupied) + int(i + 1 in occupied))) & 1
        }
    return trace


def checks():
    word = control_word(64)
    count = 0
    for T, bit in enumerate(word, 1):
        count += bit
        k = (math.isqrt(1 + 4 * (T - 1)) - 1) // 2
        assert abs(2 * count - T) <= k + 2
    for k in range(1, 65):
        end = 1 + k * (k + 1)
        assert 2 * sum(word[:end]) - end == 1
        start = 1 + k * (k - 1)
        assert word[start:start + k] == [0] * k
        assert word[start + k:start + 2 * k] == [1] * k

    # Coefficients of h_N-Uh_N, including N=1 and the last shifted term.
    for N in range(1, 65):
        h = [N - 1 - j for j in range(N)] + [0]
        difference = [h[j] - (h[j - 1] if j else 0) for j in range(N + 1)]
        expected = [N - 1] + [-1] * (N - 1) + [0]
        assert difference == expected

    trace = word[:129]
    initial = construct_left(trace)
    assert initial[0] == 1 and initial[-1] == 1
    assert all(i <= 0 for i in initial)
    assert numbered_rule_trace(initial, len(trace)) == trace
    damaged = dict(initial)
    damaged[-40] ^= 1
    damaged_trace = numbered_rule_trace(damaged, len(trace))
    assert damaged_trace[:40] == trace[:40]
    assert damaged_trace[40] != trace[40]

    # Known-answer finite initialization control: the singleton is not the row.
    singleton_trace = numbered_rule_trace({0: 1}, 8)
    assert singleton_trace == [1, 1, 0, 1, 1, 1, 0, 0]
    assert trace[1] != singleton_trace[1]
    dependencies = [
        "docs/rule30/RESULTS-other/RESULTS-boundary-ensemble-transfer-obstruction.md",
        "docs/rule30/RESULTS-other/RESULTS-quarter-wave-current-target.md",
        "experiments/rule30/exponential-gibbs-rigidity/RESULTS.md",
    ]
    return {
        "status": "PASS",
        "scope": "Finite controls; all-length compactness, coboundary and realization conclusions use the written proof.",
        "balanced_prefixes_checked": len(word),
        "exact_pair_endpoints": 64,
        "biased_windows_checked": 128,
        "coboundary_coefficient_checks": 64,
        "rule30_control_prefix_length": len(trace),
        "constructed_initial_left_bits_zero_first": [initial[-i] for i in range(len(trace))],
        "negative_control_first_difference": 40,
        "report_sha256": digest(BASE / "RESULTS.md"),
        "verifier_sha256": digest(Path(__file__).resolve()),
        "dependencies": {p: digest(ROOT / p) for p in dependencies},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-receipt", action="store_true")
    args = parser.parse_args()
    actual = checks()
    receipt = BASE / "verification.json"
    if args.write_receipt:
        receipt.write_text(json.dumps(actual, indent=2) + "\n")
    else:
        assert json.loads(receipt.read_text()) == actual, "Receipt mismatch"
    print(json.dumps({k: v for k, v in actual.items() if k not in
                      {"constructed_initial_left_bits_zero_first", "dependencies"}}))


if __name__ == "__main__":
    main()
