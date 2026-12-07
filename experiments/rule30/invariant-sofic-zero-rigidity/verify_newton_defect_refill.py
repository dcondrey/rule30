"""Numbered-rule certificate for the two Newton-defect refill tails."""

import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def numbered_step(row):
    n = len(row)
    return tuple(
        (30 >> (4 * row[i]
                + 2 * (row[i + 1] if i + 1 < n else 0)
                + (row[i + 2] if i + 2 < n else 0))) & 1
        for i in range(n)
    )


def certify(n, expected_degree, expected_top):
    initial = (0,) * n + (1,)
    row = initial
    packed = 1
    mask = (1 << (n + 1)) - 1
    values = []
    for period in range(1, 257):
        assert row[0] == (packed >> n) & 1
        values.append(row[0])
        row = numbered_step(row)
        packed = (packed ^ ((packed << 1) | (packed << 2))) & mask
        assert tuple((packed >> (n - i)) & 1 for i in range(n + 1)) == row
        if row == initial:
            break
    assert period == 256 and row == initial
    coefficients = values.copy()
    for bit in range(8):
        for k in range(256):
            if k & (1 << bit):
                coefficients[k] ^= coefficients[k ^ (1 << bit)]
    degree = max(k for k, value in enumerate(coefficients) if value)
    assert degree == expected_degree
    assert coefficients[250:256] == expected_top
    for t, value in enumerate(values):
        assert value == sum(coefficients[k] for k in range(256) if k & t == k) % 2
    return {
        "zero_prefix_length": n,
        "least_whole_tail_period": period,
        "leading_column_binomial_degree": degree,
        "defect": period - 1 - degree,
        "coefficients_250_through_255": coefficients[250:256],
        "leading_column_period_sha256": hashlib.sha256(bytes(values)).hexdigest(),
    }


def main():
    cases = [
        certify(20, 255, [0, 1, 0, 1, 1, 1]),
        certify(21, 254, [1, 1, 1, 0, 1, 0]),
    ]
    assert cases[0]["least_whole_tail_period"] == cases[1]["least_whole_tail_period"]
    assert cases[1]["defect"] > cases[0]["defect"]
    report = {
        "status": "passed",
        "scope": "Only n=20 and n=21; exact nonrefill counterexample, no all-depth conclusion.",
        "cases": cases,
        "sha256": {
            name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
            for name in ("RESULTS-NEWTON-DEFECT-REFILL.md", "verify_newton_defect_refill.py")
        },
    }
    (HERE / "newton_defect_refill_verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
