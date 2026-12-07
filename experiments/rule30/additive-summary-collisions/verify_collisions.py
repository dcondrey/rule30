from __future__ import annotations

import copy
from fractions import Fraction
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def forward(row, rule=30):
    if not row:
        return set()
    lo = min(row)
    bits = sum(1 << (i - lo) for i in row)
    if rule == 30:
        image = (bits << 2) ^ ((bits << 1) | bits)
    elif rule == 150:
        image = (bits << 2) ^ (bits << 1) ^ bits
    else:
        raise ValueError(rule)
    return {lo - 1 + j for j in range(image.bit_length()) if image >> j & 1}


def value(row, obs):
    total = 0
    for phase, offsets, coefficient in obs['terms']:
        first = offsets[0]
        for occupied in row:
            anchor = occupied - first
            if anchor % obs['period'] == phase % obs['period']:
                total += coefficient * all(anchor + s in row for s in offsets)
    return total % obs['modulus'] if obs['modulus'] else total


def check_case(case):
    rows = [set(r) for r in case['seeds']]
    assert all(r for r in rows)
    assert [[min(r), max(r)] for r in rows] == [case['common_endpoints']] * 2
    obs = case['observables']
    before = [[value(r, o) for o in obs] for r in rows]
    after = [[value(forward(r), o) for o in obs] for r in rows]
    assert before == case['initial'] and before[0] == before[1]
    assert after == case['following'] and after[0] != after[1]
    if 'history' in case:
        h = case['history']
        observed = [[], []]
        for t in range(h['start'] + h['length'] + 1):
            for i in range(2):
                observed[i].append(value(rows[i], h['base']))
                rows[i] = forward(rows[i])
        a, b = h['start'], h['start'] + h['length']
        assert observed[0][a:b] == observed[1][a:b]
        assert observed[0][b] != observed[1][b]
        assert [observed[i][a:b] for i in range(2)] == before
        assert [observed[i][a+1:b+1] for i in range(2)] == after
        return observed
    return None


def main():
    path = HERE / 'collisions.json'
    saved = json.loads(path.read_text())
    for source in saved['inputs']:
        assert hashlib.sha256((ROOT / source['path']).read_bytes()).hexdigest() == source['sha256']
    histories = {name: check_case(case) for name, case in saved['cases'].items()}
    family = saved['temporal_family']
    words = set()
    for example in family['words']:
        row = set().union(*(set(pair[b]) for pair, b in zip(family['slots'], example['choices'])))
        word = []
        for _ in range(family['horizon'] + 1):
            word.append(value(row, family['observable']))
            row = forward(row)
        assert word == example['word']
        words.add(tuple(word))
    assert len(words) == 2 ** (family['horizon'] + 1)

    parity = saved['cases']['population_parity']
    rows = [set(r) for r in parity['seeds']]
    e = parity['observables'][0]
    rule150 = [value(forward(r, 150), e) for r in rows]
    assert rule150[0] == rule150[1]
    assert all(value(r, saved['controls']['coboundary']) == 0 for r in rows)
    place_values = [sum((Fraction(2) ** i for i in r), Fraction(0)) for r in rows]
    assert place_values[0] != place_values[1]
    assert all(bool(r) and bool(forward(r)) for r in rows)
    corrupted = copy.deepcopy(parity)
    corrupted['following'][0][0] ^= 1
    rejected = False
    try:
        check_case(corrupted)
    except AssertionError:
        rejected = True
    assert rejected

    files = [HERE / 'RESULTS.md', HERE / 'SCOPE.md', path, Path(__file__),
             HERE / 'build_collisions.py',
             HERE.parent / 'additive-width-growth' / 'RESULTS.md',
             HERE.parent / 'additive-width-growth' / 'construct_witness.py']
    receipt = dict(status='verified', collision_cases=len(saved['cases']),
                   temporal_words=len(words), temporal_horizon=family['horizon'],
                   histories={k:v for k,v in histories.items() if v is not None},
                   controls=dict(rule150_equal_successors=rule150,
                                 coboundary_zero=True,
                                 nonperiodic_weights_distinguish=True,
                                 nonempty_predicate_preserved=True,
                                 corrupted_successor_rejected=rejected),
                   scope='Independent finite construction controls; unbounded claims are written proofs.',
                   inputs=[dict(path=str(p.relative_to(ROOT)),
                                sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in files])
    (HERE / 'verification.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({k:v for k,v in receipt.items() if k != 'inputs'}, indent=2))


if __name__ == '__main__':
    main()
