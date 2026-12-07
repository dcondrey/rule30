"""Five P2 transfer probes. Exact finite diagnostics, not asymptotic proofs.

Run: uv run python experiments/rule30/p2_cross_science_explore.py
Uses the existing WDR payload; does not download or modify it.
"""
from __future__ import annotations

from collections import deque
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np

from center_column import center_column

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "attack-series/frontier_attack/a20_deep_simulation/ref/wdr_billion.bin"
MAX_K = 28
CHUNK = 1 << 18


def level_arrays(z):
    b = np.asarray(z, dtype=np.int64)
    e, d = [], []
    while True:
        e.append(int(np.dot(b, b)))
        if len(b) == 1:
            return e, d
        diff = b[::2] - b[1::2]
        d.append(int(np.dot(diff, diff)))
        b = b[::2] + b[1::2]


def shell_record(payload, k):
    n = 1 << k
    e, d = [0] * (k+1), [0] * k
    sums = []
    prefix = maximum = 0
    chunk_size = min(CHUNK, n)
    depth = chunk_size.bit_length()-1
    for a in range(n, 2*n, chunk_size):
        if n < 8:
            bits = np.unpackbits(payload[:2], bitorder="big")[a:a+chunk_size]
        else:
            bits = np.unpackbits(payload[a//8:(a+chunk_size)//8], bitorder="big")
        z = 1-2*bits.astype(np.int64)
        path = np.cumsum(z) + prefix
        maximum = max(maximum, int(np.abs(path).max()))
        prefix = int(path[-1])
        ce, cd = level_arrays(z)
        for j, value in enumerate(ce):
            e[j] += value
        for j, value in enumerate(cd):
            d[j] += value
        sums.append(int(z.sum()))
    if len(sums) > 1:
        top_e, top_d = level_arrays(sums)
        assert top_e[0] == e[depth]
        e[depth:] = top_e
        d[depth:] = top_d
    assert e[0] == n and e[-1] == prefix*prefix
    assert all(e[j+1] == 2*e[j]-d[j] for j in range(k))
    assert all(0 <= d[j] <= 2*e[j] for j in range(k))
    return dict(k=k, N=n, E=e, D=d, signed_sum=prefix, M=maximum)


def contractions(records):
    results = []
    for ell in (1, 2, 4):
        for eta in (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)):
            worst = Fraction(0)
            witness = None
            active, total = 0, 0
            for row in records:
                k, n, e = row['k'], row['N'], row['E']
                for j in range(k//2-ell+1):
                    loss = Fraction(e[j])-Fraction(e[j+ell], 1 << ell)
                    required = (eta*e[j]-loss)/n
                    if required > worst:
                        worst = required
                        witness = dict(k=k, j=j)
                    total += 1
                    # Fixed C=1: where is a positive lower bound demanded?
                    active += int(eta*e[j] > n)
            results.append(dict(ell=ell, eta=str(eta), minimum_C_on_finite_domain=str(worst),
                                witness=witness, tested_pairs=total,
                                positive_rhs_pairs_at_C_1=active))
    losses = []
    for row in records:
        k, e, d = row['k'], row['E'], row['D']
        ratios = [(Fraction(d[j], 2*e[j]), j) for j in range(k//2) if e[j]]
        run = longest = 0
        for j in range(k//2):
            run = run+1 if e[j] and 2*d[j] < e[j] else 0
            longest = max(longest, run)
        losses.append(dict(k=k, minimum_delta=str(min(ratios)[0]) if ratios else None,
                           minimum_at_j=min(ratios)[1] if ratios else None,
                           longest_run_delta_below_quarter=longest,
                           maximum_E_over_N_before_cutoff=str(Fraction(max(e[:k//2+1]), row['N']))))
    return dict(constant_grid=results, coherent_scale_diagnostics=losses)


def seed_local_returns(horizon=8192):
    # Independent expanding coordinates; explicit padding for t<radius.
    radii = (0, 1, 2, 3, 4, 6, 8, 10, 12)
    windows = {r: [] for r in radii}
    centers = []
    row = 1
    for t in range(horizon+1):
        centers.append((row >> t) & 1)
        for r in radii:
            shifted = row >> (t-r) if t >= r else row << (r-t)
            windows[r].append(shifted & ((1 << (2*r+1))-1))
        row = (row << 2) ^ ((row << 1) | row)
    assert bytes(centers[:-1]) == center_column(horizon)
    # Independently scalar-check every short row window and each chosen radius.
    cells = {0}
    for t in range(65):
        for r in radii:
            assert windows[r][t] == sum(1 << (i+r) for i in range(-r, r+1) if i in cells)
        cells = {i for i in range(-t-1, t+2)
                 if ((i-1 in cells) ^ ((i in cells) or (i+1 in cells)))}
    prefix = [0]
    for c in centers[:-1]:
        prefix.append(prefix[-1]+1-2*c)
    records = []
    for onset in (0, 4096):
        for r in radii:
            for period in (1, 2, 4, 8):
                last = {}
                best = Fraction(0)
                witness = None
                for t in range(onset, horizon+1):
                    key = (windows[r][t], t % period)
                    if key in last:
                        s = last[key]
                        ratio = Fraction(abs(prefix[t]-prefix[s]), t-s)
                        if ratio > best:
                            best = ratio
                            witness = dict(start=s, end=t, signed_sum=prefix[t]-prefix[s],
                                           window_code=key[0], time_phase=key[1])
                    last[key] = t
                records.append(dict(onset=onset, radius=r, period=period,
                                    residual_supnorm_lower_bound=str(best), witness=witness))
    return dict(horizon=horizon, scalar_rows_checked=65, records=records)


def pair_word(z, radius):
    queue = deque()
    pairs, unmatched = [], []
    for t, value in enumerate(z):
        while queue and t-queue[0] > radius:
            unmatched.append(queue.popleft())
        if queue and z[queue[0]] != value:
            pairs.append((queue.popleft(), t))
        else:
            queue.append(t)
    unmatched.extend(queue)
    return pairs, unmatched


def verify_matching(z, radius):
    pairs, unmatched = pair_word(z, radius)
    indices = list(unmatched)
    for a, b in pairs:
        assert a < b and b-a <= radius and z[a] == -z[b]
        indices.extend((a, b))
    assert sorted(indices) == list(range(len(z)))
    maximum = max(abs(sum(z[:t])) for t in range(len(z)+1))
    assert maximum <= len(unmatched)+radius


def calibrate():
    count = 0
    for n in range(1, 10):
        for word in itertools.product((-1, 1), repeat=n):
            for radius in (0, 1, n//2, n):
                verify_matching(word, radius)
                count += 1
            if n in (1, 2, 4, 8):
                e, d = level_arrays(word)
                assert all(e[j+1] == 2*e[j]-d[j] for j in range(len(d)))
                for j in range(len(e)):
                    length = 1 << j
                    assert e[j] == sum(sum(word[a:a+length])**2 for a in range(0, n, length))
    return dict(pairing_checks=count, all_sign_words_lengths=list(range(1, 10)))


def pairing_records(payload):
    bits = np.unpackbits(payload[:(1 << 19)//8], bitorder="big")
    rows = []
    for k in range(4, 19):
        n = 1 << k
        z = (1-2*bits[n:2*n].astype(np.int64)).tolist()
        for multiplier in (1, 4):
            radius = multiplier*(1 << (k//2))
            pairs, unmatched = pair_word(z, radius)
            prefix = np.cumsum(z)
            maximum = int(np.abs(prefix).max())
            assert maximum <= len(unmatched)+radius
            assert len(unmatched)+2*len(pairs) == n
            assert all(z[a] == -z[b] and b-a <= radius for a, b in pairs)
            rows.append(dict(k=k, R=radius, U=len(unmatched), M=maximum,
                             bound=len(unmatched)+radius, multiplier=multiplier))
    return rows


def window_variances(payload, k=20):
    n = 1 << k
    z = 1-2*np.unpackbits(payload[n//8:2*n//8], bitorder="big").astype(np.int64)
    prefix = np.concatenate((np.zeros(1, dtype=np.int64), np.cumsum(z)))
    records = []
    for length in (16, 64, 256, 1024, 4096):
        b = prefix[length:]-prefix[:-length]
        count, total, squares = len(b), int(b.sum()), int(np.dot(b, b))
        raw = Fraction(squares, count*length)
        centered = raw-Fraction(total*total, count*count*length)
        assert centered >= 0
        records.append(dict(L=length, windows=count, sum_of_window_sums=total,
                            sum_of_squared_window_sums=squares,
                            raw_signed_second_moment_over_L=str(raw),
                            centered_signed_variance_over_L=str(centered),
                            centered_number_variance_over_L=str(centered/4)))
    return dict(k=k, N=n, records=records)


def main():
    calibration = calibrate()
    blob = np.memmap(SOURCE, dtype=np.uint8, mode='r')
    assert len(blob) == 125_000_345
    reference = np.frombuffer(center_column(8192), dtype=np.uint8)
    candidates = []
    for offset in range(700):
        for order in ('big', 'little'):
            if np.array_equal(np.unpackbits(blob[offset:offset+8], bitorder=order), reference[:64]):
                candidates.append((offset, order))
    assert candidates == [(239, 'big')]
    payload = blob[239:239+125_000_000]
    assert np.array_equal(np.unpackbits(payload[:1024], bitorder='big'), reference)
    print('Alignment, independent seed prefix, and universal checks passed.', flush=True)
    records = []
    for k in range(1, MAX_K+1):
        records.append(shell_record(payload, k))
        if k % 4 == 0:
            print(f'Completed shell k={k}.', flush=True)
    old = json.loads((HERE/'p2-ordered-energy-audit.json').read_text())
    for a, b in zip(records, old['seed']['records']):
        assert all(a[key] == b[key] for key in ('k', 'N', 'E', 'D', 'M'))
    result = dict(scope='Finite exploration only. P2 remains open.',
                  source=dict(path=str(SOURCE.relative_to(HERE.parent.parent)),
                              sha256=hashlib.sha256(blob).hexdigest(),
                              alignment=candidates, independent_prefix_bits=8192,
                              exclusive_time_limit=1 << (MAX_K+1),
                              independently_recomputed_full_dataset=False),
                  calibration=calibration, shells=records,
                  kinetic_and_fluid=contractions(records),
                  biological=seed_local_returns(),
                  quantum_pairing=pairing_records(payload),
                  materials=window_variances(payload))
    output = HERE/'p2-cross-science-explore.json'
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(f'Wrote {output}', flush=True)


if __name__ == '__main__':
    main()
