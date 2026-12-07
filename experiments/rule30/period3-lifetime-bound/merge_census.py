"""Merge the two v_0-split halves of origin_census output into one table.
Usage: uv run python merge_census.py census-28-v0_0.log census-28-v0_1.log > census-28-merged.txt
"""
import re
import sys
from collections import Counter

rows = {}
for path in sys.argv[1:]:
    for line in open(path):
        f = dict(re.findall(r'(\w+)=(\S*)', line))
        K = int(f['K'])
        hist = Counter({int(a): int(b) for a, b in
                        (p.split(':') for p in f['hist'].strip(',').split(',') if p)})
        r = rows.setdefault(K, {'hist': Counter(), 'max': -1, 'maxdelta': -10**9,
                                'mindelta': 10**9})
        r['hist'] += hist
        if int(f['max_tau']) > r['max']:
            r['max'], r['argmax'], r['branches'] = int(f['max_tau']), f['argmax_v'], f['branches']
        if int(f['maxdelta']) > r['maxdelta']:
            r['maxdelta'], r['delta_v'] = int(f['maxdelta']), f['delta_v']
        r['mindelta'] = min(r['mindelta'], int(f['mindelta']))
print('K B(K) words  argmax_v(v_0..v_K-1)  branches  max_delta  witness_vd  min_delta  hist(tau:count)')
for K in sorted(rows):
    r = rows[K]
    assert sum(r['hist'].values()) == 2 ** K
    h = ','.join(f'{t}:{c}' for t, c in sorted(r['hist'].items()))
    print(K, r['max'], 2 ** K, r['argmax'] or '.', r['branches'] or '.', r['maxdelta'], r['delta_v'] or '.',
          r['mindelta'], h)
