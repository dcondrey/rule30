"""All recurrent K-prefix cycles by triangular one-bit extension.

Diagnostic only. Every completed width is exact; no finite width is used
to assert the nonexistence of a finite-support recurrent infinite row.
Coordinates increase with integer bit positions. Bits -2,-1 are zero,
and bit 0 is fixed to one. K(a)_i = f(a_(i-2),a_(i-1),a_i).
"""
from __future__ import annotations
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
CONTROL = HERE.parent / 'ladder-rung2/controls.py'
sys.path.insert(0, str(CONTROL.parent))
from controls import rule90_control


def local(rule, a, b, c):
    return (rule >> (4*a + 2*b + c)) & 1


def bit_update(rule, row, coordinate, bit):
    a = (row >> (coordinate-2)) & 1 if coordinate >= 2 else 0
    b = (row >> (coordinate-1)) & 1
    return local(rule, a, b, bit)


def classify(rule, cycle, coordinate):
    image0, image1 = 0, 1
    for row in cycle:
        image0 = bit_update(rule, row, coordinate, image0)
        image1 = bit_update(rule, row, coordinate, image1)
    if image0 == image1:
        return 'constant', image0
    return ('identity', None) if image0 == 0 else ('negation', None)


def child_cycle(rule, parent, coordinate, initial_bit, repetitions):
    bit, result = initial_bit, []
    for _ in range(repetitions):
        for row in parent:
            result.append(row | (bit << coordinate))
            bit = bit_update(rule, row, coordinate, bit)
    assert bit == initial_bit
    return result


def statistics(cycles, width):
    periods = Counter(map(len, cycles))
    common_one = (1 << width)-1
    any_one = 0
    minimum_bits = width+1
    minimum_weight = width+1
    witness = None
    for cycle_number, cycle in enumerate(cycles):
        for phase, row in enumerate(cycle):
            common_one &= row
            any_one |= row
            bits, weight = row.bit_length(), row.bit_count()
            if bits < minimum_bits:
                minimum_bits = bits
                witness = dict(row_hex=hex(row), row_bits_lsb_first=''.join(str((row>>j)&1) for j in range(width)),
                               cycle_number=cycle_number, phase=phase, period=len(cycle))
            minimum_weight = min(minimum_weight, weight)
    return dict(width=width, cycle_count=len(cycles),
                total_cycle_vertices=sum(len(c) for c in cycles),
                period_histogram=dict(sorted(periods.items())),
                minimum_bit_length=minimum_bits, minimum_ones=minimum_weight,
                minimum_bit_length_witness=witness,
                permanent_one_coordinates=[j for j in range(width) if (common_one>>j)&1],
                permanent_zero_coordinates=[j for j in range(width) if not ((any_one>>j)&1)])


def enumerate_rule(rule, max_width, vertex_cap):
    started = time.monotonic()
    cycles = [[1]]
    records = [statistics(cycles, 1)]
    records[0]['extension'] = None
    stopped = dict(reason='maximum_width', width=max_width)
    for coordinate in range(1, max_width):
        plans = [classify(rule, cycle, coordinate) for cycle in cycles]
        kinds = Counter(kind for kind, value in plans)
        constant_values = Counter(value for kind, value in plans if kind == 'constant')
        next_periods = Counter()
        for cycle, (kind, value) in zip(cycles, plans):
            if kind == 'identity':
                next_periods[len(cycle)] += 2
            elif kind == 'negation':
                next_periods[2*len(cycle)] += 1
            else:
                next_periods[len(cycle)] += 1
        planned_vertices = sum(period*count for period, count in next_periods.items())
        extension = dict(coordinate=coordinate, parent_cycles=len(cycles),
                         map_counts={key: kinds[key] for key in ('constant', 'identity', 'negation')},
                         constant_image_counts=dict(sorted(constant_values.items())),
                         resulting_cycle_count=sum(next_periods.values()),
                         resulting_vertices=planned_vertices,
                         resulting_period_histogram=dict(sorted(next_periods.items())))
        if planned_vertices > vertex_cap:
            stopped = dict(reason='vertex_cap_before_materialization',
                           attempted_width=coordinate+1, exact_extension_counts=extension)
            break
        children = []
        for cycle, (kind, value) in zip(cycles, plans):
            if kind == 'identity':
                children.extend(child_cycle(rule, cycle, coordinate, b, 1) for b in (0, 1))
            elif kind == 'negation':
                children.append(child_cycle(rule, cycle, coordinate, 0, 2))
            else:
                children.append(child_cycle(rule, cycle, coordinate, value, 1))
        cycles = children
        row = statistics(cycles, coordinate+1)
        row['extension'] = extension
        assert row['total_cycle_vertices'] == planned_vertices
        if rule == 90:
            assert planned_vertices == 1 << coordinate
            assert row['minimum_bit_length'] == 1
        records.append(row)
        print(json.dumps(dict(rule=rule, width=coordinate+1,
                              cycles=len(cycles), vertices=planned_vertices,
                              minimum_bit_length=row['minimum_bit_length'],
                              permanent_ones=row['permanent_one_coordinates'])), flush=True)

    # All final states are retained, so any witness phase or cycle can be replayed.
    cycle_path = HERE / f'recurrent-prefix-rule{rule}-final-cycles.json.gz'
    archive = json.dumps(dict(rule=rule, width=records[-1]['width'],
                              cycles=[[hex(row) for row in c] for c in cycles])).encode()
    cycle_path.write_bytes(gzip.compress(archive, mtime=0))
    return dict(rule=rule, evidence='M/C: exact completed finite prefix enumerations, not an all-depth exclusion',
                left_boundary=[0, 0], bit0=1, max_width=max_width, vertex_cap=vertex_cap,
                completed_width=records[-1]['width'], records=records, stopped=stopped,
                identity_coordinates=[r['width']-1 for r in records[1:] if r['extension']['map_counts']['identity']],
                doubling_coordinates=[r['width']-1 for r in records[1:] if r['extension']['map_counts']['negation']],
                final_cycles_file=cycle_path.name,
                final_cycles_sha256=hashlib.sha256(cycle_path.read_bytes()).hexdigest(),
                elapsed_seconds=time.monotonic()-started)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--max-width', type=int, default=200)
    parser.add_argument('--vertex-cap', type=int, default=1_000_000)
    parser.add_argument('--rules', type=int, nargs='+', default=[30, 90])
    args = parser.parse_args()
    for rule in args.rules:
        assert rule in (30, 90)
        result = enumerate_rule(rule, args.max_width, args.vertex_cap)
        control = rule90_control(6)
        assert all(row['L90_bijective'] and row['torus_ok'] for row in control)
        result['unchanged_rule90_control'] = control
        result['controls_sha256'] = hashlib.sha256(CONTROL.read_bytes()).hexdigest()
        (HERE / f'recurrent-prefix-rule{rule}.json').write_text(json.dumps(result, indent=2)+'\n')
        print(json.dumps(dict(rule=rule, complete=result['completed_width'], stopped=result['stopped'])), flush=True)


if __name__ == '__main__':
    main()
