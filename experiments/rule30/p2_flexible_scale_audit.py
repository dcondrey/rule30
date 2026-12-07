"""Audit every dyadic scale, retaining late cancellation and exact scope.

Reads the existing center-bit payload; never generates or downloads a large
Rule 30 diagram. All measured seed conclusions are finite.
"""
from __future__ import annotations

from fractions import Fraction
import hashlib
import itertools
import json
import math
from pathlib import Path

import numpy as np

from p2_cross_science_explore import SOURCE

HERE = Path(__file__).resolve().parent
CHUNK = 1 << 18


def levels(z):
    blocks = list(map(int, z))
    energies, diverse = [], []
    while True:
        energies.append(sum(x*x for x in blocks))
        if len(blocks) >= 4:
            mass = 0
            for a in range(0, len(blocks), 4):
                group = blocks[a:a+4]
                if sum(x > 0 for x in group) <= 2 and sum(x < 0 for x in group) <= 2:
                    mass += sum(x*x for x in group)
            diverse.append(mass)
        if len(blocks) == 1:
            return energies, diverse
        blocks = [blocks[a]+blocks[a+1] for a in range(0, len(blocks), 2)]


def sign_diversity_products(energies, diverse):
    """Best product using nonoverlapping two-merge windows, with free skips."""
    products, selected = [Fraction(1)], [[]]
    for cutoff in range(1, len(energies)):
        product, choice = products[-1], selected[-1]
        if cutoff >= 2:
            start = cutoff-2
            theta = Fraction(diverse[start], energies[start]) if energies[start] else Fraction(0)
            candidate = products[start]*(1-theta/2)
            if candidate < product:
                product, choice = candidate, selected[start]+[start]
        products.append(product)
        selected.append(choice)
    return products, selected


