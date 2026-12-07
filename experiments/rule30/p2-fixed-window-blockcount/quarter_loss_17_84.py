"""Reproduce delta_(20,4) = 17/84 (record 64dcb3b05340ef02 / 7d11c7407853907f).

This is the spatial quarter-wave loss of the seed's positive row at time t, a
different object from the centre-column shell loss rho_l(k,j). Reproduced twice:
through the existing quarter_wave_seed_loss_scan.scan (which asserts it), and by
an independent list-based Rule 30 simulation and a direct Gaussian-integer
evaluation of delta = (2Q + D) / (4E) from the definition in
quarter_wave_variance_loss.py.
"""
import sys
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

UNIT = (1, 1j, -1, -1j)  # i^p at position p = 1..t


def rule30_row(t):
    w = 2 * t + 3
    row = [0] * w
    row[t + 1] = 1
    for _ in range(t):
        row = [0] + [(30 >> (4 * row[i - 1] + 2 * row[i] + row[i + 1])) & 1 for i in range(1, w - 1)] + [0]
    return row[t + 2:t + 2 + t]  # cells 1..t right of the centre


def delta(bits, L):
    t = len(bits)
    def win(s, width):  # positions s .. min(s+width-1, t), 1-based
        return sum(UNIT[p % 4] * bits[p - 1] for p in range(s, min(s + width, t + 1)))
    W = [win(s, L) for s in range(1, t + 1)]
    E = sum(abs(w) ** 2 for w in W)
    Q = sum(abs(w) ** 2 for w in W[:L])
    D = sum(abs(W[i] - (W[i + L] if i + L < t else 0)) ** 2 for i in range(t))
    E2 = sum(abs(win(s, 2 * L)) ** 2 for s in range(1, t + 1))
    E, Q, D, E2 = (int(round(x)) for x in (E, Q, D, E2))
    assert E2 == 4 * E - 2 * Q - D
    return (E, E2, Q, D), Fraction(2 * Q + D, 4 * E)


def main():
    from quarter_wave_seed_loss_scan import scan
    existing = scan(20)["time_20_independent_scalar_witness"]
    bits = rule30_row(20)
    assert "".join(map(str, bits)) == "01111011101100010001" == existing["positive_row"]
    energies, d = delta(bits, 4)
    assert energies == (21, 67, 3, 11) and d == Fraction(17, 84)
    print("existing scan:", existing["relative_loss"], " independent:", d, energies)


if __name__ == "__main__":
    main()
