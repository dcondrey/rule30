"""Direct further-lifetime census for the capacity-18 two-parameter families.

Pre-registered in PREREGISTRATION-cap18-lifetime-growth.md. A lifetime is the
number of successful panel/cert33.py updates applied to an explicit full second
endpoint. The sweep evolves one shared row `prefix body^K` and scans each
member's suffix from its own end position, as capacity18_simple_family_independent.py
does, so every member k < K is exact and the run needs no joint-state closure.
"""
import argparse
import hashlib
import importlib.util
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
STEP_CAP = 96
SEED = 20260918

spec = importlib.util.spec_from_file_location('cap18_frozen', HERE/'panel/cert33.py')
oracle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oracle)


def family(index):
    fam = json.loads((HERE/f'capacity18-joint-{index:02d}.json').read_text())['family']
    return {k: fam[k] for k in ('prefix', 'body1', 'seam', 'body2', 'suffix', 'initial_tape')}


def endpoint(fam, a, b):
    return fam['prefix']+fam['body1']*a+fam['seam']+fam['body2']*b+fam['suffix']


def symbols(word):
    x = np.frombuffer(word.encode(), dtype=np.uint8)-48
    assert x.size and x.max() <= 3
    return x >> 1, x & 1


def scan(a, b):
    """cert33.direct_step without its appended symbol, as two prefix XORs."""
    t = b.copy()
    t[1:] |= a[:-1]
    v = np.bitwise_xor.accumulate(t)
    return np.bitwise_xor.accumulate(v | a), v


def sweep(prefix, body, suffix, count, cap=STEP_CAP):
    """Lifetimes of prefix body^k suffix for 0 <= k < count, and the censored k."""
    pa, pb = symbols(prefix)
    ba, bb = symbols(body)
    a = np.concatenate([pa, np.tile(ba, count)])
    b = np.concatenate([pb, np.tile(bb, count)])
    ends = len(prefix)-1+len(body)*np.arange(count)
    members = np.arange(count)
    tails = [(np.full(count, x, np.uint8), np.full(count, y, np.uint8)) for x, y in zip(*symbols(suffix))]
    previous = a[ends]
    life = np.zeros(count, np.int16)
    for _ in range(cap):
        a, b = scan(a, b)
        u, v = a[ends], b[ends]
        prior = previous
        scanned = []
        for tail_a, tail_b in tails:
            v = v ^ (prior | tail_b)
            u = u ^ (v | tail_a)
            scanned.append((u, v))
            prior = tail_a
        ok = u == v
        members, ends, v = members[ok], ends[ok], v[ok]
        life[members] += 1
        if not members.size:
            return life, members
        tails = [(x[ok], y[ok]) for x, y in scanned]+[(np.ones(members.size, np.uint8), 1 ^ v)]
        top = int(ends.max())+1
        a, b = a[:top], b[:top]
        previous = a[ends]
    return life, members


def replay(word, cap=STEP_CAP):
    """Independent lifetime and scalar tape on the explicit word via cert33.direct_step."""
    a, b = [int(x) >> 1 for x in word], [int(x) & 1 for x in word]
    tape = []
    while len(tape) < cap:
        a, b, survives, v = oracle.direct_step(a, b, 1)
        if not survives:
            return len(tape), ''.join(tape), False
        tape.append(str(v))
    return len(tape), ''.join(tape), True


def fixed_a_row(args):
    index, a, count = args
    fam = family(index)
    life, censored = sweep(fam['prefix']+fam['body1']*a+fam['seam'], fam['body2'], fam['suffix'], count)
    return a, life, censored


def rectangle(index, a_count, b_count, workers):
    life = np.zeros((a_count, b_count), np.int16)
    censored = []
    with ProcessPoolExecutor(workers) as pool:
        for a, row, cens in pool.map(fixed_a_row, [(index, a, b_count) for a in range(a_count)], chunksize=8):
            life[a] = row
            censored += [(a, int(b)) for b in cens]
    return life, censored


def dyadic_maxima(life):
    """Max lifetime and least attaining pair on every rectangle a < 2^i, b < 2^j."""
    ai, bj = life.shape[0].bit_length()-1, life.shape[1].bit_length()-1
    table = []
    for i in range(ai+1):
        for j in range(bj+1):
            sub = life[:1 << i, :1 << j]
            best = int(sub.max())
            a, b = map(int, np.argwhere(sub == best)[0])
            table.append({'a_exp': i, 'b_exp': j, 'max_ell': best, 'least_pair': [a, b]})
    return table


