"""Test concrete mechanisms for P2: weighted sign diversity and queue loss.

All seed results are finite. The report gives proofs of the universal claims.
"""
from collections import deque
from bisect import bisect_left, bisect_right
from fractions import Fraction
from functools import lru_cache
import itertools
import json
from pathlib import Path

import numpy as np

from p2_cross_science_explore import SOURCE, pair_word

HERE = Path(__file__).resolve().parent


def sorted_matching(z, radius):
    plus = [i for i, v in enumerate(z) if v > 0]
    minus = [i for i, v in enumerate(z) if v < 0]
    i = j = matched = 0
    while i < len(plus) and j < len(minus):
        if plus[i] < minus[j]-radius:
            i += 1
        elif minus[j] < plus[i]-radius:
            j += 1
        else:
            matched += 1
            i += 1
            j += 1
    return matched


def brute_matching(z, radius):
    @lru_cache(None)
    def solve(mask):
        if not mask:
            return 0
        first = (mask & -mask).bit_length()-1
        rest = mask ^ (1 << first)
        best = solve(rest)
        for second in range(first+1, min(len(z), first+radius+1)):
            if rest & (1 << second) and z[first] == -z[second]:
                best = max(best, 1+solve(rest ^ (1 << second)))
        return best
    return solve((1 << len(z))-1)


def queue_observation(z, radius):
    queue = deque()
    signed_queue = signed_expired = maximum_expired = 0
    plus_expired = minus_expired = 0
    prefix = maximum = 0
    for t, sign in enumerate(z):
        expired = 0
        while queue and t-queue[0] > radius:
            index = queue.popleft()
            expired += z[index]
            plus_expired += int(z[index] > 0)
            minus_expired += int(z[index] < 0)
        old_queue = signed_queue
        if queue and z[queue[0]] != sign:
            queue.popleft()
        else:
            queue.append(t)
        signed_queue = old_queue + sign-expired
        signed_expired += expired
        prefix += sign
        maximum = max(maximum, abs(prefix))
        maximum_expired = max(maximum_expired, abs(signed_expired))
        assert prefix == signed_queue+signed_expired
        assert abs(signed_queue) == len(queue) <= radius+1
    u = plus_expired+minus_expired+len(queue)
    assert abs(maximum-maximum_expired) <= radius+1
    return dict(R=radius, U=u, expired_plus=plus_expired,
                expired_minus=minus_expired, final_queue=len(queue),
                final_signed_queue=signed_queue, signed_expiration_sum=signed_expired,
                maximum_signed_expiration_prefix=maximum_expired, M=maximum)


