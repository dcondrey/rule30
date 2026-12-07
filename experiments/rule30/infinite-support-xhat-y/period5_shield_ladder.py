"""Push the five pure period-5 shield certificates past buffer J=32.

strengthen/strengthen_4.json stores all five pure period-5 seeds (99cb, 20dc,
60dc, 9b6a, a0dc) as "violation at J=32": the shield certificate found a
counterexample state at every buffer it tried, up to 32. RESULTS-RIGHT-SEED-
MARGIN.md:321-325 reads that as "no period-5 block is a robust shield". A
larger buffer can still close, so the verdict at 32 may be buffer-limited.

The existing drivers rewrite tracked JSON (strengthen_4.json,
shield_certificate_pre0.json), so this imports their functions and writes only
its own log. The spacetime is built 72 columns wide instead of 40 so that
certify() can read J up to 64; near_wall_pattern_from() stops at the first
non-periodic column, which for these seeds is well inside 40, so jstar is
unchanged, and that is asserted against the stored row.

Control: at J=32 each seed must reproduce its stored verdict and state count
exactly. A closed certificate is a proof for that seed at that buffer; a
violation at every J tried is a finite verdict and says nothing past 64.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
FB = Path(__file__).resolve().parents[1] / 'p1-period2-invariant' / 'forward-boundary'
sys.path.insert(0, str(FB))
sys.path.insert(0, str(FB / 'strengthen'))

from shield_certificate import spacetime, certify  # noqa: E402
from strengthen_4 import near_wall_pattern_from  # noqa: E402

WIDTH, T, W = 16, 4200, 72
SEEDS = ['99cb', '20dc', '60dc', '9b6a', 'a0dc']
CAP = 6_000_000


def stored_rows():
    rows = json.loads((FB / 'strengthen' / 'strengthen_4.json').read_text())
    return {r['seed']: r for r in rows if r.get('p') == 5 and r['seed'] in SEEDS}


def main(jmax):
    t0_clock = time.monotonic()
    stored = stored_rows()
    assert set(stored) == set(SEEDS), sorted(stored)
    out = []
    for seed in SEEDS:
        r = stored[seed]
        s = int(seed, 16)
        bits = np.array([(s >> j) & 1 for j in range(WIDTH)], np.uint8)
        st = spacetime(bits, T, W)
        jstar, L, t0, pattern = near_wall_pattern_from(st, 2 * r['pre'] + 2, r['t0'])
        assert (jstar, L, t0) == (r['jstar'], r['L'], r['t0']), (seed, jstar, L, t0, r)
        v32, n32 = certify(st, jstar, L, t0, pattern, 32, cap=CAP)
        control = (f'{v32} at J=32' == r['verdict'] and n32 == r['states'])
        if not control:
            raise SystemExit(f'CONTROL FAILED {seed}: J=32 gave {v32}/{n32}, stored '
                             f'{r["verdict"]}/{r["states"]}')
        trail, verdict = [], None
        for J in range(34, jmax + 1, 2):
            v, n = certify(st, jstar, L, t0, pattern, J, cap=CAP)
            trail.append([J, v, n])
            if v == 'closed':
                verdict = f'PROVED at J={J}'
                break
        if verdict is None:
            verdict = f'{trail[-1][1]} at J={trail[-1][0]}' if trail else 'not run'
        out.append({'seed': seed, 'jstar': jstar, 'L': L, 't0': t0,
                    'control_J32': [v32, n32], 'verdict': verdict, 'trail': trail})
        print(json.dumps(out[-1]), flush=True)
    print(json.dumps({'seeds': out, 'jmax': jmax, 'cap': CAP,
                      'seconds': round(time.monotonic() - t0_clock, 1),
                      'scope': 'Five pure period-5 seeds, buffers J=34..%d step 2. A closed '
                               'certificate proves that seed robust at that buffer; a violation '
                               'at every J tried is finite and says nothing past %d.' % (jmax, jmax)}))


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 64)
