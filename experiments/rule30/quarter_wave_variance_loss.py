"""Exact spatial quarter-wave energy loss, retaining finite-row boundaries.

The identity is universal for finite right-hand rows. Strict finite-row
decrease does not imply uniform decay on growing rows or any Rule 30 limit.
"""

import argparse
from fractions import Fraction
import json
from pathlib import Path

import numpy as np


REAL = (1, 0, -1, 0)
IMAG = (0, 1, 0, -1)


def profile(bits, lengths):
    bits = np.asarray(bits, dtype=np.int64)
    size = len(bits)
    positions = np.arange(1, size + 1, dtype=np.int64)
    real = bits * np.asarray(REAL)[positions % 4]
    imag = bits * np.asarray(IMAG)[positions % 4]
    pr = np.concatenate(([0], np.cumsum(real)))
    pi = np.concatenate(([0], np.cumsum(imag)))
    starts = np.arange(size)

    def windows(length):
        ends = np.minimum(starts + length, size)
        return pr[ends] - pr[starts], pi[ends] - pi[starts]

    records = []
    for length in lengths:
        cr, ci = windows(length)
        dr, di = windows(2 * length)
        energy = int(np.sum(cr * cr + ci * ci))
        doubled = int(np.sum(dr * dr + di * di))
        boundary = int(np.sum(cr[:length]**2 + ci[:length]**2))
        sr = np.zeros(size, dtype=np.int64)
        si = np.zeros(size, dtype=np.int64)
        if length < size:
            sr[:-length], si[:-length] = cr[length:], ci[length:]
        contrast = int(np.sum((cr - sr)**2 + (ci - si)**2))
        assert doubled == 4 * energy - 2 * boundary - contrast
        if energy:
            assert 0 < 2 * boundary + contrast < 4 * energy
        else:
            assert not any(bits)
        records.append({
            "L": length, "E": energy, "E_double": doubled,
            "boundary_Q": boundary, "contrast_D": contrast,
            "V": str(Fraction(energy, size * length**2)),
            "relative_loss": str(Fraction(2 * boundary + contrast, 4 * energy))
            if energy else None,
        })
    return records


def scalar_energies(bits, length):
    size = len(bits)
    def window(start, width):
        indices = range(start, min(start + width, size + 1))
        return (sum(REAL[j % 4] * bits[j - 1] for j in indices),
                sum(IMAG[j % 4] * bits[j - 1] for j in indices))
    vectors = [window(j, length) for j in range(1, size + 1)]
    energy = sum(a*a + b*b for a, b in vectors)
    doubled = sum(a*a + b*b for a, b in
                  (window(j, 2 * length) for j in range(1, size + 1)))
    boundary = sum(a*a + b*b for a, b in vectors[:length])
    contrast = 0
    for j, (a, b) in enumerate(vectors):
        c, d = vectors[j + length] if j + length < size else (0, 0)
        contrast += (a-c)**2 + (b-d)**2
    return energy, doubled, boundary, contrast


def finite_controls():
    count = 0
    for size in range(1, 9):
        for word in range(1 << size):
            bits = [(word >> j) & 1 for j in range(size)]
            for record in profile(bits, (1, 2, 4, 8, 16)):
                expected = scalar_energies(bits, record["L"])
                assert expected == tuple(record[k] for k in
                                         ("E", "E_double", "boundary_Q", "contrast_D"))
                count += 1
    coherent = []
    for size, length in ((65, 4), (257, 8), (4097, 32), (65537, 128)):
        bits = [int(j % 4 == 1) for j in range(1, size + 1)]
        record = profile(bits, (length,))[0]
        value = Fraction(record["V"])
        assert Fraction(size-length+1, 16*size) <= value <= Fraction(1, 16)
        coherent.append({"width": size, **record})
    return count, coherent


def seed_profiles(horizon):
    row = 1
    records = []
    for t in range(horizon + 1):
        if t >= 256 and t & (t - 1) == 0:
            right = row >> t
            raw = np.frombuffer(right.to_bytes((t + 8)//8, "little"), dtype=np.uint8)
            bits = np.unpackbits(raw, bitorder="little")[1:t+1]
            lengths = [1 << j for j in range(t.bit_length())]
            records.append({"T": t, "positive_ones": int(bits.sum()),
                            "levels": profile(bits, lengths)})
        row = (row << 2) ^ ((row << 1) | row)
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--horizon", type=int, default=131072)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not 256 <= args.horizon <= 131072:
        parser.error("horizon must be between 256 and 131072 (int64 audit range)")
    checked, controls = finite_controls()
    result = {"status": "PASS", "scope": "Exact finite-row identity; no uniform seed decay proved",
              "finite_scalar_cross_checks": checked, "coherent_controls": controls,
              "seed_profiles": seed_profiles(args.horizon)}
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "finite_scalar_cross_checks": checked,
                      "seed_times": [r["T"] for r in result["seed_profiles"]],
                      "last_profile": result["seed_profiles"][-1]}, indent=2))
