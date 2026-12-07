"""Soundness checks for the generalised sample filter.

The filter is only useful if it never rejects something Rule 30 actually does.
These tests drive real evolutions, which know nothing about the automaton, and
check that every observed sample word is accepted.
"""

from __future__ import annotations

import random

from sample_filter import accepts, minimal_forbidden, sample_nfa, zero_positions


def evolve(row):
    padded = (0, 0) + tuple(row) + (0, 0)
    return tuple(padded[i - 1] ^ (padded[i] | padded[i + 1])
                 for i in range(1, len(padded) - 1))


def spacetime(width, steps, rng):
    """Random initial row, returned as rows with a stable centre index."""
    row = tuple(rng.randint(0, 1) for _ in range(width))
    centre = width // 2
    rows, off = [], centre
    for _ in range(steps):
        rows.append((row, off))
        row = evolve(row)
        off += 1
    return rows


def test_column1_lemma_on_real_evolutions():
    """s(t,1) = 1  =>  s(t+1,1) = 1 XOR c_t, the whole basis of the filter."""
    rng = random.Random(20260908)
    checked = 0
    for _ in range(200):
        rows = spacetime(81, 60, rng)
        for t in range(len(rows) - 1):
            row, off = rows[t]
            nxt, noff = rows[t + 1]
            c_t = row[off]
            s_t1 = row[off + 1]
            s_next1 = nxt[noff + 1]
            if s_t1 == 1:
                assert s_next1 == (1 ^ c_t), (t, c_t, s_t1, s_next1)
                checked += 1
    assert checked > 5000, checked


def test_filter_never_rejects_a_real_sample_word():
    """For every real evolution and every maximal span on which the centre
    follows a periodic word, the observed samples must be accepted."""
    rng = random.Random(4242)
    words = ["01", "10", "001", "010", "100", "0011", "01011"]
    checked = 0
    for word in words:
        p = len(word)
        target = [int(ch) for ch in word]
        for _ in range(120):
            rows = spacetime(81, 55, rng)
            centre = [row[off] for row, off in rows]
            for t0 in range(len(rows) - 1):
                # longest span from t0 matching the periodic word
                span = 0
                while (t0 + span < len(rows)
                       and centre[t0 + span] == target[span % p]):
                    span += 1
                if span < 2:
                    continue
                samples = tuple(rows[t0 + k][0][rows[t0 + k][1] + 1]
                                for k in range(span)
                                if target[k % p] == 0)
                if not samples:
                    continue
                assert accepts(word, samples), (word, t0, span, samples)
                checked += 1
    assert checked > 1000, checked


def test_reproduces_no_11_for_the_alternating_word():
    """The one case with an independent derivation (RESULTS-BILATERAL.md)."""
    assert minimal_forbidden("01") == [(1, 1)]
    assert minimal_forbidden("10") == [(1, 1)]
    assert not accepts("01", (1, 1))
    assert accepts("01", (1, 0, 1, 0, 1, 0))
    assert accepts("01", (0, 0, 0, 0))


def test_period_three_forbidden_set_is_not_finite_type():
    """Minimal forbidden words keep growing, so no finite factor set defines
    the language; a DFA is required.  This is why 'no-11' did not generalise."""
    mf = minimal_forbidden("001", maxlen=9)
    lengths = sorted(len(m) for m in mf)
    assert max(lengths) >= 9, lengths
    assert len(mf) >= 6, mf


def test_automaton_is_small():
    """At most 2p states, the bound claimed in the module docstring."""
    for word in ["01", "001", "0011", "01011", "0010110"]:
        states, _, _ = sample_nfa(word)
        assert len(states) == 2 * len(zero_positions(word))
        assert len(states) <= 2 * len(word)


def test_constant_one_word_is_rejected_cleanly():
    try:
        sample_nfa("1")
    except ValueError:
        return
    raise AssertionError("expected ValueError for a constant-one word")
