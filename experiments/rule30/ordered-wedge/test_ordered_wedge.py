"""Behaviour spec for the ordered-wedge measurement.

uv run --with pytest --with numpy python -m pytest -q
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from ordered_wedge import (GLIDE, NKS_LEFT_DEPTHS, cone,  # noqa: E402
                           eventual_period, first_glide_break,
                           first_period_depths, glide_wedge_edge, left_band,
                           right_band)


def test_left_frame_reproduces_the_nks_depth_table():
    """L_j is Wolfram's diagonal j cells in from the left edge; the check is
    that the first-occurrence depths match NKS p. 871 exactly."""
    got = first_period_depths()
    for p in (2, 4, 8, 16):
        assert got[p] == NKS_LEFT_DEPTHS[p], (p, got[p], NKS_LEFT_DEPTHS[p])


def test_the_period_16_plateau_ends_at_87867():
    """The plateau is bounded. Guards against reading a horizon as a law:
    a scan stopping before 87,867 sees period 16 and concludes wrongly."""
    brk = first_glide_break(88200, 200000)
    assert brk is not None, "period 16 must fail somewhere below j = 88200"
    assert brk[0] == NKS_LEFT_DEPTHS[32], brk
    assert first_glide_break(60000, 200000) is None, \
        "and it must hold everywhere below the break"


def test_moving_frames_agree_with_the_plain_update():
    """The two code paths are the same dynamics, so they must agree cell by cell."""
    T = 400
    g, z = cone(T)
    L = left_band(60, T)
    R = right_band(60, T)
    for j in range(0, 61, 7):
        for t in range(j, T + 1, 37):
            assert L[t, j] == g[t, z - t + j], (j, t)
            assert R[t, j] == g[t, z + t - j], (j, t)


def test_rule_90_band_matches_its_own_cone():
    T = 400
    g, z = cone(T, rule=90)
    L = left_band(60, T, rule=90)
    for j in range(0, 61, 11):
        for t in range(j, T + 1, 41):
            assert L[t, j] == g[t, z - t + j], (j, t)


def test_eventual_period_rejects_a_short_tail():
    """A p-periodic tail shorter than the required window must not be reported."""
    seq = np.array([0] * 50 + [1, 0] * 5, dtype=np.uint8)
    assert eventual_period(seq, pcap=8, mintail=40) is None
    assert eventual_period(np.zeros(200, dtype=np.uint8), pcap=8, mintail=40) == (1, 0)


def test_glide_16_holds_on_the_wedge_and_fails_off_it():
    T = 1200
    g, z = cone(T)
    a, viol = glide_wedge_edge(g, z, T, GLIDE)
    assert viol > 0, "there must be violations somewhere: the bulk is disordered"
    assert a is not None and 0.20 < a < 0.30, a
    for t in range(T // 3, T - GLIDE + 1):
        xs = np.arange(-t + GLIDE, int(-0.32 * t) + 1)
        if xs.size:
            assert not (g[t + GLIDE, z + xs - GLIDE] != g[t, z + xs]).any(), t


def test_only_multiples_of_16_have_a_wedge():
    """The wedge is a multiple-of-16 phenomenon, stated so the horizon cannot
    move the verdict: count violations strictly inside x <= -0.32 t."""
    T = 1200
    g, z = cone(T)

    def deep(gl):
        n = 0
        for t in range(T // 3, T - gl + 1):
            xs = np.arange(-t + gl, int(-0.32 * t) + 1)
            if xs.size:
                n += int((g[t + gl, z + xs - gl] != g[t, z + xs]).sum())
        return n

    for gl in (1, 2, 4, 8, 12, 15, 17, 20, 24, 30, 40):
        assert deep(gl) > 0, gl
    for gl in (16, 32, 48, 64, 128):
        assert deep(gl) == 0, gl


def test_rule_90_has_no_bounded_left_period():
    """Obstruction B: replacing OR by XOR destroys the wedge."""
    T = 20000
    sel = [64, 256, 1024]
    L30 = left_band(1024, T, rule=30, keep=sel)
    L90 = left_band(1024, T, rule=90, keep=sel)
    for k, j in enumerate(sel):
        r30 = eventual_period(L30[j:, k], pcap=1024, mintail=2000)
        r90 = eventual_period(L90[j:, k], pcap=1024, mintail=2000)
        assert r30 is not None and r30[0] <= 16, (j, r30)
        assert r90 is not None and r90[0] >= j, (j, r90)
