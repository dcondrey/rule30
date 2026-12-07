"""Toy ranks for validating adv_test_rank.py (use as adv_toy_ranks.py:NAME).

R_pop: popcount. R_width: bit length. R_3pop: 3 * popcount. R_width_pop: width + popcount.
R_remaining: the remaining number of bad events, by simulation to certified entry; it satisfies
the inequality with equality by construction (G is injective, so the state determines it).
"""
from adv_lib import run


def R_pop(y):
    return bin(y).count("1")


def R_width(y):
    return y.bit_length()


def R_3pop(y):
    return 3 * bin(y).count("1")


def R_width_pop(y):
    return y.bit_length() + bin(y).count("1")


def R_remaining(y):
    return len(run(y)[0])


def R_remaining_cap16(y):
    """Must first fail at seed 1967 (the unique width-11 seed with N = 17; all narrower seeds have N <= 10)."""
    return min(len(run(y)[0]), 16)
