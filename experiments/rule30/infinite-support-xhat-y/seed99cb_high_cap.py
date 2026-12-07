"""Seed 99cb at the buffers where period5_shield_ladder.py hit its state cap.

99cb (j*=9) is the only pure period-5 seed of width 16 inside the class
RESULTS-RIGHT-SEED-MARGIN.md:321-325 scopes, j* <= 12. The ladder found an
outright violation at every buffer J = 34..56, with the states needed growing to
3,718,373 at J = 56, then hit its 6,000,000 cap at J = 58..64, so those buffers
are undecided rather than failed. This re-runs exactly those buffers with a
larger cap. A violation extends the failing range; a closure would be the first
robust period-5 shield with j* <= 12; a cap again leaves it undecided.

Control: at J = 56 the run must reproduce the stored violation and its state
count exactly, from the same inputs the committed ladder builds.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from period5_shield_ladder import FB, T, W, WIDTH, stored_rows  # noqa: E402

sys.path.insert(0, str(FB))
sys.path.insert(0, str(FB / 'strengthen'))
from shield_certificate import spacetime, certify  # noqa: E402
from strengthen_4 import near_wall_pattern_from  # noqa: E402

SEED = '99cb'
STORED_J56 = ('violation', 3718373)


def main(cap, buffers):
    t0 = time.monotonic()
    r = stored_rows()[SEED]
    s = int(SEED, 16)
    bits = np.array([(s >> j) & 1 for j in range(WIDTH)], np.uint8)
    st = spacetime(bits, T, W)
    jstar, L, start, pattern = near_wall_pattern_from(st, 2 * r['pre'] + 2, r['t0'])
    assert (jstar, L, start) == (r['jstar'], r['L'], r['t0'])
    control = certify(st, jstar, L, start, pattern, 56, cap=cap)
    if tuple(control) != STORED_J56:
        raise SystemExit(f'CONTROL FAILED: J=56 gave {control}, expected {STORED_J56}')
    trail = []
    for J in buffers:
        v, n = certify(st, jstar, L, start, pattern, J, cap=cap)
        trail.append([J, v, n])
        print(json.dumps({'J': J, 'verdict': v, 'states': n,
                          'elapsed': round(time.monotonic() - t0, 1)}), flush=True)
        if v == 'closed':
            break
    print(json.dumps({'seed': SEED, 'jstar': jstar, 'cap': cap, 'control_J56': list(control),
                      'trail': trail, 'seconds': round(time.monotonic() - t0, 1)}))


if __name__ == '__main__':
    cap = int(sys.argv[1]) if len(sys.argv) > 1 else 24_000_000
    buffers = [int(x) for x in sys.argv[2:]] or [58, 60, 62, 64]
    main(cap, buffers)
