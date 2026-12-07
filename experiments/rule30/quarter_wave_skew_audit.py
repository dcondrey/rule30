"""Exact controls for spatial phase skew products and alleged zero modes.

The controls refute specified general implications, not the lone-seed
sublinear quarter-wave conjecture. No asymptotic seed assertion is tested.
"""

from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import argparse

from quarter_wave_current_audit import scalar_step, scalar_current, scalar_potential


WEIGHT = (0, 1, 0, -1)


def shift(word):
    return word[1:] + word[:1]


def ring_step(word):
    return tuple(word[(j - 1) % len(word)] ^ (word[j] | word[(j + 1) % len(word)])
                 for j in range(len(word)))


def run():
    matrix = [[int(b == (a + 1) % 4) for b in range(4)] for a in range(4)]
    for eigenvalue in (1, 1j, -1, -1j):
        vector = [eigenvalue**a for a in range(4)]
        assert all(sum(matrix[a][b] * vector[b] for b in range(4))
                   == eigenvalue * vector[a] for a in range(4))
    assert all(sum(matrix[a][b] for a in range(4)) == 1 for b in range(4))

    word = (0, 1, 0, 0)
    orbit = []
    for a in range(4):
        orbit.append((word, a))
        word = shift(word)
    assert len(set(orbit)) == 4
    assert all((shift(w), (a + 1) % 4) == orbit[(j + 1) % 4]
               for j, (w, a) in enumerate(orbit))
    biased_mean = Fraction(sum(WEIGHT[a] * w[0] for w, a in orbit), 4)
    assert biased_mean == Fraction(1, 4)

    rows = [tuple(map(int, s)) for s in
            ("100111110000", "111100001001", "000010011111")]
    assert all(ring_step(row) == rows[(j + 1) % 3] for j, row in enumerate(rows))
    joint = Counter((row[j:] + row[:j], j % 4) for row in rows for j in range(12))
    shifted = Counter()
    evolved = Counter()
    for (row, phase), count in joint.items():
        shifted[(shift(row), (phase + 1) % 4)] += count
        evolved[(ring_step(row), phase)] += count
    assert shifted == joint == evolved
    joint_mean = Fraction(sum(count * WEIGHT[a] * row[0]
                              for (row, a), count in joint.items()), 36)
    assert joint_mean == Fraction(-1, 12)

    # Same phase-conditioned one-cell means, different next means.
    fair_next = Fraction(sum(p ^ (q | r) for p in range(2)
                             for q in range(2) for r in range(2)), 8)
    constant_mixture_next = Fraction((0 ^ (0 | 0)) + (1 ^ (1 | 1)), 2)
    assert fair_next == Fraction(1, 2) and constant_mixture_next == 0

    cells = {0}
    witnesses = {}
    cylinder_checks = 0
    block_energy_checks = 0
    for t in range(129):
        p = scalar_potential(cells)
        if t in (0, 1, 2, 21, 22):
            witnesses[t] = {"P": p, "center": int(0 in cells),
                            "K": scalar_current(cells),
                            "full_sine": sum(WEIGHT[i % 4] for i in cells)}
        if t:
            assert p == sum(WEIGHT[i % 4] * int(i in cells) for i in range(1, t + 1))
            for width in range(1, 5):
                def block(i):
                    return tuple(int(i + j in cells) for j in range(width))
                original = Counter((block(i), i % 4) for i in range(1, t + 1))
                pushed = Counter((block(i + 1), (i + 1) % 4) for i in range(1, t + 1))
                expected = original.copy()
                expected[(block(1), 1)] -= 1
                expected[(block(t + 1), (t + 1) % 4)] += 1
                assert pushed == +expected
                assert sum(abs(pushed[key] - original[key])
                           for key in pushed.keys() | original.keys()) <= 2
                cylinder_checks += 1
            for length in (1, 2, 4, 8, 16):
                square_sum = 0
                for start in range(1, t + 1):
                    real = sum((1 if r % 4 == 0 else -1 if r % 4 == 2 else 0)
                               * int(start + r in cells) for r in range(length))
                    imag = sum(WEIGHT[r % 4] * int(start + r in cells)
                               for r in range(length))
                    square_sum += real * real + imag * imag
                # Squared form of |P|/t <= sqrt(V) + (length-1)/t.
                assert length**2 * max(0, abs(p) - length + 1)**2 <= t * square_sum
                block_energy_checks += 1
        cells = scalar_step(cells)
    assert witnesses[0]["P"] == 0 and witnesses[1]["P"] == 1
    assert witnesses[21]["P"] == witnesses[21]["center"] == 0
    assert witnesses[21]["K"] == 3 and witnesses[22]["P"] == -3
    assert witnesses[0]["full_sine"] == witnesses[1]["full_sine"] == 0
    assert witnesses[2]["full_sine"] == -1
    return {
        "status": "PASS",
        "scope": "Exact operators, counterexamples, and finite seed witnesses; no seed limit theorem",
        "phase_transition_rows": matrix,
        "phase_eigenvalues": ["1", "i", "-1", "-i"],
        "unique_four_cycle_phase_weighted_mean": str(biased_mean),
        "joint_space_time_invariant_phase_weighted_mean": str(joint_mean),
        "one_cell_nonclosure_next_means": [str(fair_next), str(constant_mixture_next)],
        "seed_mode_witnesses": witnesses,
        "seed_cylinder_boundary_checks": cylinder_checks,
        "seed_spatial_block_energy_checks": block_energy_checks,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    encoded = json.dumps(run(), indent=2) + "\n"
    if args.output:
        args.output.write_text(encoded)
    print(encoded, end="")
