"""Independent exact checks for sparse-difference temporal correlations.

No Rule 30 asymptotic estimate is computed or claimed. Print deterministic
JSON; optionally save it with --output. Only the standard library is used.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def correlation(signs: tuple[int, ...], lag: int) -> int:
    return sum(signs[t] * signs[t + lag] for t in range(len(signs) - lag))


def build_report() -> dict:
    words = 0
    inequalities = 0
    for length in range(1, 11):
        for signs in itertools.product((-1, 1), repeat=length):
            words += 1
            for count in range(1, 6):
                shifts = [(1 << j) - 1 for j in range(count)]
                diameter = shifts[-1]
                translated = [
                    sum(signs[t + shift] for shift in shifts
                        if 0 <= t + shift < length)
                    for t in range(-diameter, length)
                ]
                direct_energy = sum(value * value for value in translated)
                bracket = count * length + 2 * sum(
                    correlation(signs, right - left)
                    for left, right in itertools.combinations(shifts, 2)
                )
                require(sum(translated) == count * sum(signs),
                        "translated sums do not preserve the total")
                require(direct_energy == bracket, "correlation energy identity failed")
                require(count**2 * sum(signs)**2 <= (length + diameter) * bracket,
                        "sparse finite inequality failed")
                inequalities += 1

    word = "110100010000"
    signs = tuple(1 - 2 * int(bit) for bit in word)
    cyclic = {
        lag: sum(signs[t] * signs[(t + lag) % 12] for t in range(12))
        for lag in range(12)
    }
    require(sum(signs) == 4 and word.count("1") == 4, "control density failed")
    for lag in (1, 2, 4, 8):
        require(cyclic[lag] == 0, "power-of-two control failed")
    require((2 * 4) % 12 == 8 and (2 * 8) % 12 == 4,
            "all-length modular residue cycle failed")
    require(cyclic[6] == 4 and cyclic[0] == 12,
            "distinguishing difference-lag controls failed")

    rule90_checks = 0
    for length in (2, 8, 32, 128):
        rule90_signs = (-1,) + (1,) * (length - 1)
        for lag in range(1, length + 3):
            expected = length - lag - 2 if lag < length else 0
            require(correlation(rule90_signs, lag) == expected, "Rule 90 formula failed")
            rule90_checks += 1

    lag_counts = []
    for power in range(11):
        ceiling = 1 << power
        top = ceiling.bit_length()
        lags = {(1 << a) - (1 << b)
                for a in range(1, top + 1) for b in range(a)
                if (1 << a) - (1 << b) <= ceiling}
        bound = top * (top + 1) // 2
        require(len(lags) <= bound, "sparse-lag count bound failed")
        lag_counts.append({"X": ceiling, "count": len(lags), "upper_bound": bound})

    return {
        "schema_version": 1,
        "status": "universal inequalities and explicit controls; no Rule 30 seed estimate",
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "exhaustive_checks": {
            "nonempty_sign_words": words,
            "maximum_length": 10,
            "translation_counts": [1, 2, 3, 4, 5],
            "finite_inequalities_and_energy_identities": inequalities,
        },
        "periodic_control": {
            "word": word,
            "period": 12,
            "ones": 4,
            "one_density": "1/3",
            "signed_mean": "1/3",
            "cyclic_correlation_numerators": cyclic,
            "powers_of_two_residue_prefix": [1, 2],
            "powers_of_two_residue_cycle": [4, 8],
            "positive_dyadic_difference_correlations": {"6": "1/3", "12": "1"},
        },
        "rule90_finite_formula_checks": rule90_checks,
        "lag_count_checks": lag_counts,
        "scope": [
            "The periodic control is an artificial word, not a claimed Rule 30 trace.",
            "The proof takes N to infinity with translation count m fixed, then m to infinity.",
            "The mathematical result specializes the standard finite-translation correlation argument.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="also save the JSON report at this path")
    arguments = parser.parse_args()
    encoded = json.dumps(build_report(), indent=2, sort_keys=True) + "\n"
    if arguments.output is not None:
        arguments.output.write_text(encoded, encoding="utf-8")
    print(encoded, end="")


if __name__ == "__main__":
    main()