def calibration():
    cases = 0
    for n in range(1, 11):
        for z in itertools.product((-1, 1), repeat=n):
            for r in sorted({0, 1, n//2, n}):
                pairs, unmatched = pair_word(z, r)
                assert len(pairs) == sorted_matching(z, r) == brute_matching(z, r)
                q = queue_observation(z, r)
                assert q['U'] == len(unmatched)
                cases += 1
    diversity = 0
    for u in itertools.product(range(-3, 4), repeat=4):
        e = sum(v*v for v in u)
        diverse = sum(v > 0 for v in u) <= 2 and sum(v < 0 for v in u) <= 2
        if diverse:
            assert sum(u)**2 <= 2*e
            diversity += 1
    return dict(exhaustive_matching_and_queue_cases=cases, sign_diversity_vectors=diversity)


def group_profiles(payload):
    profiles = []
    for k in range(4, 29):
        n = 1 << k
        top_j = k//2-2
        records = [dict(k=k, j=j, N=n, L=1 << j, E=0, diverse_energy=0,
                        positive_defect_mass=0, negative_defect_mass=0,
                        positive_groups=0, total_groups=n//(4 << j), max_defect=None,
                        max_witness=None) for j in range(top_j+1)]
        for start in range(n, 2*n, 1 << 18):
            end = min(2*n, start+(1 << 18))
            u = 1-2*np.unpackbits(payload[start//8:end//8], bitorder='big').astype(np.int64)
            for j, row in enumerate(records):
                groups = u.reshape(-1, 4)
                energy = (groups*groups).sum(axis=1)
                sums = groups.sum(axis=1)
                defect = sums*sums-2*energy
                diverse = ((groups > 0).sum(axis=1) <= 2) & ((groups < 0).sum(axis=1) <= 2)
                row['E'] += int(energy.sum())
                row['diverse_energy'] += int(energy[diverse].sum())
                row['positive_defect_mass'] += int(defect[defect > 0].sum())
                row['negative_defect_mass'] += int(-defect[defect < 0].sum())
                row['positive_groups'] += int((defect > 0).sum())
                index = int(defect.argmax())
                value = int(defect[index])
                if row['max_defect'] is None or value > row['max_defect']:
                    row['max_defect'] = value
                    row['max_witness'] = dict(start=start+index*(4 << j),
                                              block_sums=groups[index].tolist())
                u = u[::2]+u[1::2]
        for row in records:
            row['diverse_energy_fraction'] = str(Fraction(row['diverse_energy'], row['E']))
            row['sufficient_loss_fraction'] = str(Fraction(row['diverse_energy'], 2*row['E']))
            row['local_C_required'] = str(max(Fraction(0), Fraction(row['max_defect'], 16*row['L'])))
            assert row['positive_defect_mass'] <= row['negative_defect_mass']
        profiles.extend(records)
        if k % 4 == 0:
            print(f'Four-block profiles k={k} done.', flush=True)
    return profiles


def queue_profiles(payload):
    bits = np.unpackbits(payload[:(1 << 21)//8], bitorder='big')
    rows = []
    for k in (12, 16, 18, 20):
        n = 1 << k
        z = (1-2*bits[n:2*n].astype(np.int64)).tolist()
        for radius in sorted({8, 32, 128, 512, 1 << (k//2)}):
            result = queue_observation(z, radius)
            assert n-result['U'] == 2*sorted_matching(z, radius)
            result.update(k=k, N=n)
            rows.append(result)
    return rows


def neighborhood_certificate(z, radius):
    """Certify optimality by counting neighbors of a concrete positive subset.

    Alternating reachability finds the subset. A successor array visits each
    negative position once, avoiding a dense graph of all distance-R edges.
    """
    plus = [t for t, v in enumerate(z) if v > 0]
    minus = [t for t, v in enumerate(z) if v < 0]
    mp, mm = [-1]*len(plus), [-1]*len(minus)
    i = j = matched = 0
    while i < len(plus) and j < len(minus):
        if plus[i] < minus[j]-radius:
            i += 1
        elif minus[j] < plus[i]-radius:
            j += 1
        else:
            mp[i], mm[j] = j, i
            i += 1
            j += 1
            matched += 1
    reached = {i for i, partner in enumerate(mp) if partner < 0}
    todo = deque(reached)
    successor = list(range(len(minus)+1))

    def find(j):
        while successor[j] != j:
            successor[j] = successor[successor[j]]
            j = successor[j]
        return j

    neighbor_count = 0
    while todo:
        i = todo.popleft()
        j = find(bisect_left(minus, plus[i]-radius))
        stop = bisect_right(minus, plus[i]+radius)
        while j < stop:
            neighbor_count += 1
            assert mm[j] >= 0, 'An augmenting path contradicts claimed optimality.'
            if mm[j] not in reached:
                reached.add(mm[j])
                todo.append(mm[j])
            successor[j] = find(j+1)
            j = successor[j]
    selected = sorted(plus[i] for i in reached)
    components = []
    for t in selected:
        if not components or t-components[-1][1] > 2*radius+1:
            components.append([t, t])
        else:
            components[-1][1] = t
    records = []
    for lo, hi in components:
        left, right = max(0, lo-radius), min(len(z), hi+radius+1)
        p_count = bisect_right(plus, hi)-bisect_left(plus, lo)
        m_count = bisect_left(minus, right)-bisect_left(minus, left)
        records.append(dict(interval=[lo, hi+1], expanded_interval=[left, right],
                            plus_inside=p_count, minus_in_expansion=m_count,
                            excess=p_count-m_count))
    assert sum(r['plus_inside'] for r in records) == len(reached)
    assert sum(r['minus_in_expansion'] for r in records) == neighbor_count
    deficiency = len(reached)-neighbor_count
    assert deficiency == len(plus)-matched
    assert len(z)-2*matched == 2*deficiency-sum(z)
    return dict(R=radius, N=len(z), signed_sum=sum(z), deficiency=deficiency,
                certified_minimum_unmatched=len(z)-2*matched, components=records)


def main():
    controls = calibration()
    payload = np.memmap(SOURCE, dtype=np.uint8, mode='r')[239:239+125_000_000]
    groups = group_profiles(payload)
    prior = json.loads((HERE/'p2-cross-science-explore.json').read_text())
    for r in groups:
        e = prior['shells'][r['k']-1]['E']
        assert r['E'] == e[r['j']]
        assert r['positive_defect_mass']-r['negative_defect_mass'] == e[r['j']+2]-2*e[r['j']]
    result = dict(scope='Finite seed diagnostics and universal certificates; P2 remains open.',
                  controls=controls, group_profiles=groups, queue_profiles=queue_profiles(payload))
    n = 1 << 20
    z = (1-2*np.unpackbits(payload[n//8:2*n//8], bitorder='big').astype(np.int64)).tolist()
    result['neighborhood_certificate'] = neighborhood_certificate(z, 1024)
    out = HERE/'p2-cancellation-mechanism.json'
    out.write_text(json.dumps(result, indent=2)+'\n')
    print(f'Wrote {out}', flush=True)


if __name__ == '__main__':
    main()
