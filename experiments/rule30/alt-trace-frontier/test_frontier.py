"""Regression spec for the zero-cost frontier lemmas.

Each test corresponds to a PROVED claim in `docs/rule30/RESULTS-alt-trace-fiber.md`.
The counts asserted here are the counts quoted in that document, so a change in
either must break this file.

    uv run --with pytest python -m pytest -q
"""

from __future__ import annotations

import os
from itertools import product

import pytest

from frontier import (SUPPORT_TABLE, TORUS_ROWS, H1, coupling_matrix,
                      left_cells, omega_closed, omega_triple_count, parity,
                      rank_f2, suffix_parity, support_H, zero_cost_macro)


def test_omega_counts_pairwise_interval_overlap():
    """What Omega is: parity of #{(k,i,m) : P_i = O_m = 1, k < i, k <= m}.
    Equivalently the parity of the total area of pairwise overlaps between the
    left-intervals [1,i-1] of the P-ones and [1,m] of the O-ones."""
    for T in range(1, 8):
        for O in product((0, 1), repeat=T):
            for P in product((0, 1), repeat=T + 1):
                assert omega_closed(list(P), list(O), 0) == \
                    omega_triple_count(list(P), list(O))


def test_L1_suffix_parity_is_odd_index_parity():
    for n in range(1, 13):
        for bits in product((0, 1), repeat=n):
            assert parity(suffix_parity(list(bits))) == H1(list(bits))


def _all_states(Ts):
    for T in Ts:
        for A in product((0, 1), repeat=T):
            for B in product((0, 1), repeat=T - 1):
                for c_prev, c_T, c_next in product((0, 1), repeat=3):
                    yield T, list(A), list(B), c_prev, c_T, c_next


def _sweep(Ts):
    """-> (total, live, wrong_const), checking L2 and L3 on the way."""
    tot = live = wrong_const = 0
    for _T, A, B, c_prev, c_T, c_next in _all_states(Ts):
        tot += 1
        r = zero_cost_macro(A, B, c_prev, c_T, c_next)
        if r is None:
            continue
        live += 1
        # L2: zero cost collapses both scans to suffix parity
        assert r["C"][-1] == 0
        assert r["C"][:-1] == suffix_parity(r["O"])
        assert r["D"][-1] == 0
        assert r["D"][:-1] == suffix_parity(r["P"])
        # L3: the leading term is the centre bit
        assert r["pi_next"] == c_next ^ H1(r["O"]) ^ H1(r["P"]) ^ r["Omega"]
        if r["pi_next"] != 1 ^ H1(r["O"]) ^ H1(r["P"]) ^ r["Omega"]:
            wrong_const += 1
    return tot, live, wrong_const


def test_L2_and_L3_on_every_frontier_to_T_six():
    tot, live, wrong_const = _sweep(range(3, 7))
    assert live > 0
    # the constant-1 form fails on exactly the c_next = 0 half
    assert wrong_const == live // 2, (live, wrong_const)


@pytest.mark.skipif(not os.environ.get("RULE30_SLOW"),
                    reason="exhaustive T=3..8 sweep; set RULE30_SLOW=1")
def test_L2_and_L3_reproduce_the_counts_quoted_in_the_results_doc():
    tot, live, wrong_const = _sweep(range(3, 9))
    assert (tot, live) == (349440, 174552), (tot, live)
    assert wrong_const == live // 2, wrong_const


def test_L4_omega_closed_form():
    for T in range(1, 8):
        for O in product((0, 1), repeat=T):
            for P in product((0, 1), repeat=T + 1):
                for c_next in (0, 1):
                    C = suffix_parity(list(O)) + [0]
                    D = suffix_parity(list(P)) + [0]
                    direct = 0
                    for j in range(1, T + 3):
                        direct ^= D[j - 1] & (C[j - 2] if j >= 2 else c_next)
                    assert direct == omega_closed(list(P), list(O), c_next)


@pytest.mark.parametrize("T", [2, 3, 5, 8, 13, 20, 32, 48, 64])
def test_L4_coupling_matrix_has_full_rank(T):
    """Omega needs T independent bilinear products, so no bounded moment family
    can capture it.  This is what keeps the increasing-order ladder alive."""
    assert rank_f2(coupling_matrix(T)) == T


