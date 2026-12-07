"""Frozen-row check with separate lifetime and repeat attaining residues.

The older verify_family also checks every row, but finally assumes its two
extrema are simultaneously attained. That assumption is unnecessary here.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import time

import numpy as np

HERE = Path(__file__).resolve().parent


def verify_separate_extrema(primary_path):
    started = time.monotonic()
    primary_path = Path(primary_path)
    cert = json.loads(primary_path.read_text())
    assert cert['uniform_family_mortality_proved']
    for name, digest in cert['sources'].items():
        assert hashlib.sha256((HERE/name).read_bytes()).hexdigest() == digest
    rows = cert['rows']
    assert [r['depth'] for r in rows] == list(range(1, len(rows)+1))
    period = max(r['period_or_steps'] for r in rows)
    spec = importlib.util.spec_from_file_location('cap18_frozen', HERE/'panel/cert33.py')
    oracle = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(oracle)
    prefix = tuple(map(int, cert['prefix']))
    body = tuple(map(int, cert['body']))
    word = prefix+body*(2*period)
    aa, bb = [x>>1 for x in word], [x&1 for x in word]
    del word
    positions = len(prefix)-1+len(body)*np.arange(period)
    previous = np.asarray(aa, dtype=np.uint8)[positions].copy()
    suffix = [(np.full(period, x>>1, dtype=np.uint8), np.full(period, x&1, dtype=np.uint8))
              for x in map(int, cert['suffix'])]
    initial = cert['initial_scalar_tape']
    assert initial and len(initial)+len(rows) <= 63
    alive = np.ones(period, dtype=bool)
    tapes = np.full(period, int(initial, 2), dtype=np.uint64)
    repeat_counts = np.full(period, sum(a == b for a, b in zip(initial, initial[1:])), dtype=np.uint16)
    last = np.full(period, int(initial[-1]), dtype=np.uint8)
    max_repeats = int(repeat_counts[0])
    d_witness = {'k': 0, 'tape': initial}
    n_witness = dict(d_witness)
    checks = []
    for row in rows:
        n, p = row['depth'], row['period_or_steps']
        assert row['closed'] and period % p == 0
        aa, bb, _, _ = oracle.direct_step(aa, bb, 1)
        aa.pop(); bb.pop()
        a, b = np.asarray(aa, dtype=np.uint8), np.asarray(bb, dtype=np.uint8)
        ends = len(prefix)-1+len(body)*np.arange(2*p+1)
        assert np.array_equal(a[ends[:p+1]], a[ends[p:2*p+1]])
        assert np.array_equal(b[ends[:p+1]], b[ends[p:2*p+1]])
        u, v = a[positions].copy(), b[positions].copy()
        prior = previous
        next_suffix = []
        for tail_a, tail_b in suffix:
            v = v ^ (prior | tail_b)
            u = u ^ (v | tail_a)
            next_suffix.append((u, v))
            prior = tail_a
        alive &= u == v
        repeat_counts += v == last
        tapes = (tapes << 1) | v.astype(np.uint64)
        last = v
        expected = np.zeros(period, dtype=bool)
        for key, tail in row['accepted_residues'].items():
            k = int(key)
            expected[k::p] = True
            assert np.all(v[k::p] == int(tail[-1]))
            assert np.all(tapes[k::p] == int(initial+tail, 2))
        assert np.array_equal(alive, expected)
        if alive.any():
            alive_indices = np.flatnonzero(alive)
            nk = int(alive_indices[0])
            n_witness = {'k': nk, 'tape': format(int(tapes[nk]), f'0{len(initial)+n}b')}
            dk = int(alive_indices[np.argmax(repeat_counts[alive])])
            d = int(repeat_counts[dk])
            if d > max_repeats:
                max_repeats = d
                d_witness = {'k': dk, 'tape': format(int(tapes[dk]), f'0{len(initial)+n}b')}
        suffix = next_suffix+[(np.ones(period, dtype=np.uint8), 1^v)]
        previous = a[positions].copy()
        checks.append({'depth': n, 'period': p, 'surviving_global_residues': int(alive.sum()),
                       'two_complete_bulk_periods_verified': True, 'all_guards_verified': True})
    assert not alive.any()
    assert max_repeats == cert['max_original_repeats']
    assert len(n_witness['tape']) == cert['max_original_successful_updates']
    assert sum(a == b for a, b in zip(d_witness['tape'], d_witness['tape'][1:])) == max_repeats
    return {'uniform_family_mortality_verified': True,
            'max_original_successful_updates': cert['max_original_successful_updates'],
            'max_original_repeats': max_repeats, 'N_attainment': n_witness,
            'D_attainment': d_witness, 'global_spatial_period': period, 'rows': checks,
            'independent_engine': 'Frozen panel/cert33.py full rows, explicit suffix birth, every chronological guard.',
            'source_sha256': {p.relative_to(HERE).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                              for p in (Path(__file__), HERE/'panel/cert33.py', primary_path)},
            'seconds': time.monotonic()-started}