def certificate(energies, diverse, maximum):
    k = len(energies)-1
    n = 1 << k
    products, selected = sign_diversity_products(energies, diverse)
    rows = []
    scores = []
    for j, energy in enumerate(energies):
        length = 1 << j
        normalized = Fraction(energy, n*length)
        score = normalized+Fraction(length*length, n*n)
        scores.append(score)
        assert normalized <= products[j]
        assert max(0, maximum-(length-1))**2 <= (n//length)*energy
        rows.append(dict(j=j, L=length, blocks=n//length,
                         normalized_energy=str(normalized),
                         flexible_score=str(score),
                         boundary_fraction=str(Fraction(length-1, n)),
                         energy_prefix_bound=math.sqrt(normalized)+(length-1)/n,
                         diversity_product=str(products[j]),
                         diversity_prefix_bound=math.sqrt(products[j])+(length-1)/n,
                         chosen_diversity_starts=selected[j],
                         log_energy_loss=None if not energy else -math.log(float(normalized))))
    best = min(rows, key=lambda r: r['energy_prefix_bound'])
    old = min(rows[:k//2+1], key=lambda r: r['energy_prefix_bound'])
    sd = min(rows, key=lambda r: r['diversity_prefix_bound'])
    score_index = min(range(len(scores)), key=scores.__getitem__)
    score = scores[score_index]
    assert Fraction(maximum*maximum, n*n) <= 2*score
    assert score <= Fraction(5*maximum, n)
    return dict(k=k, N=n, M=maximum, actual_prefix_fraction=str(Fraction(maximum, n)),
                best_all_scale=best, best_old_sqrt_scale=old,
                best_diversity=sd, exact_flexible_score=str(score),
                exact_score_cutoff=score_index, levels=rows)


def calibrate():
    cases = 0
    for n in (1, 2, 4, 8):
        for z in itertools.product((-1, 1), repeat=n):
            energy, diverse = levels(z)
            prefix = maximum = 0
            for sign in z:
                prefix += sign
                maximum = max(maximum, abs(prefix))
            certificate(energy, diverse, maximum)
            for j, mass in enumerate(diverse):
                assert 2*(4*energy[j]-energy[j+2]) >= 4*mass
            cases += 1
    return dict(exhaustive_sign_words=cases, lengths=[1, 2, 4, 8])


def add_diverse(blocks, output, start_level=0):
    j = start_level
    while len(blocks) >= 4:
        groups = blocks.reshape(-1, 4)
        mask = ((groups > 0).sum(axis=1) <= 2) & ((groups < 0).sum(axis=1) <= 2)
        output[j] += int((groups[mask]*groups[mask]).sum())
        blocks = blocks[::2]+blocks[1::2]
        j += 1


def seed_profiles(shells):
    payload = np.memmap(SOURCE, dtype=np.uint8, mode='r')[239:239+125_000_000]
    previous = json.loads((HERE/'p2-cancellation-mechanism.json').read_text())
    old = {(r['k'], r['j']): r for r in previous['group_profiles']}
    output = []
    reused_checks = 0
    for source in shells:
        k, n = source['k'], source['N']
        chunk = min(CHUNK, n)
        depth = chunk.bit_length()-1
        diverse = [0]*max(0, k-1)
        # Half-chunk sums let the final two-merge profile cross chunk boundaries.
        half_sums = []
        prefix = maximum = 0
        for start in range(n, 2*n, chunk):
            if n < 8:
                bits = np.unpackbits(payload[:2], bitorder='big')[start:start+chunk]
            else:
                bits = np.unpackbits(payload[start//8:(start+chunk)//8], bitorder='big')
            z = 1-2*bits.astype(np.int64)
            path = np.cumsum(z)+prefix
            prefix = int(path[-1])
            maximum = max(maximum, int(np.abs(path).max()))
            add_diverse(z, diverse)
            half_sums.extend((int(z[:chunk//2].sum()), int(z[chunk//2:].sum())))
        if n > chunk:
            add_diverse(np.asarray(half_sums, dtype=np.int64), diverse, depth-1)
        assert prefix == source['signed_sum'] and maximum == source['M']
        energy = source['E']
        for j, value in enumerate(diverse):
            assert 0 <= value <= energy[j]
            assert 2*(4*energy[j]-energy[j+2]) >= 4*value
            if (k, j) in old:
                assert value == old[k, j]['diverse_energy']
                reused_checks += 1
        row = certificate(energy, diverse, maximum)
        row['diversity_levels'] = [dict(j=j, E=energy[j], diverse_energy=value,
                                        theta=str(Fraction(value, energy[j])) if energy[j] else '0',
                                        exact_two_merge_survival=str(Fraction(energy[j+2], 4*energy[j]))
                                        if energy[j] else '0') for j, value in enumerate(diverse)]
        output.append(row)
        if k % 4 == 0:
            print(f'All scales through shell k={k} checked.', flush=True)
    return output, reused_checks


def slow_controls():
    output = []
    for k in (8, 12, 16):
        n, h = 1 << k, 1 << (3*k//4)
        for almost in (False, True):
            cycle = [1]*h+[-1]*(h-(2 if almost else 0))+([1]*2 if almost else [])
            z = cycle*(n//(2*h))
            energy, diverse = levels(z)
            prefix = maximum = 0
            for sign in z:
                prefix += sign
                maximum = max(maximum, abs(prefix))
            row = certificate(energy, diverse, maximum)
            row.update(kind='late_nearly_balanced_runs' if almost else 'late_balanced_runs', H=h,
                       signed_sum=prefix,
                       diversity_energy=diverse,
                       full_diversity_product=str(sign_diversity_products(energy, diverse)[0][-1]))
            if not almost:
                assert all(energy[j] == n*(1 << j) for j in range(k//2+1))
            if almost:
                assert energy[h.bit_length()] == (n//(2*h))*16
                assert Fraction(row['full_diversity_product']) == Fraction(h-1, 2*h)
                assert maximum == h+2*n//h-4
            output.append(row)
    return output


def direct_top_witnesses(shells):
    """Independent byte-population counts, without recursive merging."""
    payload = np.memmap(SOURCE, dtype=np.uint8, mode='r')[239:239+125_000_000]
    counts = np.asarray([i.bit_count() for i in range(256)], dtype=np.int64)
    output = []
    for k, j in ((8, 5), (28, 25), (28, 26)):
        n, length = 1 << k, 1 << j
        blocks = [length-2*int(counts[payload[start//8:(start+length)//8]].sum())
                  for start in range(n, 2*n, length)]
        energy, diverse = levels(blocks)
        expected = shells[k-1]
        assert energy == expected['E'][j:]
        output.append(dict(k=k, j=j, block_sums=blocks, E=energy[0],
                           diverse_energy=diverse[0],
                           exact_two_merge_survival=str(Fraction(energy[2], 4*energy[0]))))
    return output


def main():
    source_path = HERE/'p2-cross-science-explore.json'
    source_bytes = source_path.read_bytes()
    prior = json.loads(source_bytes)
    controls = calibrate()
    seed, reused = seed_profiles(prior['shells'])
    result = dict(scope='Universal flexible-scale certificates and finite seed diagnostics; P2 remains open.',
                  source_profile_sha256=hashlib.sha256(source_bytes).hexdigest(),
                  source_payload=prior['source'], controls=controls,
                  old_diversity_profiles_rechecked=reused,
                  full_diversity_profiles=sum(len(r['diversity_levels']) for r in seed),
                  seed=seed, artificial_controls=slow_controls(),
                  independently_counted_top_witnesses=direct_top_witnesses(prior['shells']))
    destination = HERE/'p2-flexible-scale-audit.json'
    destination.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(dict(artifact=str(destination),
                         all_diversity_profiles=result['full_diversity_profiles'],
                         old_profiles_rechecked=reused,
                         selected_seed_results=[dict(k=r['k'], M=r['M'],
                             old_j=r['best_old_sqrt_scale']['j'],
                             old_bound=r['best_old_sqrt_scale']['energy_prefix_bound'],
                             all_j=r['best_all_scale']['j'],
                             all_bound=r['best_all_scale']['energy_prefix_bound'],
                             diversity_bound=r['best_diversity']['diversity_prefix_bound'])
                             for r in seed if r['k'] in (8, 12, 16, 20, 24, 28)]), indent=2))


if __name__ == '__main__':
    main()
