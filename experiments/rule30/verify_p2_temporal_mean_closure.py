"""Independent scalar replay of the temporal-mean closure certificate.

No evolution, mean, decoder, or scan implementation is imported from the
producer. The unchanged ladder is used only to calibrate the rule table.
"""
import hashlib
import itertools
import json
from pathlib import Path

from p2_coarse_energy_audit import FWD, LADDER_SHA

HERE = Path(__file__).resolve().parent
counter = 0


def cell(l, c, r, rule=30):
    global counter
    counter += 1
    return (rule >> (4*l+2*c+r))&1


def periodic_rows(word, times, rule=30):
    rows = [tuple(map(int,word))]
    n = len(word)
    for _ in range(times):
        old = rows[-1]
        rows.append(tuple(cell(old[i-1],old[i],old[(i+1)%n],rule) for i in range(n)))
    return rows


def main():
    source = HERE/'p2-temporal-mean-closure.json'
    cert = json.loads(source.read_text())
    for rule in (30,90):
        for bits in itertools.product((0,1),repeat=3):
            assert cell(*bits,rule) == FWD[rule](*bits)
    inverse = {tuple(r['mean']):r['bit'] for r in cert['decoder']['decoder']}
    observed = set()
    for row in itertools.product((0,1),repeat=5):
        av = tuple(1-row[i]-cell(*row[i-1:i+2]) for i in (1,2,3))
        assert inverse[av] == row[1]
        observed.add(av)
    assert observed == set(inverse) and len(observed) == 16

    local_counts = []
    for entry in cert['first_scale_evolution']:
        r = entry['radius']
        groups = {}
        failed = False
        for original in itertools.product((0,1),repeat=2*r+3):
            rows = [original]
            for t in range(3):
                old = rows[-1]
                rows.append(tuple(cell(*old[i-1:i+2]) for i in range(1,len(old)-1)))
            key = tuple(1-original[i+1]-rows[1][i] for i in range(2*r+1))
            want = 1-rows[2][r-1]-rows[3][r-2]
            if key in groups and groups[key] != want:
                failed = True
            else:
                groups[key] = want
        assert len(groups) == entry['distinct_mean_windows']
        assert failed == (entry['collision'] is not None)
        local_counts.append(1 << (2*r+3))

    witness = cert['witness']
    words = [rows[0] for rows in witness['rows']]
    first,following = [],[]
    for word,saved in zip(words,witness['rows']):
        rows = periodic_rows(word,8)
        assert [''.join(map(str,row)) for row in rows] == saved
        first.append(tuple(sum(rows[t][i] for t in range(4)) for i in range(14)))
        following.append(tuple(sum(rows[t][i] for t in range(4,8)) for i in range(14)))
    assert first[0] == first[1] == tuple(witness['first_four_counts'])
    assert following == list(map(tuple,witness['next_four_counts']))
    assert [row[0] for row in following] == [1,3]

    checked_rows = 0
    for entry in cert['periodic_scan']['records']:
        n = entry['spatial_period']
        groups = {}
        repeated = conflicting = 0
        first_witness = None
        for value in range(1 << n):
            word = ''.join(str((value >> i)&1) for i in range(n))
            rows = periodic_rows(word,7)
            key = tuple(sum(rows[t][i] for t in range(4)) for i in range(n))
            nxt = tuple(sum(rows[t][i] for t in range(4,8)) for i in range(n))
            if key not in groups:
                groups[key] = value,nxt
            else:
                repeated += 1
                old,oldnxt = groups[key]
                if oldnxt != nxt:
                    conflicting += 1
                    if first_witness is None:
                        first_witness = [old,value]
            checked_rows += 1
        assert (len(groups),repeated,conflicting,first_witness) == (
            entry['mean_classes'],entry['repeated_class_rows'],entry['conflicting_rows'],entry['first_witness'])

    cut_checks = 0
    for entry in cert['finite_support']['records']:
        r,extent = entry['radius'],entry['initial_extent']
        allrows = []
        for word in words:
            old = {i:int(word[i % 14]) for i in range(-extent,extent+1)}
            rows = [old]
            for t in range(8):
                old = {i:cell(old.get(i-1,0),old.get(i,0),old.get(i+1,0))
                       for i in range(-extent-t-1,extent+t+2)}
                rows.append(old)
            allrows.append(rows)
        for i in range(-r,r+1):
            assert sum(allrows[0][t].get(i,0) for t in range(4)) == sum(allrows[1][t].get(i,0) for t in range(4))
            cut_checks += 1
        assert [sum(rows[t].get(0,0) for t in range(4,8)) for rows in allrows] == [1,3]
        d = entry['rightmost_initial_difference']
        assert [sum(rows[t].get(d+3,0) for t in range(4)) for rows in allrows] == entry['full_mean_counts']

    r90 = [periodic_rows(word,4,90) for word in ('111','001')]
    assert [tuple(sum(rows[t][i] for t in range(2)) for i in range(3)) for rows in r90] == [(1,1,1)]*2
    assert [tuple(sum(rows[t][i] for t in range(2,4)) for i in range(3)) for rows in r90] == [(0,0,0),(2,2,0)]
    result = dict(status='PASS', producer_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                  frozen_ladder_sha256=LADDER_SHA, decoder_windows=32,
                  local_evolution_windows=local_counts, periodic_rows=checked_rows,
                  cut_mean_coordinates=cut_checks, direct_scalar_cell_updates=counter,
                  rule90_counterexample=True,
                  scope='Certificate verification; no Rule30 seed density statement.')
    destination = HERE/'p2-temporal-mean-closure-independent.json'
    encoded = json.dumps(result,indent=2)+'\n'
    if destination.exists():
        assert destination.read_text() == encoded
    else:
        destination.write_text(encoded)
    print(encoded,end='')


if __name__ == '__main__':
    main()
