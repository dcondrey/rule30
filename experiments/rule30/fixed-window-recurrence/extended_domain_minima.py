"""Minimum fixed-window relative loss on the restricted and extended domains.

(P2-C) is stated on `j+l <= k/2`, but the M/N-minimizing scale sits above k/2 at
every large k (RESULTS-p2-flexible-scale-audit.md:194-201), so the stated domain
excludes the scales where the seed's cancellation lives. This recomputes the
per-l minimum on both domains with verify_fixed_window.py's own formula.

The restricted column is the control: it must return the published minima of §4
and record r30-fwr-seed-min-loss-k28, from the same code that produces the
extended column.

A pair with E_j = 0 has zero loss for a degenerate reason and is not a
cancellation event; it is reported separately rather than counted as one.
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / 'experiments/rule30/p2-cross-science-explore.json'
PUBLISHED = {1: Fraction(0), 2: Fraction(5, 8),
             3: Fraction(1611, 1940), 4: Fraction(3711, 4040)}


def minima(shells, jmax):
    out = {}
    for ell in (1, 2, 3, 4):
        best = witness = None
        pairs = 0
        zero_loss = []
        degenerate = []
        for s in shells:
            k, e = s['k'], s['E']
            for j in range(jmax(k, ell) + 1):
                if j + ell >= len(e):
                    continue
                pairs += 1
                loss = Fraction(e[j]) - Fraction(e[j + ell], 1 << ell)
                if not e[j]:
                    degenerate.append((k, j))
                    continue
                ratio = loss / e[j]
                if ratio <= 0:
                    zero_loss.append((k, j))
                if best is None or ratio < best:
                    best, witness = ratio, (k, j)
        out[ell] = {'pairs': pairs, 'min': str(best), 'min_float': round(float(best), 6),
                    'at': witness, 'zero_loss_with_positive_energy': zero_loss,
                    'degenerate_zero_energy': degenerate}
    return out


def main():
    shells = json.loads(DATA.read_text())['shells']
    restricted = minima(shells, lambda k, ell: k // 2 - ell)
    extended = minima(shells, lambda k, ell: k - ell)
    control = {ell: Fraction(restricted[ell]['min']) == PUBLISHED[ell] for ell in PUBLISHED}
    assert all(control.values()), 'restricted domain did not reproduce the published minima: %s' % control
    print(json.dumps({
        'restricted_domain_j_plus_l_le_k_over_2': restricted,
        'extended_domain_j_plus_l_le_k': extended,
        'control_reproduces_published_minima': control,
        'shells': len(shells),
        'scope': ('Stored seed shells k <= 28 only, and shells 13..28 are consumed from '
                  'p2-cross-science-explore.json rather than recomputed. Finite data; '
                  '(P2-C) is neither proved nor refuted here.'),
    }, indent=1))


if __name__ == '__main__':
    main()
