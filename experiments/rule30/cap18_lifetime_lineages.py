"""Exploratory follow-ups to the pre-registered index-15 lifetime census.

Not pre-registered. Applies the unchanged protocol of cap18_lifetime_census.py to
the other three open capacity-18 seams, and follows fixed-a lineages of every open
seam to b < 2^24. Every rectangle record holder is replayed through panel/cert33.py.
The deepest pair of each fixed-a lineage is replayed separately (--replay-deepest),
because a word of about 3e7 symbols takes minutes in the frozen scalar oracle.
"""
import argparse
import hashlib
import json
import time
from pathlib import Path

import numpy as np

import cap18_lifetime_census as census

HERE = Path(__file__).resolve().parent
LINEAGES = ((15, 0), (15, 30), (15, 1534), (8, 753), (23, 533), (34, 20))


def seam_rectangle(index, a_exp, b_exp, workers):
    fam = census.family(index)
    life, censored = census.rectangle(index, 1 << a_exp, 1 << b_exp, workers)
    table = census.dyadic_maxima(life)
    values, counts = np.unique(life, return_counts=True)
    holders = sorted({tuple(r['least_pair']) for r in table})
    by_sum = {s: max(r['max_ell'] for r in table if r['a_exp']+r['b_exp'] == s) for s in range(a_exp+b_exp+1)}
    return {'family': fam, 'a_count': 1 << a_exp, 'b_count': 1 << b_exp,
            'max_ell': int(life.max()), 'censored_at_step_cap': censored,
            'dyadic_max_by_i_plus_j': by_sum, 'dyadic_maxima': table,
            'histogram': {int(v): int(c) for v, c in zip(values, counts)},
            'replay': census.checked_replay(fam, holders, [int(life[a, b]) for a, b in holders])}


def lineage(index, a, b_exp):
    fam = census.family(index)
    life, censored = census.sweep(fam['prefix']+fam['body1']*a+fam['seam'], fam['body2'], fam['suffix'], 1 << b_exp)
    top = int(life.max())
    order = np.argsort(-life, kind='stable')[:16]
    return {'index': index, 'a': a, 'b_count': 1 << b_exp, 'max_ell': top, 'censored_at_step_cap': censored.tolist(),
            'count_ell_at_least': [int((life >= n).sum()) for n in range(top+2)],
            'deepest': [{'b': int(b), 'ell': int(life[b]), 'b_binary': format(int(b), f'0{b_exp}b')} for b in order]}


def repeats(tape):
    return sum(x == y for x, y in zip(tape, tape[1:]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers', type=int, default=8)
    parser.add_argument('--b-exp-lineage', type=int, default=24)
    parser.add_argument('--replay-deepest', action='store_true')
    parser.add_argument('--output', default=str(HERE/'cap18-lifetime-lineages.json'))
    args = parser.parse_args()
    started = time.monotonic()
    out = Path(args.output)
    report = json.loads(out.read_text()) if args.replay_deepest else {
        'schema': 'rule30.cap18-lifetime-lineages.v1', 'step_cap': census.STEP_CAP,
        'preregistered_companion': 'cap18-lifetime-census.json', 'preregistered': False}

    if not args.replay_deepest:
        report['open_seams'] = {str(i): seam_rectangle(i, 11, 16, args.workers) for i in (8, 23, 34)}
        report['lineages'] = [lineage(i, a, args.b_exp_lineage) for i, a in LINEAGES]
    else:
        report['deepest_independent_replays'] = []
        for line in report['lineages']:
            fam = census.family(line['index'])
            a, b, ell = line['a'], line['deepest'][0]['b'], line['deepest'][0]['ell']
            got, tape, cens = census.replay(census.endpoint(fam, a, b))
            assert not cens and got == ell, (line['index'], a, b, got, ell)
            total = fam['initial_tape']+tape
            report['deepest_independent_replays'].append({
                'index': line['index'], 'a': a, 'b': b, 'ell': got, 'N': len(total), 'further_tape': tape,
                'total_repeats_D': repeats(total), 'word_length': len(census.endpoint(fam, a, b)),
                'engine': 'panel/cert33.py direct_step on the explicit word'})
    report['source_sha256'] = {p.relative_to(HERE).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                               for p in (Path(__file__).resolve(), HERE/'cap18_lifetime_census.py',
                                         HERE/'panel/cert33.py')}
    report.setdefault('seconds', {})['replay' if args.replay_deepest else 'sweeps'] = time.monotonic()-started
    out.write_text(json.dumps(report, indent=1)+'\n')
    summary = {k: v['max_ell'] for k, v in report.get('open_seams', {}).items()}
    print(json.dumps({'open_seam_max_ell': summary,
                      'open_seam_growth': {k: v['dyadic_max_by_i_plus_j'] for k, v in report.get('open_seams', {}).items()},
                      'lineages': {f"{r['index']}:{r['a']}": r['max_ell'] for r in report.get('lineages', [])},
                      'deepest_replays': [(r['index'], r['a'], r['b'], r['N'], r['total_repeats_D'])
                                          for r in report.get('deepest_independent_replays', [])]}, indent=1))


if __name__ == '__main__':
    main()
