"""Regression spec for centre-only forcing, and for the two errors it replaces.

Error 1, retracted: "no cell of col_-2 is ever forced by the centre alone."
Error 2, retracted: forcing holds "exactly when" the centre carries a run of
k ones.  Both were corroborated by measurements that encoded the same wrong
criterion, so every test here is driven by an enumeration that does not know
either claim: exhaustive over initial right rows, or over initial rows.

uv run --with pytest --with numpy python -m pytest -q
"""

from __future__ import annotations

from itertools import product

import numpy as np
import pytest

from reach import (CERTIFICATES, Incomplete, exact_forced, lone_seed,
                   relaxed_forced, run_forced)


def _exhaustive_by_initial_row(word, k):
    """Ground truth by a second, unrelated method: enumerate every initial row
    on [-k, k] and group by centre word.  Independent of the right-row
    construction that exact_forced relies on."""
    W, D = 2 * k + 1, len(word)
    mid = k
    n = 1 << W
    idx = np.arange(n, dtype=np.uint32)
    row = np.zeros((n, W), dtype=np.uint8)
    for b in range(W):
        row[:, b] = (idx >> (W - 1 - b)) & 1
    row0 = row.copy()
    ctr = []
    for _ in range(D):
        ctr.append(row[:, mid])
        nxt = np.zeros_like(row)
        nxt[:, 1:-1] = row[:, :-2] ^ (row[:, 1:-1] | row[:, 2:])
        row = nxt
    want = np.array([int(x) for x in word], dtype=np.uint8)
    sel = np.all(np.stack(ctr, 1) == want, axis=1)
    assert sel.any(), "centre word unrealisable in this window"
    vals = set(int(v) for v in row0[sel, mid - k])
    return (True, vals.pop()) if len(vals) == 1 else (False, None)


@pytest.mark.parametrize("word,k", [("01010", 4), ("01011", 4), ("110010", 4)])
def test_exact_agrees_with_independent_initial_row_enumeration(word, k):
    assert exact_forced([int(x) for x in word], k) == _exhaustive_by_initial_row(word, k)


def test_01010_forces_depth_four_and_nothing_shallower():
    c = [0, 1, 0, 1, 0, 0]
    assert exact_forced(c, 4) == (True, 0)
    for k in (1, 2, 3):
        assert exact_forced(c, k)[0] is False, k


def test_01011_forces_depth_four_to_one():
    assert exact_forced([0, 1, 0, 1, 1, 0], 4) == (True, 1)


def test_rule_90_leaves_the_same_cell_free():
    """The screen the archive requires: an argument that also proves something
    about Rule 90 proves nothing about Rule 30."""
    W, mid, n = 13, 6, 1 << 13
    idx = np.arange(n, dtype=np.uint32)
    row = np.zeros((n, W), dtype=np.uint8)
    for b in range(W):
        row[:, b] = (idx >> (W - 1 - b)) & 1
    row0, ctr = row.copy(), []
    for _ in range(5):
        ctr.append(row[:, mid])
        nxt = np.zeros_like(row)
        nxt[:, 1:-1] = row[:, :-2] ^ row[:, 2:]
        row = nxt
    sel = np.all(np.stack(ctr, 1) == np.array([0, 1, 0, 1, 0], np.uint8), axis=1)
    assert len(set(int(v) for v in row0[sel, mid - 4])) == 2


@pytest.mark.parametrize("t,k,word,val", [c for c in CERTIFICATES if c[1] <= 23])
def test_certificates_hold_and_match_the_lone_seed(t, k, word, val):
    g, z = lone_seed(t + len(word) + 2)
    assert "".join(str(int(v)) for v in g[t:t + len(word), z]) == word
    assert exact_forced([int(x) for x in word], k) == (True, val)


def test_run_of_ones_is_sufficient_on_the_lone_seed():
    T = 2000
    g, z = lone_seed(T)
    for k in range(1, 8):
        n = 0
        for t in range(T - k - 2):
            if all(g[t + i, z] == 1 for i in range(k)):
                n += 1
                assert int(g[t, z - k]) == int(g[t + k, z]) ^ (k % 2), (k, t)
        assert n > 0, k


def test_run_of_ones_is_not_necessary():
    """The retracted 'exactly when'.  Counted over all length-8 centre words,
    not asserted from a formula."""
    beats = 0
    for bits in product((0, 1), repeat=8):
        run = 0
        for v in bits:
            if v != 1:
                break
            run += 1
        for k in range(run + 1, 8):
            if exact_forced(list(bits), k)[0]:
                beats += 1
                break
    assert beats == 116, beats


def test_weaker_engines_never_claim_freedom():
    """Neither approximation may return a False verdict; silence is the only
    legal negative.  This is the invariant that made the two retractions
    possible in the first place."""
    for bits in product((0, 1), repeat=6):
        for k in range(1, 5):
            assert run_forced(list(bits), k)[0] in (True, None)
            assert relaxed_forced(list(bits), k)[0] in (True, None)


def test_weaker_engines_are_sound_where_they_speak():
    for bits in product((0, 1), repeat=6):
        for k in range(1, 5):
            truth = exact_forced(list(bits), k)
            for engine in (run_forced, relaxed_forced):
                f, v = engine(list(bits), k)
                if f:
                    assert truth == (True, v), (bits, k, engine.__name__)


def test_relaxation_misses_the_deep_certificates():
    """Quantifies why it must not be used as an upper bound."""
    for _t, k, word, _val in CERTIFICATES:
        assert relaxed_forced([int(x) for x in word], k)[0] is None, word


def test_incomplete_is_raised_not_guessed():
    with pytest.raises(Incomplete):
        exact_forced([0] * 40, 36, max_bits=34)
