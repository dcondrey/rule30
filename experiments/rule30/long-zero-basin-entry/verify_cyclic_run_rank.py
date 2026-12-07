"""Independent controls for the count-preserving cyclic-run counterfamily.

Claim card: the all-J theorem is a written consequence of the retained
capture and response formulas. This checker tests only J=22, from the
actual zero initial right row for two wall periods, without refreshing
the finite exterior. It compares numbered-rule finite-set updates with
an independent packed implementation and checks cyclic rather than
linear runs. It does not certify arbitrary-wall settling or a P1 result.
Default receipt output is temporary; canonical output needs a final hash.
"""
from itertools import product
from pathlib import Path
import argparse
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REPORT = HERE / "RESULTS-CYCLIC-RUN-RANK.md"


def gate(a, b, c):
    return (30 >> (4 * a + 2 * b + c)) & 1


def set_step(row, wall):
    # Outside the old finite support plus one site every update is 000.
    edge = max(row, default=0)
    answer = set()
    for i in range(1, edge + 2):
        left = wall if i == 1 else int(i - 1 in row)
        if gate(left, int(i in row), int(i + 1 in row)):
            answer.add(i)
    return answer


def packed_step(row, wall):
    # Bit i-1 is positive site i; no high-bit cutoff is applied.
    return ((row << 1) | wall) ^ (row | (row >> 1))


def pack(row):
    return sum(1 << (i - 1) for i in row)


def prefix(row, width):
    return tuple(int(i in row) for i in range(1, width + 1))


def cyclic_runs(word):
    return sum(word[i] == 1 and word[i - 1] == 0
               for i in range(len(word)))


def least_period(word):
    return next(p for p in range(1, len(word) + 1)
                if all(word[i] == word[(i + p) % len(word)]
                       for i in range(len(word))))


def cyclic_run_pairs(word):
    assert 0 in word and 1 in word
    start = next(i for i in range(len(word))
                 if word[i] == 1 and word[i - 1] == 0)
    row = word[start:] + word[:start]
    pairs = []
    pos = 0
    while pos < len(row):
        one_start = pos
        while pos < len(row) and row[pos] == 1:
            pos += 1
        zero_start = pos
        while pos < len(row) and row[pos] == 0:
            pos += 1
        pairs.append((zero_start - one_start, pos - zero_start))
    cut = max(range(len(pairs)), key=lambda i: pairs[i][0])
    return pairs[cut:] + pairs[:cut]


def cyclic_run_controls():
    gate_cases = 0
    for a, b, c in product((0, 1), repeat=3):
        assert gate(a, b, c) == a ^ (b | c)
        gate_cases += 1

    chain = ("10101", "00101", "11101", "00001", "10011", "01110")
    exterior_cases = 0
    for before, after in zip(chain, chain[1:]):
        for exterior in (0, 1):
            row = {i + 1 for i, bit in enumerate(before) if bit == "1"}
            if exterior:
                row.add(6)
            updated = set_step(row, 1)
            assert pack(updated) == packed_step(pack(row), 1)
            assert prefix(updated, 5) == tuple(map(int, after))
            exterior_cases += 1

    j = 22
    length_one = j + 2
    period = 2 * j + 2
    wall = (1,) * length_one + (0,) * j
    expected = (1, 0, 1, 0, 1) + (0,) * (j - 2) + (1,) * (j - 1)
    actual = []
    row, packed = set(), 0
    for t in range(2 * period):
        if t == period:
            assert prefix(row, 5) == (1, 0, 1, 0, 1)
        if t >= period:
            actual.append(int(1 in row))
        row = set_step(row, wall[t % period])
        packed = packed_step(packed, wall[t % period])
        assert pack(row) == packed
        assert max(row, default=0) <= t + 1
    assert prefix(row, 5) == (1, 0, 1, 0, 1)
    actual = tuple(actual)
    assert actual == expected
    assert len(wall) == len(actual) == period
    assert sum(wall) == sum(actual) == j + 2
    assert wall.count(0) == actual.count(0) == j
    assert least_period(wall) == least_period(actual) == period
    assert cyclic_runs(wall) == 1 and cyclic_runs(actual) == 3
    assert cyclic_run_pairs(wall) == [(j + 2, j)]
    assert cyclic_run_pairs(actual) == [(j, 1), (1, 1), (1, j - 2)]

    # The trace is sampled before each wall update: the first zero-phase
    # sample is zero, then the zero-boundary OR law leaves it one.
    assert actual[length_one] == 0 and actual[length_one + 1] == 1
    assert set_step(set(), 0) == set() and packed_step(0, 0) == 0

    return {
        "numbered_rule_gates": gate_cases,
        "captured_prefix_exterior_cases": exterior_cases,
        "parameter_J": j,
        "checked_microsteps": 2 * period,
        "zero_initial_onset": period,
        "word": "".join(map(str, wall)),
        "neighbor_word": "".join(map(str, actual)),
        "common_least_period": period,
        "common_counts": {"ones": j + 2, "zeros": j},
        "cyclic_run_counts": {"wall": 1, "neighbor": 3},
        "cyclic_run_pairs": {"wall": cyclic_run_pairs(wall),
                             "neighbor": cyclic_run_pairs(actual)},
        "phase_control": "neighbor zero at first zero sample, one at second",
        "zero_wall_control": "zero row remains zero",
        "scope": "One exact finite audit; all-J proof is written, no general settling assertion.",
    }


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-receipt", action="store_true")
    parser.add_argument("--report-sha")
    args = parser.parse_args()
    if args.write_receipt and args.report_sha != sha(REPORT):
        parser.error("canonical receipt requires the current --report-sha")
    dependencies = [REPORT, Path(__file__).resolve(), HERE / "RESULTS.md",
                    ROOT / "experiments/rule30/one-way-rise-wave/RESULTS-PERIODIC-DRIVE-INVASION.md"]
    receipt = {"status": "PASS", "evidence": "written all-parameter proof and independent finite control",
               "controls": cyclic_run_controls(),
               "sha256": {str(p.relative_to(ROOT)): sha(p) for p in dependencies}}
    output = (HERE / "cyclic-run-rank-verification.json" if args.write_receipt else
              Path("/tmp/rule30-cyclic-run-rank-verification.json"))
    output.write_text(json.dumps(receipt, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"status": receipt["status"], "output": str(output),
                      "microsteps": receipt["controls"]["checked_microsteps"],
                      "run_counts": receipt["controls"]["cyclic_run_counts"]}))


if __name__ == "__main__":
    main()
