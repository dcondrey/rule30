"""Independent checks of the cross-science exploration's main witnesses."""
from fractions import Fraction
import itertools
import json
from math import isqrt
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
data = json.loads((HERE/'p2-cross-science-explore.json').read_text())
source = HERE.parent.parent / data['source']['path']
raw = np.memmap(source, dtype=np.uint8, mode='r')[239:239+125_000_000]
popcounts = np.array([i.bit_count() for i in range(256)], dtype=np.int64)

# Direct block population counts, without bit unpacking or recursive merging.
energy_checks = 0
for k in (20, 24, 28):
    n = 1 << k
    energies = [0]*(k+1)
    chunk_bits = 1 << 18
    chunks = []
    for start in range(n//8, 2*n//8, chunk_bits//8):
        counts = popcounts[raw[start:start+chunk_bits//8]]
        for j in range(3, 19):
            ones = counts.reshape(-1, (1 << j)//8).sum(axis=1)
            b = (1 << j)-2*ones
            energies[j] += int(np.dot(b, b))
        chunks.append(chunk_bits-2*int(counts.sum()))
    for j in range(19, k+1):
        width = 1 << (j-18)
        energies[j] = sum(sum(chunks[a:a+width])**2 for a in range(0, len(chunks), width))
    expected = data['shells'][k-1]['E']
    assert energies[3:] == expected[3:]
    energy_checks += k-2

# Check seed-return witnesses using a fixed physical origin, independently of
# the expanding-coordinate generation used in the exploration.
horizon = data['biological']['horizon']
offset = horizon+32
row = 1 << offset
windows = {}
prefix = [0]
radii = sorted({r['radius'] for r in data['biological']['records']})
for t in range(horizon+1):
    windows[t] = {r: (row >> (offset-r)) & ((1 << (2*r+1))-1) for r in radii}
    if t < horizon:
        prefix.append(prefix[-1]+1-2*((row >> offset)&1))
    row = (row << 1) ^ (row | (row >> 1))
returns = 0
for record in data['biological']['records']:
    w = record['witness']
    if w is None:
        continue
    s, t = w['start'], w['end']
    assert record['onset'] <= s < t <= horizon
    assert windows[s][record['radius']] == windows[t][record['radius']] == w['window_code']
    assert s % record['period'] == t % record['period'] == w['time_phase']
    assert prefix[t]-prefix[s] == w['signed_sum']
    assert Fraction(abs(w['signed_sum']), t-s) == Fraction(record['residual_supnorm_lower_bound'])
    returns += 1

# The multi-merge loss is exactly squared distance from groupwise constants.
projection_checks = 0
for u in itertools.product((-2, -1, 0, 1, 2), repeat=4):
    mean = Fraction(sum(u), 4)
    distance = sum((x-mean)**2 for x in u)
    energy = sum(x*x for x in u)
    pairwise = sum((u[a]-u[b])**2 for a in range(4) for b in range(a+1, 4))
    assert distance == energy-Fraction(sum(u)**2, 4) == Fraction(pairwise, 4)
    projection_checks += 1

# Exact Rule 30 periodic control: temporal density 2/3 at coordinate zero.
cycle = ('100111110000', '111100001001', '000010011111')
for t, word in enumerate(cycle):
    future = ''.join(str(int(word[(i-1)%12]) ^ (int(word[i]) | int(word[(i+1)%12])))
                     for i in range(12))
    assert future == cycle[(t+1)%3]
assert [int(w[0]) for w in cycle] == [1, 1, 0]
for length in range(1, 101):
    counts = [sum(int(cycle[(t+a)%3][0]) for t in range(length)) for a in range(3)]
    mean = Fraction(sum(counts), 3)
    variance = sum((c-mean)**2 for c in counts)/3
    assert variance == (0 if length % 3 == 0 else Fraction(2, 9))

# Controls for the pairing certificate: no cancellation in constant words;
# perfect radius-one pairing in alternating even words.
from p2_cross_science_explore import pair_word
for n in (2, 4, 16, 256):
    pairs, unmatched = pair_word([1]*n, n)
    assert not pairs and len(unmatched) == n
    pairs, unmatched = pair_word([1, -1]*(n//2), 1)
    assert len(pairs) == n//2 and not unmatched

# Finite calibration of the symbolic balanced sequence with long zero-loss
# stretches. The all-k proof is in the report; these are not seed words.
from p2_cross_science_explore import level_arrays
square_wave_checks = 0
for k in range(4, 17):
    n, m = 1 << k, isqrt(k)
    z = np.tile(np.repeat(np.array([1, -1], dtype=np.int64), 1 << m), n >> (m+1))
    e, d = level_arrays(z)
    assert int(z.sum()) == 0
    assert int(np.abs(np.cumsum(z)).max()) == 1 << m
    assert all(e[j] == n*(1 << j) for j in range(m+1))
    assert d[:m] == [0]*m and e[m+1] == 0
    square_wave_checks += 1

# The within-block matching bound is the energy bound in another form.
aligned_matching_checks = 0
for z in itertools.product((-1, 1), repeat=8):
    for length in (1, 2, 4, 8):
        blocks = [sum(z[a:a+length]) for a in range(0, 8, length)]
        unmatched = sum(map(abs, blocks))
        energy = sum(b*b for b in blocks)
        maximum = max(abs(sum(z[:t])) for t in range(9))
        assert unmatched*unmatched <= (8//length)*energy
        assert maximum <= unmatched+length-1
        aligned_matching_checks += 1

result = dict(direct_population_count_energy_checks=energy_checks,
              independently_replayed_seed_return_witnesses=returns,
              projection_checks=projection_checks,
              periodic_rule30_gates=36,
              periodic_number_variance_lengths=100,
              pairing_control_cases=8,
              square_wave_shell_checks=square_wave_checks,
              aligned_matching_energy_checks=aligned_matching_checks,
              status='All passed; no asymptotic seed claim.')
(HERE/'p2-cross-science-independent.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(result, indent=2))
