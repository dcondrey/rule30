"""Exact temporal-mean closure checks for the P2 energy attempt.

All positive symbolic statements and the uniform nonclosure proof are in
RESULTS-p2-temporal-mean-nonclosure.md. Periodic test rows are never called
lone-seed rows. The period-14 witness proves nonclosure by itself.
"""
from __future__ import annotations

import itertools
import json
from pathlib import Path

from p2_coarse_energy_audit import FWD, LADDER_SHA, unchanged_rule90_control

HERE = Path(__file__).resolve().parent


def shrink(row, rule=30):
    return tuple(FWD[rule](*row[i:i+3]) for i in range(len(row)-2))


def pair_mean(row, rule=30):
    following = shrink(row, rule)
    return tuple(1-row[i+1]-following[i] for i in range(len(following)))


def decode(a, b, c):
    if a == 1:
        return 0
    if a == -1:
        return 1
    if b == -1:
        return 0
    return int((b == 0 and c != -1) or (b == 1 and c == -1))


def decoder_check():
    triples = {}
    for row in itertools.product((0, 1), repeat=5):
        mean = pair_mean(row)
        assert decode(*mean) == row[1]
        triples[mean] = row[1]
    # A one-sided two-entry observation really is insufficient.
    one = (1, 0, 0, 0)
    two = (1, 1, 0, 1)
    assert pair_mean(one) == pair_mean(two) == (0, 1)
    assert one[1] != two[1]
    return dict(binary_windows=32, admissible_mean_triples=len(triples),
                decoder=[dict(mean=list(a), bit=b) for a,b in sorted(triples.items())],
                two_entry_collision=[list(one), list(two)])


def next_pair_mean(row):
    index = len(row)//2
    r1 = shrink(row)
    r2 = shrink(r1)
    r3 = shrink(r2)
    return 1-r2[index-2]-r3[index-3]


def first_scale_local_evolution():
    records = []
    for radius in (2, 3, 4):
        groups = {}
        examples = {}
        collision = None
        count = 0
        for row in itertools.product((0, 1), repeat=2*radius+3):
            mean = pair_mean(row)
            target = next_pair_mean(row)
            if mean in groups and groups[mean] != target and collision is None:
                collision = dict(mean=list(mean), rows=[list(examples[mean]), list(row)],
                                 next_values=[groups[mean], target])
            if mean not in groups:
                groups[mean], examples[mean] = target, row
            count += 1
        records.append(dict(radius=radius, complete_binary_windows=count,
                            distinct_mean_windows=len(groups), collision=collision))
    assert records[-1]['collision'] is None
    return records


def ring_step(v, n, rule=30):
    mask = (1 << n)-1
    left = ((v << 1) | (v >> (n-1))) & mask
    right = (v >> 1) | ((v & 1) << (n-1))
    return left ^ ((v | right) if rule == 30 else right)


def ring_counts(v, n, duration, rule=30):
    counts = [0]*n
    for _ in range(duration):
        for x in range(n):
            counts[x] += (v >> x)&1
        v = ring_step(v, n, rule)
    return tuple(counts), v


def scalar_ring_rows(v, n, duration, rule=30):
    row = tuple((v >> x)&1 for x in range(n))
    rows = [row]
    packed = v
    for _ in range(duration):
        row = tuple(FWD[rule](row[(x-1)%n], row[x], row[(x+1)%n]) for x in range(n))
        packed = ring_step(packed, n, rule)
        assert row == tuple((packed >> x)&1 for x in range(n))
        rows.append(row)
    return rows


def periodic_counterexample():
    n = 14
    values = (1614, 2067)
    diagrams = [scalar_ring_rows(v, n, 8) for v in values]
    first = [tuple(sum(rows[t][x] for t in range(4)) for x in range(n)) for rows in diagrams]
    following = [tuple(sum(rows[t][x] for t in range(4,8)) for x in range(n)) for rows in diagrams]
    assert first[0] == first[1]
    assert (following[0][0], following[1][0]) == (1, 3)
    assert (first[0][0]+following[0][0], first[1][0]+following[1][0]) == (3, 5)
    for rows in diagrams:
        for p in (1, 2, 7):
            assert any(rows[0][x] != rows[0][(x+p)%n] for x in range(n))
    return dict(evidence='U+C', domain='explicit spatially periodic Rule30 diagrams, NOT lone seed',
                period=n, row_integers=list(values),
                rows=[[''.join(map(str,row)) for row in rows] for rows in diagrams],
                first_four_counts=list(first[0]), next_four_counts=list(map(list,following)),
                eight_counts_at_zero=[3,5], frozen_gate_checks=2*n*8)


