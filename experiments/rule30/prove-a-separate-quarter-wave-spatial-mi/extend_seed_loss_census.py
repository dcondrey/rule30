"""Seed mesoscopic quarter-wave loss census beyond the published horizon.

`quarter_wave_seed_loss_scan.py` caps its CLI at t=8192 as a declared audit
scope; `scan()` itself is horizon-parametric, and this runs the same function
further. Nothing here changes the engine, so the published minima must
reappear as a prefix of these.

The point is the kill at RESULTS-seed-loss-certificate-search.md:54-59, which
disproves delta >= 1/4 for every seed row and dyadic scale 4 <= L <= sqrt(t)
but explicitly leaves an eventual version alive. One violation at t=20 is a
small-t exception; a second far from it would make the exception recurring, and
any delta < 1/8 would kill that document's own worked eta = 1/8 example.

Finite census. It proves no all-time bound and nothing is extrapolated.
"""
import json
import sys
import time
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
RULE30 = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RULE30))

from quarter_wave_seed_loss_scan import scan

PUBLISHED_MIN_BY_SCALE = ['17/84', '87/241', '750/1951', '17469/46664', '33619/84280']


def main(horizon):
    start = time.monotonic()
    result = scan(horizon)
    minima = result['minimum_by_scale']
    violations = result['strict_violations_of_loss_at_least_one_quarter']
    published = [Fraction(x) for x in PUBLISHED_MIN_BY_SCALE]
    fresh = [Fraction(m['relative_loss']) for m in minima]
    # The published run is a prefix of this one, so its per-scale minima must
    # still bound these from above, scale by scale, where both exist.
    regressions = [(str(p), str(f)) for p, f in zip(published, fresh) if f > p]
    print(json.dumps({
        'horizon': horizon,
        'row_scale_cases': result['row_scale_cases'],
        'minimum_by_scale': [{'L': m['L'], 't': m['t'], 'relative_loss': m['relative_loss'],
                              'float': round(float(Fraction(m['relative_loss'])), 6)}
                             for m in minima],
        'violations_of_quarter_loss': violations,
        'violations_below_one_eighth': [v for v in violations
                                        if Fraction(v['relative_loss']) < Fraction(1, 8)],
        'published_prefix_consistent': not regressions,
        'regressions_against_published': regressions,
        'time_20_witness_reproduced': result['time_20_independent_scalar_witness'] is not None,
        'seconds': round(time.monotonic() - start, 1),
        'scope': ('Every integer 16 <= t <= %d and every dyadic L with 4 <= L <= floor(sqrt(t)). '
                  'Finite census; no all-time seed loss bound proved or disproved past it.'
                  % horizon),
    }, indent=1))


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 16384)