def checked_replay(fam, pairs, expected):
    out = []
    for (a, b), ell in zip(pairs, expected):
        got, tape, cens = replay(endpoint(fam, a, b))
        assert not cens and got == ell, (a, b, got, ell)
        out.append({'a': a, 'b': b, 'ell': got, 'further_tape': tape})
    return out


def controls(workers):
    report = {}
    life12, cens = rectangle(12, 64, 64, workers)
    assert not cens and int(life12.max()) == 0
    report['index12'] = {'rectangle': [64, 64], 'max_ell': 0}

    life27, cens = rectangle(27, 1 << 11, 1 << 4, workers)
    assert not cens and int(life27.max()) == 15, int(life27.max())
    a, b = map(int, np.argwhere(life27 == 15)[0])
    report['index27'] = {'rectangle': [1 << 11, 1 << 4], 'max_ell': 15,
                         'least_pair': [a, b], 'replay': checked_replay(family(27), [(a, b)], [15])}

    fam5 = family(5)
    life5, cens = sweep(fam5['prefix'], fam5['body1'], fam5['seam']+fam5['suffix'], 1 << 20)
    assert not cens.size and int(life5.max()) == 22, int(life5.max())
    a5 = int(np.argmax(life5 == 22))
    small, cens = rectangle(5, 64, 64, workers)
    assert not cens
    s = np.add.outer(np.arange(64), np.arange(64))
    assert np.array_equal(small, life5[s]), 'index 5 is not a function of a+b on this evaluator'
    report['index5'] = {'b': 0, 'a_count': 1 << 20, 'max_ell': 22, 'least_a': a5,
                        'a_plus_b_rectangle': [64, 64],
                        'replay': checked_replay(fam5, [(a5, 0)], [22])}

    for index in (5, 15, 27):
        fam = family(index)
        cert = json.loads((HERE/f'capacity18-joint-{index:02d}.json').read_text())
        witnesses = []
        for trial in cert['trials']:
            ev = trial.get('evaluation') or {}
            for key in ('max_success_witness', 'max_repeat_witness'):
                w = ev.get(key)
                if not w:
                    continue
                got, tape, _ = replay(endpoint(fam, w['a'], w['b']), cap=len(w['further_tape']))
                assert got == w['further_successes'] and tape == w['further_tape'], (index, w, tape)
                witnesses.append({'depth': trial['depth'], 'kind': key, 'a': w['a'], 'b': w['b'],
                                  'further_tape': w['further_tape']})
        report[f'index{index}_joint_witness_replay'] = witnesses
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--a-exp', type=int, default=11)
    parser.add_argument('--b-exp', type=int, default=16)
    parser.add_argument('--workers', type=int, default=8)
    parser.add_argument('--output', default=str(HERE/'cap18-lifetime-census.json'))
    args = parser.parse_args()
    started = time.monotonic()

    report = {'schema': 'rule30.cap18-lifetime-census.v1', 'step_cap': STEP_CAP,
              'preregistration': 'PREREGISTRATION-cap18-lifetime-growth.md'}
    report['controls'] = controls(args.workers)
    report['controls_seconds'] = time.monotonic()-started

    fam = family(15)
    life, censored = rectangle(15, 1 << args.a_exp, 1 << args.b_exp, args.workers)
    table = dyadic_maxima(life)
    values, counts = np.unique(life, return_counts=True)
    top = int(life.max())
    deepest = [list(map(int, p)) for p in np.argwhere(life == top)[:64]]

    holders = sorted({tuple(r['least_pair']) for r in table})
    rng = np.random.default_rng(SEED)
    sample = [(int(a), int(b)) for a, b in zip(rng.integers(0, life.shape[0], 200), rng.integers(0, life.shape[1], 200))]
    pairs = holders+sample
    report['index15'] = {
        'family': fam, 'a_count': life.shape[0], 'b_count': life.shape[1],
        'dyadic_maxima': table,
        'histogram': {int(v): int(c) for v, c in zip(values, counts)},
        'max_ell': top, 'deepest_pairs_first_64': deepest,
        'censored_at_step_cap': censored,
        'replay': checked_replay(fam, pairs, [int(life[a, b]) for a, b in pairs]),
    }
    report['source_sha256'] = {p.relative_to(HERE).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                               for p in (Path(__file__).resolve(), HERE/'panel/cert33.py')}
    report['seconds'] = time.monotonic()-started
    Path(args.output).write_text(json.dumps(report, indent=1)+'\n')
    print(json.dumps({'max_ell': top, 'censored': len(censored), 'seconds': report['seconds'],
                      'dyadic_max_by_i_plus_j': {str(s): max(r['max_ell'] for r in table if r['a_exp']+r['b_exp'] == s)
                                                 for s in range(args.a_exp+args.b_exp+1)}}, indent=1))


if __name__ == '__main__':
    main()
