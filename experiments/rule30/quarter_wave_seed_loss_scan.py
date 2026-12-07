"""Finite all-time census of the seed's mesoscopic quarter-wave losses.

This checks a candidate certificate; it does not extrapolate it. The exact
time-20 witness disproves the proposed uniform loss of one quarter.
"""

import argparse
from fractions import Fraction
from math import isqrt
import json
from pathlib import Path

import numpy as np

from quarter_wave_variance_loss import profile, scalar_energies


def scan(horizon):
    row = 1
    minima = {}
    checked = 0
    violations = []
    witness = None
    for t in range(horizon + 1):
        if t >= 16:
            lengths = []
            length = 4
            while length <= isqrt(t):
                lengths.append(length)
                length *= 2
            right = row >> t
            raw = np.frombuffer(
                right.to_bytes((t + 8) // 8, "little"), dtype=np.uint8)
            bits = np.unpackbits(raw, bitorder="little")[1:t + 1]
            for record in profile(bits, lengths):
                checked += 1
                loss = Fraction(record["relative_loss"])
                length = record["L"]
                if length not in minima or loss < Fraction(
                        minima[length]["relative_loss"]):
                    minima[length] = {"t": t, **record}
                if loss < Fraction(1, 4):
                    violations.append({"t": t, **record})
                if t == 20 and length == 4:
                    expected = scalar_energies(bits.tolist(), length)
                    assert expected == (21, 67, 3, 11)
                    assert loss == Fraction(17, 84)
                    witness = {
                        "positive_row": "".join(map(str, bits)),
                        "scalar_energies_E_Edouble_Q_D": list(expected),
                        "t": t, **record,
                    }
        row = (row << 2) ^ ((row << 1) | row)
    return {
        "status": "PASS",
        "scope": "Finite census only; no all-time seed loss bound proved",
        "horizon": horizon,
        "times": "Every integer 16 <= t <= horizon",
        "scales": "Every dyadic L with 4 <= L <= floor(sqrt(t))",
        "row_scale_cases": checked,
        "minimum_by_scale": list(minima.values()),
        "strict_violations_of_loss_at_least_one_quarter": violations,
        "time_20_independent_scalar_witness": witness,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--horizon", type=int, default=8192)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not 20 <= args.horizon <= 8192:
        parser.error("horizon must be between 20 and 8192 (finite audit scope)")
    result = scan(args.horizon)
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
