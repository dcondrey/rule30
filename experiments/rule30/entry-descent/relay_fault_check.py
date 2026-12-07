"""Check the external relay-fault identity and the Rule 90 zero-seed control (0111 drive).

G: four driven updates from phase 0 on a finite right row (integer, bit j-1 = x_j).
E(y) = 50 + 128 y prepends P = 0100110. Claimed, for every finite y:
  y even: G(E(y)) = E(G(y));  y odd: G(E(y)) = 90 + 128 (G(y) XOR q(y)) with
  q = 5 if y % 16 == 9, 7 if y % 32 == 17, 4 if y % 16 == 15 and y & 48, else 6;
  and G(E^m(y)) = E^(m-1)(G(E(y))) for m >= 1.
Checked exhaustively for y < 2^20 (identity) and y < 2^14, m <= 4 (iteration); the identity's
locality argument means 2^7 tail assignments decide it, so the range is far past sufficient.
Rule 90 control: x_j(t+1) = x_(j-1)(t) XOR x_(j+1)(t), same drive, zero seed:
claimed x_1(4k) = floor(log2 k) mod 2 for k >= 1; checked for k < 2^15.
Writes relay_fault_check.json.
"""
import json
from pathlib import Path

D = (0, 1, 1, 1)


def G(y):
    for c in D:
        y = ((y << 1) | c) ^ (y | (y >> 1))
    return y


def E(y):
    return 50 + 128 * y


def q(y):
    if y % 16 == 9:
        return 5
    if y % 32 == 17:
        return 7
    if y % 16 == 15 and y & 48:
        return 4
    return 6


def main():
    bad = [y for y in range(1 << 20)
           if G(E(y)) != (E(G(y)) if y % 2 == 0 else 90 + 128 * (G(y) ^ q(y)))]
    it_bad = []
    for y in range(1 << 14):
        for m in range(1, 5):
            Em = y
            for _ in range(m):
                Em = E(Em)
            rhs = G(E(y))
            for _ in range(m - 1):
                rhs = E(rhs)
            if G(Em) != rhs:
                it_bad.append((y, m))
    # Rule 90 zero seed
    T = 4 * (1 << 15)
    row, col1 = 0, []
    for t in range(T):
        if t % 4 == 0:
            col1.append(row & 1)
        row = ((row << 1) | D[t % 4]) ^ (row >> 1)
    r90_bad = [k for k in range(1, len(col1)) if col1[k] != (k.bit_length() - 1) % 2]
    out = dict(identity_range=1 << 20, identity_failures=bad[:10], n_identity_failures=len(bad),
               iteration_failures=it_bad[:10], rule90_k_checked=len(col1) - 1, rule90_failures=r90_bad[:10],
               example=dict(G1=G(1), E1=E(1), G_E1=G(E(1)), E_G1=E(G(1))))
    print(json.dumps(out, indent=1))
    Path(__file__).with_suffix(".json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