def test_L4_row_differences_are_suffix_indicators():
    """The one-line proof of full rank, asserted rather than trusted."""
    for T in (4, 8, 15):
        M = coupling_matrix(T)
        for i in range(T):
            d = [a ^ b for a, b in zip(M[i], M[i + 1])]
            assert d == [0] * i + [1] * (T - i), (T, i, d)


@pytest.mark.parametrize("word", sorted(SUPPORT_TABLE))
def test_support_budget_matches_the_recorded_table(word):
    """The recorded H_01/H_10 tables are under the no-11 model."""
    for K, expected in SUPPORT_TABLE[word].items():
        h, _nodes, hit = support_H(word, K, hardcore=True)
        assert not hit, (word, K)
        assert h == expected, (word, K, h, expected)


def test_the_two_relaxations_are_not_interchangeable():
    """Guard against the mistake that produced a wrong archive table: the
    one-step condition alone imposes nothing between consecutive samples of an
    alternating centre, so it gives strictly larger H than the no-11 model."""
    weak = [support_H("01", K)[0] for K in range(5)]
    strong = [support_H("01", K, hardcore=True)[0] for K in range(5)]
    assert weak == [1, 7, 17, 23, 33], weak
    assert strong == [1, 7, 17, 21, 28], strong
    assert all(a >= b for a, b in zip(weak, strong))


def test_support_route_terminates_for_every_word_of_period_two_to_five():
    """The route is not period-two-specific: all 52 nonconstant words."""
    n = 0
    for p in range(2, 6):
        for bits in product((0, 1), repeat=p):
            if len(set(bits)) == 1:
                continue
            w = "".join(map(str, bits))
            n += 1
            for K in (0, 1, 2, 3):
                _h, _nodes, hit = support_H(w, K, cap=60)
                assert not hit, (w, K)
    assert n == 52, n


def test_all_zero_centre_does_not_terminate():
    """Control: the all-zeros fixed point has zero support, so the support route
    cannot see the zero-tail theorem.  A terminating result here would be a bug."""
    _h, _nodes, hit = support_H("0", 3, cap=60)
    assert hit


def test_all_one_centre_has_rate_two():
    """Control: matches the proved checkerboard left tail at density 1/2."""
    hs = [support_H("1", K, cap=60)[0] for K in range(6)]
    assert hs == [1, 3, 5, 7, 9, 11], hs


def test_torus_is_a_genuine_orbit_with_density_one_seventh():
    """H(K) >= 7K over actual-right configurations, so no universal support
    density above 1/7 is provable."""
    W = 7
    g = [[int(ch) for ch in r] for r in TORUS_ROWS]
    for t in range(4):
        cur, nxt = g[t], g[(t + 1) % 4]
        for x in range(W):
            assert cur[(x - 1) % W] ^ (cur[x] | cur[(x + 1) % W]) == nxt[x]
    assert [g[t][0] for t in range(4)] == [0, 1, 0, 1]
    left = [g[0][(-j) % W] for j in range(1, 7 * 5 + 1)]
    assert [j for j, v in enumerate(left, 1) if v] == [1, 8, 15, 22, 29]
    for K in (1, 2, 3, 5):
        assert sum(left[:7 * K]) == K


@pytest.mark.skipif(not os.environ.get("RULE30_SLOW"),
                    reason="budget-26 tree is ~28M nodes; set RULE30_SLOW=1")
@pytest.mark.parametrize("word, expected, cap", [("01", 191, 194), ("10", 119, 122)])
def test_alternating_certificate_forces_twenty_seven_ones(word, expected, cap):
    """(01)^96 0 over 193 centre cells forces >= 27 ones in the first 192 left
    cells; and (10)^60 1 over 121 cells forces >= 27 in the first 120."""
    # Search beyond the claimed maximum; reaching the cap is not a certificate.
    h, _nodes, hit_cap = support_H(word, 26, cap=cap, hardcore=True)
    assert not hit_cap, (word, cap)
    assert h == expected


def test_left_cells_is_defined_on_the_certificate_range():
    assert left_cells("01", [0] * 120, 10) is not None
