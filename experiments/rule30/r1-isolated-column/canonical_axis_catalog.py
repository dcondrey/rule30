"""Complete padded reachable axes, up to rooted labelled-alphabet isomorphism.

This is a finite parameter catalog, not a Rule 30 census or realization
claim.  State names are assigned in breadth-first discovery order, digits
in increasing order.  The initial zero transition is required to loop.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from radix_automatic_period_bound import endpoint_pairs


def axes(states, base=2):
    flat = [0]*(states*base)

    def visit(position, largest):
        if position == len(flat):
            if largest == states-1:
                yield tuple(tuple(flat[base*q:base*q+base]) for q in range(states))
            return
        if position//base > largest:
            return
        for target in range(min(largest+2, states)):
            flat[position] = target
            yield from visit(position+1, max(largest, target))
    yield from visit(1, 0)


def canonicalize(delta):
    order = [0]
    mapping = {0: 0}
    result = []
    for q in order:
        row = []
        for target in delta[q]:
            if target not in mapping:
                mapping[target] = len(order)
                order.append(target)
            row.append(mapping[target])
        result.append(tuple(row))
    return tuple(result)


def regression():
    records = []
    for base, N in ((2, 1), (2, 2), (2, 3), (3, 1), (3, 2), (3, 3)):
        expected = {R: set(axes(R, base)) for R in range(1, N+1)}
        images = {R: set() for R in range(1, N+1)}
        count = 0
        for rest in itertools.product(range(N), repeat=base*N-1):
            flat = (0,)+rest
            delta = tuple(tuple(flat[base*q:base*q+base]) for q in range(N))
            canonical = canonicalize(delta)
            assert canonical in expected[len(canonical)]
            images[len(canonical)].add(canonical)
            count += 1
        assert images == expected
        records.append(dict(base=base, raw_states=N, labelled_padded_tables=count,
                            canonical_reachable_counts={str(R): len(images[R]) for R in images}))
    assert [sum(1 for _ in axes(N, 2)) for N in range(1, 6)] == [1, 4, 45, 816, 20225]
    return records


def build(base, maximum, clock):
    power, low = 1, 0
    while power < clock:
        power *= base
        low += 1
    assert power == clock and low >= 1
    destination = HERE/f'canonical-axis-b{base}-N{maximum}-T{clock}.jsonl.gz'
    digest = hashlib.sha256()
    counts = []
    started = time.monotonic()
    with destination.open('wb') as raw:
        with gzip.GzipFile(filename='', fileobj=raw, mode='wb', mtime=0) as output:
            for N in range(1, maximum+1):
                row = dict(states=N, axes=0, endpoint_pairs=0, maximum_product_states=0,
                           axes_without_any_aperiodic_output=0)
                for delta in axes(N, base):
                    exact = endpoint_pairs(delta)
                    folded = set()
                    for phase in range(clock):
                        prefix = phase//base
                        upper = [0]*(low-1)
                        for i in range(low-2, -1, -1):
                            prefix, upper[i] = divmod(prefix, base)
                        for entry in exact['pairs']:
                            a, b = entry['states']
                            for digit in upper:
                                a, b = delta[a][digit], delta[b][digit]
                            if a != b:
                                folded.add((phase, min(a, b), max(a, b)))
                    record = dict(states=N, delta=delta, H=exact['H'], P=exact['P'],
                                  product_states=exact['product_states'],
                                  endpoint_pairs=exact['pairs'], pre_final_pairs=sorted(folded))
                    encoded = (json.dumps(record, separators=(',', ':'))+'\n').encode()
                    digest.update(encoded)
                    output.write(encoded)
                    row['axes'] += 1
                    row['endpoint_pairs'] += len(exact['pairs'])
                    row['maximum_product_states'] = max(row['maximum_product_states'], exact['product_states'])
                    row['axes_without_any_aperiodic_output'] += not folded
                counts.append(row)
                print(json.dumps(row), flush=True)
    manifest = dict(evidence='C complete finite axis catalog; U canonicalization and period lemma',
                    base=base, maximum_states=maximum, clock=clock, counts=counts,
                    raw_sha256=digest.hexdigest(), gzip_sha256=hashlib.sha256(destination.read_bytes()).hexdigest(),
                    artifact=destination.name, seconds=time.monotonic()-started,
                    scope='Necessary and exact observation clauses after axis-first state canonicalization. No Rule 30 gate or realization claim.')
    destination.with_suffix('.manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--base', type=int, default=2)
    parser.add_argument('--states', type=int, default=5)
    parser.add_argument('--clock', type=int, default=4)
    parser.add_argument('--build', action='store_true')
    args = parser.parse_args()
    checks = regression()
    target = HERE/'canonical-axis-regression.json'
    target.write_text(json.dumps(checks, indent=2)+'\n')
    print(json.dumps(build(args.base, args.states, args.clock) if args.build else checks, indent=2))
