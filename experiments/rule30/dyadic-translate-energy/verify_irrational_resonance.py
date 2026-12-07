"""Exact indexing controls for the artificial irrational-resonance sequence.

Claim card: the report proves irrationality, density of returning dyadic
phases, balance, non-eventual-periodicity and the L2 limit for all lengths.
This script checks only the factor eight in the circle translation norm,
the ordinary-shift energy normalization, and the omitted-phase negative
control. The rational angle below is not evidence for an asymptotic claim.
Default invocation is read-only; --write-receipt records the frozen sources.
"""

from __future__ import annotations

import argparse
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORT = HERE / "RESULTS-IRRATIONAL-RESONANCE.md"
RECEIPT = HERE / "irrational-resonance-verification.json"


def require(test: bool, message: str) -> None:
    if not test:
        raise AssertionError(message)


def sign(value: Q) -> int:
    return 1 if value % 1 < Q(1, 2) else -1


def integrate(shifts: list[Q], observable) -> Q:
    """Integrate a function of translated square waves, using exact cuts."""
    cuts = {Q(0), Q(1)}
    for shift in shifts:
        cuts.update({(-shift) % 1, (Q(1, 2) - shift) % 1})
    ordered = sorted(cuts)
    total = Q(0)
    for left, right in zip(ordered, ordered[1:]):
        midpoint = (left + right) / 2
        total += (right - left) * observable(
            [sign(midpoint + shift) for shift in shifts]
        )
    return total


def distance(value: Q) -> Q:
    value %= 1
    return min(value, 1 - value)


def resonance_controls() -> dict:
    norms = []
    for numerator in range(8):
        displacement = Q(numerator, 8)
        exact = integrate([Q(0), displacement],
                          lambda bits: Q((bits[0] - bits[1]) ** 2))
        require(exact == 8 * distance(displacement),
                "circle translation norm has the wrong normalization")
        norms.append(str(exact))

    # Only three square-position digits are retained for these finite checks.
    theta = sum((Q(1, 2 ** (n * n)) for n in range(1, 4)), Q(0))
    require(theta == Q(289, 512), "square-position approximant mismatch")
    energy_controls, phase_rejections = [], 0
    for m in range(1, 5):
        shifts = [((2 ** j - 1) * theta) % 1 for j in range(m)]
        exact = integrate(shifts,
                          lambda bits: Q(sum(bits) ** 2, m * m))
        correlations = sum(
            (1 - 4 * distance((2 ** j - 2 ** i) * theta)
             for i in range(m) for j in range(i + 1, m)), Q(0))
        expected = (m + 2 * correlations) / (m * m)
        require(exact == expected, "ordinary-shift energy identity failed")
        energy_controls.append({"m": m, "normalized_energy": str(exact)})
        for j, shift in enumerate(shifts):
            require(shift == ((2 ** j * theta) % 1 - theta) % 1,
                    "return phase omitted the minus-theta correction")
            require(shift != (2 ** j * theta) % 1,
                    "negative phase control unexpectedly agreed")
            phase_rejections += 1

    return {
        "status": "PASS",
        "circle_norm_controls": len(norms),
        "circle_norm_values": norms,
        "rational_approximant": str(theta),
        "ordinary_shift_energy_controls": energy_controls,
        "omitted_minus_theta_rejections": phase_rejections,
        "scope": (
            "Exact finite normalization and indexing controls only. "
            "All irrational, spectral and asymptotic claims are written proofs; "
            "no finite-origin Rule 30 realization is asserted."
        ),
    }


def fingerprint(path: Path) -> dict:
    raw = path.read_bytes()
    return {"path": str(path.relative_to(HERE)),
            "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-receipt", action="store_true")
    args = parser.parse_args()
    result = resonance_controls()
    result["sources"] = [fingerprint(REPORT), fingerprint(Path(__file__).resolve())]
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.write_receipt:
        RECEIPT.write_text(rendered)
    print(rendered, end="")


if __name__ == "__main__":
    main()
