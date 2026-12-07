"""Exact residual-budget audit of the already stored F_0,...,F_10.

No cache reread, larger horizon, fitted constants, or floating-point proofs.
Prints JSON; --output additionally writes the same record.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import json
from math import isqrt
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE / "third-frequency-scale-audit.json"


def norm_squared(pair: list[int]) -> int:
    a, b = pair
    return a * a - a * b + b * b


def ceil_sqrt(n: int) -> int:
    floor = isqrt(n)
    return floor + int(floor * floor != n)


def rational(value: Fraction) -> dict[str, int]:
    return {"numerator": value.numerator, "denominator": value.denominator}


def audit() -> dict:
    payload = SOURCE.read_bytes()
    stored = json.loads(payload)
    rows = stored["seed_records"]
    assert [row["k"] for row in rows] == list(range(11))
    sums = [row["F"]["eisenstein_pair"] for row in rows]
    energies = [norm_squared(pair) for pair in sums]
    defects = [row["D"]["eisenstein_pair"] for row in rows[:-1]]
    defect_energies = [norm_squared(pair) for pair in defects]
    energy_records = []
    for k, (current, defect, next_sum) in enumerate(zip(sums, defects, sums[1:])):
        a, b = current
        c, d = defect
        assert [3 * a + c, 3 * b + d] == next_sum
        assert energies[k] == rows[k]["F"]["norm_squared"]
        assert defect_energies[k] == rows[k]["D"]["norm_squared"]
        twice_radial = 2 * a * c - a * d - b * c + 2 * b * d
        assert energies[k + 1] == (
            9 * energies[k] + 3 * twice_radial + defect_energies[k]
        )
        energy_records.append({
            "k": k,
            "F": current,
            "D": defect,
            "twice_real_F_conjugate_D": twice_radial,
            "energy": energies[k],
            "next_energy": energies[k + 1],
            "next_energy_minus_nine_energy": energies[k + 1] - 9 * energies[k],
        })
    assert energies[-1] == rows[-1]["F"]["norm_squared"]
    assert all(a % 2 == 1 and b % 2 == 0 for a, b in sums)

    certificates = []
    for h in range(10):
        lower = Fraction(0)
        upper = Fraction(0)
        first_refutation = None
        for j in range(h, 10):
            lower += Fraction(isqrt(defect_energies[j]), 3 ** (j - h + 1))
            upper += Fraction(ceil_sqrt(defect_energies[j]), 3 ** (j - h + 1))
            if first_refutation is None and lower > ceil_sqrt(energies[h]):
                first_refutation = {
                    "last_defect_used": j,
                    "partial_budget_lower_bound": rational(lower),
                    "starting_amplitude_upper_bound": ceil_sqrt(energies[h]),
                }
        if first_refutation is None:
            assert upper < isqrt(energies[h])
        certificates.append({
            "start_h": h,
            "status": (
                "REFUTED_BY_STORED_DEFECTS" if first_refutation is not None
                else "STORED_PARTIAL_BUDGET_STRICTLY_BELOW_STARTING_AMPLITUDE"
            ),
            "refutation": first_refutation,
            "full_stored_partial_budget_lower_bound": rational(lower),
            "full_stored_partial_budget_upper_bound": rational(upper),
            "starting_amplitude_lower_bound": isqrt(energies[h]),
            "starting_amplitude_upper_bound": ceil_sqrt(energies[h]),
        })
    assert [record["refutation"]["last_defect_used"] for record in certificates[:8]] == [
        1, 4, 4, 4, 4, 6, 7, 7
    ]
    assert all(record["refutation"] is None for record in certificates[8:])
    assert sum(record["twice_real_F_conjugate_D"] < 0 for record in energy_records) == 9
    assert energies[7] < energies[6]

    return {
        "status": "PASS",
        "source_path": str(SOURCE.relative_to(HERE.parent.parent)),
        "source_sha256": hashlib.sha256(payload).hexdigest(),
        "source_used_bits": stored["source"]["used_bits"],
        "scope": "Exact arithmetic on stored scales only; no new seed simulation",
        "margin_certificates": certificates,
        "energy_records": energy_records,
        "negative_radial_cross_terms": 9,
        "radial_cross_terms_checked": 10,
        "monotone_energy_counterexample": {"k": 6, "energy": energies[6], "next_energy": energies[7]},
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output = json.dumps(audit(), indent=2, sort_keys=True) + "\n"
    if args.output is not None:
        args.output.write_text(output, encoding="utf-8")
    print(output, end="")


if __name__ == "__main__":
    main()
