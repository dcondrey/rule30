"""Behaviour spec for the 4-cell-unit frame.

uv run --with pytest --with numpy python -m pytest -q
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from tiling import (  # noqa: E402
    coupling_density, determinism_directions, legal_tiles)


def test_exactly_eight_legal_tiles():
    assert len(legal_tiles()) == 8


def test_rule_30_has_two_determinism_directions_and_they_are_d_and_a():
    """d is the rule; a is left permutivity. b and c fail because the OR is
    not invertible in either argument -- that is where information is lost."""
    got = determinism_directions(30)
    assert got == {"a": True, "b": False, "c": False, "d": True}, got


def test_rule_90_fails_only_at_a_site_it_does_not_read():
    """The control, and the contrast that matters.

    Rule 90's tile is d = a XOR c: it never reads b, so b is undetermined
    because it is a dummy, and the tile set is a product with one free
    coordinate. Rule 30 reads all four sites and is still non-invertible at
    two of them. Same arity, different reason -- so 'two of four' is not a
    generic fact about 4-cell units, it is the OR."""
    assert determinism_directions(90) == {"a": True, "b": False,
                                          "c": True, "d": True}
    t90 = legal_tiles(90)
    assert all(t90[(a, 0, c)] == t90[(a, 1, c)]
               for a in (0, 1) for c in (0, 1)), "b must be a dummy for 90"
    t30 = legal_tiles(30)
    assert any(t30[(a, 0, c)] != t30[(a, 1, c)]
               for a in (0, 1) for c in (0, 1)), "b must be live for 30"


def test_no_rotation_is_a_symmetry_of_rule_30():
    """Rotating the unit is only informative if some rotation fixes rule 30.
    None does: the orbit under mirror and complement has four members and 30
    is fixed by neither generator, so a rotated system is a different system
    and a result about it is obstruction B in its purest form."""
    from rotations import complement, mirror, rule_orbit
    assert mirror(30) == 86 and complement(30) == 135
    assert sorted(rule_orbit(30)) == [30, 86, 135, 149]
    assert mirror(30) != 30 and complement(30) != 30
    assert mirror(mirror(30)) == 30 and complement(complement(30)) == 30


def test_period_test_refuses_a_horizon_too_short_to_certify():
    """A short window must raise, not report "no period". Silently returning
    None there is a false negative that reads as aperiodicity."""
    import pytest

    from rotations import eventual_period
    with pytest.raises(ValueError, match="horizon too short"):
        eventual_period(0, 4000, qmax=4000)
    assert eventual_period(0, 20000, qmax=4000) == 1


def test_switching_systems_keep_the_centre_aperiodic():
    """The controls, in case aperiodicity were fragile under mirroring.
    It is not: no schedule yields a period within the cap."""
    from rotations import centre_trace, eventual_period, mirror, schedules
    T = 3000
    for name, sch in schedules(mirror(30)).items():
        assert eventual_period(centre_trace(sch, T), T, qmax=300) is None, name


def test_rule_90_is_mirror_symmetric_and_rule_30_is_fixed_by_nothing():
    """Why the rotation question has different answers for the two rules:
    rule 90's orbit has two members because mirror fixes it, rule 30's has
    four because nothing does."""
    from rotations import complement, mirror, rule_orbit
    assert mirror(90) == 90, "rule 90 is its own mirror"
    assert sorted(rule_orbit(90)) == [90, 165]
    assert mirror(30) != 30 and complement(30) != 30


def test_the_saturating_branch_is_sublattice_independent_and_not_rare():
    """c = 1 gives d = NOT a exactly (asserted inside coupling_density), but
    the coupled branch fires at half of all sites, so the sublattice does not
    decouple and the Rule 18 defect method does not transfer."""
    rho = coupling_density(600)
    assert 0.48 < rho < 0.52, rho
