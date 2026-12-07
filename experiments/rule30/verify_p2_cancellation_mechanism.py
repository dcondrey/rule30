"""Independent integer checks of weighted diversity and local witnesses."""
import json
from fractions import Fraction
from pathlib import Path

import numpy as np

from center_column import center_column
from p2_cross_science_explore import SOURCE

HERE = Path(__file__).resolve().parent
data = json.loads((HERE/'p2-cancellation-mechanism.json').read_text())
payload = np.memmap(SOURCE, dtype=np.uint8, mode='r')[239:239+125_000_000]
prefix_seed = center_column(8192)

witness_checks = 0
for r in data['group_profiles']:
    w, length = r['max_witness'], r['L']
    start = w['start']
    if start+4*length <= 8192:
        bits = prefix_seed[start:start+4*length]
    else:
        raw = np.unpackbits(payload[start//8:(start+4*length+7)//8], bitorder='big')
        bits = raw[start % 8:start % 8+4*length].tolist()
    sums = [length-2*sum(bits[a:a+length]) for a in range(0, 4*length, length)]
    assert sums == w['block_sums']
    defect = sum(sums)**2-2*sum(b*b for b in sums)
    assert defect == r['max_defect']
    assert Fraction(r['local_C_required']) == max(Fraction(0), Fraction(defect, 16*length))
    witness_checks += 1

# Independently sum complete selected shells at selected levels. Use direct
# byte population counts, not recursive block merging or unpacked signs.
table = np.array([b.bit_count() for b in range(256)], dtype=np.int64)
profile_checks = 0
for k, j in ((12, 3), (12, 4), (20, 3), (20, 8), (28, 3), (28, 12)):
    expected = next(r for r in data['group_profiles'] if (r['k'], r['j']) == (k, j))
    n, length = 1 << k, 1 << j
    energy = diverse_energy = positive = negative = 0
    for start in range(n//8, 2*n//8, 1 << 18):
        counts = table[payload[start:min(2*n//8, start+(1 << 18))]]
        b = length-2*counts.reshape(-1, length//8).sum(axis=1)
        for group in b.reshape(-1, 4).tolist():
            e = sum(v*v for v in group)
            energy += e
            if sum(v > 0 for v in group) <= 2 and sum(v < 0 for v in group) <= 2:
                diverse_energy += e
                assert sum(group)**2 <= 2*e
            h = sum(group)**2-2*e
            positive += max(h, 0)
            negative += max(-h, 0)
    assert (energy, diverse_energy, positive, negative) == tuple(expected[key] for key in
            ('E', 'diverse_energy', 'positive_defect_mass', 'negative_defect_mass'))
    profile_checks += 1

# Unweighted frequency cannot substitute for energy weight. Each constructed
# L-block sum is realizable by L signs because L and all sums are even.
unweighted_controls = []
for length in (8, 16, 32, 64, 128, 256):
    groups = [(length,)*4]+[(2, -2, 2, -2)]*(4*length-1)
    energy = sum(sum(b*b for b in u) for u in groups)
    good_energy = 16*(4*length-1)
    assert all(abs(b) <= length and (length-b) % 2 == 0 for u in groups for b in u)
    fraction = Fraction(good_energy, energy)
    assert fraction == Fraction(16*(4*length-1), 4*length*length+16*(4*length-1))
    unweighted_controls.append(dict(L=length, N=16*length*length,
                                    unweighted_fraction=str(Fraction(4*length-1, 4*length)),
                                    energy_fraction=str(fraction)))

# The neighborhood certificate independently lower-bounds every matching.
# Its intervals are relative to the k=20 shell. We only need direct counts,
# not the alternating-path construction that discovered the intervals.
certificate = data['neighborhood_certificate']
n = certificate['N']
bits = np.unpackbits(payload[n//8:2*n//8], bitorder='big')
deficiency = 0
previous_end = 0
for record in certificate['components']:
    lo, hi = record['interval']
    left, right = record['expanded_interval']
    assert left == max(0, lo-certificate['R'])
    assert right == min(n, hi+certificate['R'])
    assert previous_end <= left
    previous_end = right
    plus_inside = hi-lo-int(bits[lo:hi].sum())
    minus_available = int(bits[left:right].sum())
    assert (plus_inside, minus_available) == (record['plus_inside'], record['minus_in_expansion'])
    deficiency += plus_inside-minus_available
assert deficiency == certificate['deficiency']
signed_sum = n-2*int(bits.sum())
assert 2*deficiency-signed_sum == certificate['certified_minimum_unmatched']
queue = next(r for r in data['queue_profiles'] if r['k'] == 20 and r['R'] == certificate['R'])
assert queue['U'] == certificate['certified_minimum_unmatched']

out = dict(local_witness_checks=witness_checks,
           independently_resummed_complete_profiles=profile_checks,
           unweighted_frequency_controls=unweighted_controls,
           independently_counted_neighborhood_certificate=certificate,
           status='All checks passed. No all-scale seed bound proved.')
(HERE/'p2-cancellation-mechanism-independent.json').write_text(json.dumps(out, indent=2)+'\n')
print(json.dumps(out, indent=2))
