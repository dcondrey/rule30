"""Calibrate the audit's symbolic pairing and scale-restriction results."""
import itertools
import json
from pathlib import Path

from p2_cross_science_explore import pair_word, level_arrays

HERE = Path(__file__).resolve().parent


def rank_check(z):
    prefix = [0]
    for sign in z:
        prefix.append(prefix[-1]+sign)
    maximum = max(map(abs, prefix))
    plus = [i+1 for i, sign in enumerate(z) if sign > 0]
    minus = [i+1 for i, sign in enumerate(z) if sign < 0]
    for rank, (p, m) in enumerate(zip(plus, minus), 1):
        assert p == 2*rank-prefix[p]
        assert m == 2*rank+prefix[m]
        assert abs(p-m) <= 2*maximum-1
    _, unmatched = pair_word(z, 2*maximum-1)
    assert len(unmatched) == abs(prefix[-1])
    assert maximum <= len(unmatched)+2*maximum-1 <= 3*maximum-1


def main():
    words = 0
    for n in range(1, 13):
        for z in itertools.product((-1, 1), repeat=n):
            rank_check(z)
            words += 1
    for maximum in range(1, 33):
        z = [1]*maximum+[-1, 1]*(maximum-1)+[-1]*maximum
        _, high = pair_word(z, 2*maximum-1)
        _, low = pair_word(z, 2*maximum-2)
        assert not high and len(low) == 2
    scales = []
    for k in (8, 12, 16):
        n, h, radius = 1 << k, 1 << (3*k//4), 1 << (k//2)
        z = ([1]*h+[-1]*h)*(n//(2*h))
        e, d = level_arrays(z)
        assert sum(z) == 0
        assert all(e[j] == n*(1 << j) for j in range(k//2+1))
        assert all(d[j] == 0 for j in range(k//2))
        pairs, unmatched = pair_word(z, radius)
        bound = n-2*radius*(n//h-1)
        assert h >= 2*radius and len(unmatched) == bound
        scales.append(dict(k=k, N=n, run_length=h, R=radius,
                           pairs=len(pairs), U=len(unmatched), M=h))
    result = dict(scope='Universal controls, not Rule 30 seed estimates.',
                  exhaustive_rank_words=words, sharp_radius_cases=32,
                  slow_cancellation_controls=scales, status='All passed.')
    (HERE/'p2-research-audit.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
