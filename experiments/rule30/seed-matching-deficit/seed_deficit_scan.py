"""Single-interval deficits D_+(R), D_-(R) on the Rule 30 seed shells.

The matching node's target is about D_+ + D_- = o(R), and D_± has never been
computed on the seed at any (k, R): the only stored deficit is the k=20, R=1024
neighborhood certificate, and the only other D_± in the tree belongs to a
24-symbol artificial word.

d_+([a,b)) = #{+1 in [a,b)} - #{-1 in [a-R, b+R)}, clipped to the shell. With
P the prefix count of +1 and Q of -1,

    d_+([a,b)) = f(b) - g(a),  f(b) = P_b - Q_min(N,b+R),  g(a) = P_a - Q_max(0,a-R)

so one pass with a running minimum of g gives the exact maximum over all a < b.
Clipping is done by clamping the prefix index, never by special-casing the ends:
the stored k=20 certificate's expanded interval clips on the right, and a scan
that mishandles that does not reproduce its 814.

Collection deficiencies come from the stored U_R rows, not recomputed here:
Delta_+ = (U_R + sum z)/2 and Delta_- = (U_R - sum z)/2, by the exact collection
formula and its corollary. Delta_+ == D_+ means one interval already attains the
collection maximum, which is what the artificial ++++---- kill needs to fail.

Finite measurement over the stated shells and radii. It proves no asymptotic
statement and refutes none; the radius in the target is one the prover chooses,
and no fixed grid is evidence against a schedule.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
RULE30 = HERE.parent
sys.path.insert(0, str(RULE30))

from center_column import center_column
from p2_cross_science_explore import SOURCE

OFFSET, ORDER = 239, 'big'
STORED = RULE30 / 'p2-cancellation-mechanism.json'
CONTROL = {'k': 20, 'R': 1024, 'D_plus': 814}


def check_alignment(bits=8192):
    """The offset is inherited; re-derive it before trusting a single number."""
    reference = np.frombuffer(center_column(bits), dtype=np.uint8)
    blob = np.memmap(SOURCE, dtype=np.uint8, mode='r')
    got = np.unpackbits(blob[OFFSET:OFFSET + bits // 8], bitorder=ORDER)
    if not np.array_equal(reference, got):
        raise SystemExit('payload alignment failed: offset %d %s does not match %d '
                         'regenerated centre bits' % (OFFSET, ORDER, bits))
    return bits


def shell_signs(k):
    """z_t = 1-2 bit(t) for t in [2^k, 2^(k+1)), as +1/-1 int8."""
    blob = np.memmap(SOURCE, dtype=np.uint8, mode='r')[OFFSET:]
    start, stop = 1 << k, 1 << (k + 1)
    raw = np.unpackbits(blob[start // 8:stop // 8], bitorder=ORDER)
    return (1 - 2 * raw.astype(np.int8))


def deficits(z, R):
    """Exact D_+ and D_- for this shell and radius, O(N) each."""
    n = z.size
    out = {}
    for sign, key in ((1, 'D_plus'), (-1, 'D_minus')):
        inside = np.cumsum(z == sign, dtype=np.int64)
        other = np.cumsum(z == -sign, dtype=np.int64)
        P = np.concatenate(([0], inside))              # P[i] = count in [0,i)
        Q = np.concatenate(([0], other))
        b = np.arange(n + 1)
        f = P - Q[np.minimum(n, b + R)]
        g = P - Q[np.maximum(0, b - R)]
        best = int(np.max(f[1:] - np.minimum.accumulate(g[:-1])))
        out[key] = max(0, best)
    return out


def main(max_k):
    t0 = time.monotonic()
    check_alignment()
    stored = json.loads(STORED.read_text())
    rows_by_kr = {}
    for row in stored.get('queue_profiles', []):
        rows_by_kr[(row['k'], row['R'])] = row

    results = []
    control_seen = None
    for k in range(10, max_k + 1):
        z = shell_signs(k)
        n = z.size
        total = int(z.sum(dtype=np.int64))
        radii = [1 << j for j in range(3, k - 1)]
        for R in radii:
            d = deficits(z, R)
            row = {'k': k, 'N': n, 'R': R, 'signed_sum': total, **d,
                   'D_sum': d['D_plus'] + d['D_minus'],
                   'D_sum_over_R': round((d['D_plus'] + d['D_minus']) / R, 4)}
            known = rows_by_kr.get((k, R))
            if known:
                U = known['U']
                row['U_R'] = U
                row['Delta_plus'] = (U + total) // 2
                row['Delta_minus'] = (U - total) // 2
                row['single_interval_attains_collection'] = (row['Delta_plus'] == d['D_plus'])
                packing = 1 + (n - 1) // (2 * R + 1)
                row['packing_factor'] = packing
                row['packing_bound'] = packing * row['D_sum']
                row['packing_slack_ratio'] = round(packing * row['D_sum'] / U, 1) if U else None
            results.append(row)
            if (k, R) == (CONTROL['k'], CONTROL['R']):
                control_seen = d['D_plus']
        del z

    if control_seen != CONTROL['D_plus']:
        raise SystemExit('CONTROL FAILED: k=20 R=1024 gave D_+=%s, stored certificate says %d'
                         % (control_seen, CONTROL['D_plus']))

    compared = [r for r in results if 'single_interval_attains_collection' in r]
    print(json.dumps({
        'alignment_reverified_bits': 8192,
        'control': {'k': 20, 'R': 1024, 'D_plus': control_seen,
                    'matches_stored_certificate': True},
        'shells': 'k = 10..%d' % max_k,
        'radii': 'R = 2^j, 3 <= j <= k-2',
        'rows': results,
        'rows_with_stored_U_R': compared,
        'single_interval_attains_collection_everywhere_compared':
            all(r['single_interval_attains_collection'] for r in compared) if compared else None,
        'seconds': round(time.monotonic() - t0, 1),
        'scope': ('Exact over the stated shells and radii only. D_+ and D_- are exact; Delta_± are '
                  'derived from stored U_R rows and exist only where those rows do. The radius in '
                  'the target statement is one a prover chooses, so a fixed grid is not evidence '
                  'for or against any schedule. Nothing here is asymptotic.'),
    }, indent=1))


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 22)
