"""Cross-checks for the image-DFA chain.

The DFA chain claims to reproduce the forward-image cardinalities without
enumerating the domain.  These tests hold it against explicit enumeration and
against the independently written macro in `panel/cert33.py`.
"""

from __future__ import annotations

import importlib.util
import pathlib

from image_dfa import (SIGMA, brute_image_counts, chain, legal_states, macro,
                       minimize, trim)

_CERT = pathlib.Path(__file__).resolve().parents[1] / "panel" / "cert33.py"


def _load_cert33():
    spec = importlib.util.spec_from_file_location("cert33", _CERT)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_macro_matches_cert33_direct_step():
    """The symbol-encoded macro is the same partial map as `direct_step`."""
    cert = _load_cert33()
    checked = 0
    for n in range(1, 9):
        for aw in range(1 << (n - 1)):
            a = [1] + [(aw >> j) & 1 for j in range(n - 1)]
            for bw in range(1 << n):
                b = [(bw >> j) & 1 for j in range(n)]
                aa, bb, survives, _ = cert.direct_step(a, b, 1)
                word = tuple(2 * a[j] + b[j] for j in range(n))
                got = macro(word)
                if not survives:
                    assert got is None
                else:
                    assert got == tuple(2 * aa[j] + bb[j]
                                        for j in range(n + 1))
                checked += 1
    assert checked == sum(1 << (2 * n - 1) for n in range(1, 9))


def test_dfa_counts_match_brute_force():
    """Per-length image counts equal explicit enumeration, seeds 4..10."""
    dfas = chain(layers=5, nmax=16, verbose=False)
    counts = [d.count_by_length(16) for d in dfas]
    for r0 in range(4, 11):
        want = brute_image_counts(r0, layers=len(dfas) - 1)
        for R, size in enumerate(want):
            assert counts[R][r0 + R] == size, (r0, R, counts[R][r0 + R], size)


def test_published_measurements_reproduced():
    """The exact rows recorded in RESULTS-alt-trace-fiber.md."""
    dfas = chain(layers=7, nmax=20, verbose=False)
    counts = [d.count_by_length(20) for d in dfas]
    assert [counts[R][10 + R] for R in range(8)] == \
        [524288, 1681, 371, 118, 46, 24, 7, 5]
    assert [counts[R][12 + R] for R in range(7)] == \
        [8388608, 9800, 1768, 485, 190, 83, 43]


def test_one_step_image_is_eleven_states():
    """The whole one-step image has an 11-state minimal DFA: this is the
    'direct description of the image' the results doc asks for."""
    dfas = chain(layers=1, nmax=4, verbose=False)
    assert len(dfas[1]) == 11


def test_one_step_image_recurrence():
    """|image of all length-q states| = 2a(q-1) + a(q-2) + (-1)^(q+1).

    Growth is (1 + sqrt 2)^q against the domain's 4^q, so the image is
    exponentially thin -- and it is an exact closed form, not a measurement.
    """
    dfas = chain(layers=1, nmax=60, verbose=False)
    c = dfas[1].count_by_length(60)
    a = [c[q + 1] for q in range(60)]        # a[q] = image size at seed q
    assert a[1] == 1 and a[2] == 1
    for q in range(3, 59):
        assert a[q] == 2 * a[q - 1] + a[q - 2] + (-1) ** (q + 1), q


def test_one_step_image_pell_closed_form():
    """At even seed length the image size is exactly a square or twice one:

        a(4m)   = 2 * Pell(2m)^2        Pell  = 1, 2, 5, 12, 29, 70, ...
        a(4m+2) = NSW(m)^2              NSW   = 1, 7, 41, 239, 1393, ...

    So the 9,800 and 1,681 in the results doc are 2*70^2 and 41^2.
    """
    dfas = chain(layers=1, nmax=40, verbose=False)
    c = dfas[1].count_by_length(40)
    a = [c[q + 1] for q in range(40)]
    pell = [0, 1]
    while len(pell) < 40:
        pell.append(2 * pell[-1] + pell[-2])
    nsw = [1, 7]
    while len(nsw) < 40:
        nsw.append(6 * nsw[-1] - nsw[-2])
    for m in range(1, 9):
        assert a[4 * m] == 2 * pell[2 * m] ** 2, (m, a[4 * m])
    for m in range(0, 9):
        assert a[4 * m + 2] == nsw[m] ** 2, (m, a[4 * m + 2])
    assert a[10] == 41 ** 2 == 1681
    assert a[12] == 2 * 70 ** 2 == 9800


def test_minimize_and_trim_preserve_language():
    """Sanity on the automaton plumbing itself."""
    dfas = chain(layers=3, nmax=8, verbose=False)
    for d in dfas:
        m = minimize(trim(d))
        for n in range(1, 9):
            assert m.count_by_length(n) == d.count_by_length(n)


def test_image_words_are_exactly_macro_outputs():
    """Membership, not just counting: every accepted word of the image DFA is a
    macro output, and every macro output is accepted."""
    dfas = chain(layers=1, nmax=8, verbose=False)
    img = dfas[1]
    produced = set()
    for n in range(1, 8):
        for aw in range(1 << (n - 1)):
            a = [1] + [(aw >> j) & 1 for j in range(n - 1)]
            for bw in range(1 << n):
                word = tuple(2 * a[j] + ((bw >> j) & 1) for j in range(n))
                out = macro(word)
                if out is not None:
                    produced.add(out)
    for w in produced:
        assert img.accepts(w), w
    for n in range(1, 9):
        for w in img.words_of_length(n):
            assert w in produced or n > 7, w


def test_legal_states_language():
    d = legal_states()
    assert d.accepts((2, 0, 1, 3)) and d.accepts((3,))
    assert not d.accepts((0, 2)) and not d.accepts((1,)) and not d.accepts(())
    assert d.count_by_length(4) == [0, 2, 8, 32, 128]
    assert SIGMA == 4
