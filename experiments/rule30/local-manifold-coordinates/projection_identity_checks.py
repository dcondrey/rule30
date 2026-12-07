"""Check projection identities and their explicit controls; no trajectory census."""
from itertools import product
import json


def f(a, b, c):
    return a ^ (b | c)


def check():
    for a, b, c, d in product((0, 1), repeat=4):
        out = f(a, b, c) ^ f(b, c, d)
        assert out == a ^ d ^ (c & (b ^ d))
        assert out == (a ^ b) ^ ((1 ^ c) & ((b ^ c) ^ (c ^ d)))
    for c, r, future in product((0, 1), repeat=3):
        left = future ^ (c | r)
        assert left == future ^ c ^ ((1 ^ c) & r)
    assert f(0, 0, 0) ^ f(0, 0, 1) == 1
    assert f(1, 1, 1) ^ f(1, 1, 0) == 0

    for a, b, c, da, db, dc in product((0, 1), repeat=6):
        actual = f(a, b, c) ^ f(a ^ da, b ^ db, c ^ dc)
        expected = da ^ ((1 ^ c) & db) ^ ((1 ^ b) & dc) ^ (db & dc)
        assert actual == expected
    block_step = lambda w: tuple(f(*w[i:i+3]) for i in range(len(w)-2))
    assert block_step((0, 0, 0, 1)) == block_step((1, 0, 1, 1)) == (0, 1)
    inverse = lambda y, pair: (y ^ (pair[0] | pair[1]), pair[0])
    assert inverse(1, (0, 1)) == (0, 0)
    assert inverse(1, (1, 1)) == (0, 1)
    assert inverse(0, (0, 0)) == (0, 0)
    assert inverse(0, (0, 1)) == (1, 0)
    assert {p: inverse(1, p) for p in product((0, 1), repeat=2)} == {
        (0, 0): (1, 0), (1, 0): (0, 1), (0, 1): (0, 0), (1, 1): (0, 1)}

    # Laurent polynomials over F2 as sets of exponents. These three exact
    # rows are the explicit control in the proof, not an extended census.
    r0, r1, r2 = {0}, {-1, 0, 1}, {-2, -1, 2}
    shift = lambda row: {i - 1 for i in row}
    step = lambda row: {i + 1 for i in row} ^ (row | shift(row))
    assert step(r0) == r1 and step(r1) == r2
    same_time = r2 & shift(r2)
    time_convolution = ((r0 & shift(r2)) ^ (r1 & shift(r1))
                        ^ (r2 & shift(r0)))
    assert same_time == {-2} and time_convolution == {0}
    return dict(boolean_wall_cases=16, masked_boundary_cases=8,
                exact_difference_law_cases=64, backward_absorption_control='0001 and 1011 -> 01',
                all_one_output_inverse_cycle=['00', '10', '01'],
                wall_control_outputs=[1, 0],
                correct_time_2_source_exponents=sorted(same_time),
                incorrect_time_2_source_exponents=sorted(time_convolution),
                uniform_claims_basis='written induction and arbitrary-radius construction')


if __name__ == '__main__':
    print(json.dumps(check(), indent=2))