def period_minimality():
    records = []
    for n in range(1,15):
        groups = {}
        collisions = conflicts = 0
        witness = None
        for v in range(1 << n):
            key, after = ring_counts(v,n,4)
            if key not in groups:
                groups[key] = (v,after)
                continue
            collisions += 1
            old,oldafter = groups[key]
            following,_ = ring_counts(after,n,4)
            oldfollowing,_ = ring_counts(oldafter,n,4)
            if following != oldfollowing:
                conflicts += 1
                if witness is None:
                    witness = [old,v]
        assert bool(conflicts) == (n == 14)
        records.append(dict(spatial_period=n, rows=1 << n, mean_classes=len(groups),
                            repeated_class_rows=collisions, conflicting_rows=conflicts,
                            first_witness=witness))
    return dict(evidence='C', domain='complete finite periodic scan; minimality only among periodic widths',
                total_rows=sum(item['rows'] for item in records), records=records)


def finite_cut(v, radius):
    extent = max(radius+3,7)
    row = {x: (v >> (x % 14))&1 for x in range(-extent,extent+1)}
    rows = [row]
    for t in range(8):
        row = {x: FWD[30](row.get(x-1,0),row.get(x,0),row.get(x+1,0))
               for x in range(-extent-t-1,extent+t+2)}
        rows.append(row)
    return rows


def finite_support_calibration():
    records = []
    for radius in (0,1,2,3,4,7,14,31,64):
        rows = [finite_cut(v,radius) for v in (1614,2067)]
        observed = [tuple(sum(rr[t].get(x,0) for t in range(4))
                          for x in range(-radius,radius+1)) for rr in rows]
        following = [sum(rr[t].get(0,0) for t in range(4,8)) for rr in rows]
        assert observed[0] == observed[1]
        assert following == [1,3]
        # The rightmost difference gives an explicitly visible disagreement
        # in the FULL averaged rows, consistent with injectivity on finite rows.
        d = max(x for x in rows[0][0] if rows[0][0][x] != rows[1][0][x])
        front_counts = [sum(rr[t].get(d+3,0) for t in range(4)) for rr in rows]
        assert abs(front_counts[0]-front_counts[1]) == 1
        records.append(dict(radius=radius, initial_extent=max(radius+3,7),
                            compared_mean_coordinates=2*radius+1, next_four_counts=following,
                            rightmost_initial_difference=d,
                            distinguished_full_mean_coordinate=d+3, full_mean_counts=front_counts))
    return dict(evidence='C', domain='explicit finite-support configurations, NOT lone seed', records=records)


def rule90_failure_of_decoder():
    # Three-cell rows 111 and 001 both have zero signed two-step mean.
    one, two = 7,4  # x=0,1,2 order: 111 and 001.
    first = [ring_counts(v,3,2,90) for v in (one,two)]
    assert first[0][0] == first[1][0] == (1,1,1)
    following = [ring_counts(after,3,2,90)[0] for _,after in first]
    assert following == [(0,0,0),(2,2,0)]
    for v in (one,two):
        scalar_ring_rows(v,3,4,90)
    return dict(evidence='U+C', initial_words=['111','001'], first_pair_counts=[1,1,1],
                next_pair_counts=list(map(list,following)),
                statement='Rule30 pair-mean injectivity fails for Rule90; no density inference is made.')


def main():
    result = dict(scope='P2 unresolved. No seed-specific asymptotic bound or ladder rung proved.',
                  frozen_ladder_sha256=LADDER_SHA,
                  decoder=decoder_check(), first_scale_evolution=first_scale_local_evolution(),
                  witness=periodic_counterexample(), periodic_scan=period_minimality(),
                  finite_support=finite_support_calibration(), rule90=rule90_failure_of_decoder(),
                  unchanged_rule90_controls=unchanged_rule90_control())
    destination = HERE/'p2-temporal-mean-closure.json'
    encoded = json.dumps(result,indent=2)+'\n'
    if destination.exists():
        assert destination.read_text() == encoded
    else:
        destination.write_text(encoded)
    print(json.dumps(dict(artifact=str(destination), decoder=result['decoder'],
                          first_scale_evolution=result['first_scale_evolution'],
                          scan=result['periodic_scan'], finite_support=result['finite_support'],
                          rule90=result['rule90']), indent=2))


if __name__ == '__main__':
    main()
