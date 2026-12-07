from __future__ import annotations

import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'additive-width-growth' / 'construct_witness.py'
spec = importlib.util.spec_from_file_location('retained_width_witness', SOURCE)
retained = importlib.util.module_from_spec(spec)
spec.loader.exec_module(retained)


def observable(terms, period=1, modulus=0):
    return dict(terms=terms, period=period, modulus=modulus)


def value(row, obs):
    return retained.energy(row, obs['terms'], obs['period'], obs['modulus'])


def width(obs):
    canonical = retained.canonical(obs['terms'], obs['period'], obs['modulus'])
    return max((max(s) + 1 for _, s in canonical), default=0)


def pullback(obs, steps):
    terms = []
    for (phase, offsets), coefficient in retained.canonical(
            obs['terms'], obs['period'], obs['modulus']).items():
        size = max(offsets) + 2 * steps + 1
        table = []
        for mask in range(1 << size):
            row = {i - steps for i in range(size) if mask >> i & 1}
            for _ in range(steps):
                row = retained.forward(row)
            table.append(int(all(i in row for i in offsets)))
        for bit in range(size):
            for mask in range(1 << size):
                if mask >> bit & 1:
                    table[mask] -= table[mask ^ (1 << bit)]
        for mask, c in enumerate(table):
            if c:
                assert mask
                terms.append((phase, tuple(i - steps for i in range(size)
                                           if mask >> i & 1), coefficient * c))
    canonical = retained.canonical(terms, obs['period'], obs['modulus'])
    return observable([(p, s, c) for (p, s), c in canonical.items()],
                      obs['period'], obs['modulus'])


def collision(observables):
    period = observables[0]['period']
    assert all(o['period'] == period for o in observables)
    selected = max(observables, key=width)
    certificate = retained.witness(selected['terms'], period, selected['modulus'])
    assert not certificate['trivial_after_spatial_cancellation']
    rows = [set(c['input']) for c in certificate['cases']]
    occupied = set().union(*rows)
    lo, hi = min(occupied), max(occupied)
    interaction = width(selected) + 2
    minimum_shift = hi - lo + interaction
    shift = ((minimum_shift + period - 1) // period) * period
    y = rows[3] | {i + shift for i in rows[0]}
    z = rows[2] | {i + shift for i in rows[1]}
    padding = {lo - interaction, hi + shift + interaction}
    y |= padding
    z |= padding
    initial = [[value(r, o) for o in observables] for r in (y, z)]
    following = [[value(retained.forward(r), o) for o in observables] for r in (y, z)]
    assert initial[0] == initial[1]
    assert following[0] != following[1]
    return dict(observables=observables, seeds=[sorted(y), sorted(z)],
                initial=initial, following=following, shift=shift,
                common_endpoints=[min(y), max(y)],
                selected_width=width(selected), branch=certificate['branch'])


def main():
    mass = observable([(0, (0,), 1)])
    parity = observable([(0, (0,), 1)], modulus=2)
    examples = {
        'integer_population': [mass],
        'population_parity': [parity],
        'order_two_in_z4': [observable([(0, (0,), 2)], modulus=4)],
        'canceled_leading_pair': [observable([(0, (0, 1), 1), (0, (1, 2), -1),
                                               (0, (0,), 1)])],
        'all_width_three_monomial_counts': [observable([(0, tuple(i for i in range(3)
                                                         if mask >> i & 1), 1)])
                                            for mask in range(1, 8)],
        'phase_three_vector': [observable([(0, (0, 4), 2), (1, (1, 5), 3),
                                            (2, (0, 1, 4), 1)], 3, 5),
                               observable([(1, (0,), 1)], 3, 2)],
        'width37': [observable([(0, (0, 5, 17, 36), 1),
                                (0, (0, 1, 5, 17, 36), -1),
                                (0, (0, 36), 3), (0, (2,), 7)])],
    }
    cases = {name: collision(obs) for name, obs in examples.items()}
    for name, base in [('population_history', mass), ('parity_history', parity)]:
        start, length = 2, 3
        case = collision([pullback(base, t) for t in range(start, start + length)])
        case['history'] = dict(base=base, start=start, length=length)
        cases[name] = case

    base = observable([(0, (0, 1), 1)], modulus=2)
    horizon = 4
    pairs = [[set(), {0, 1}]]
    for j in range(1, horizon + 1):
        case = collision([pullback(base, t) for t in range(j)])
        pairs.append([set(r) for r in case['seeds']])
    slots, cursor = [], 0
    separation = width(base) + 2 * horizon
    for pair in pairs:
        union = set().union(*pair)
        shift = cursor - min(union)
        slots.append([[i + shift for i in sorted(row)] for row in pair])
        cursor = max(union) + shift + separation
    words = []
    for choices in itertools.product((0, 1), repeat=horizon + 1):
        row = set().union(*(set(pair[b]) for pair, b in zip(slots, choices)))
        word = []
        for t in range(horizon + 1):
            word.append(value(row, base))
            row = retained.forward(row)
        words.append(dict(choices=choices, word=word))
    assert len({tuple(w['word']) for w in words}) == 1 << (horizon + 1)
    coboundary = observable([(0, (0,), 1), (0, (1,), -1)])
    assert width(coboundary) == 0
    result = dict(cases=cases, temporal_family=dict(observable=base, horizon=horizon,
                  slots=slots, words=words),
                  controls=dict(coboundary=coboundary),
                  inputs=[dict(path=str(p.relative_to(HERE.parents[2])),
                               sha256=hashlib.sha256(p.read_bytes()).hexdigest())
                          for p in (Path(__file__), SOURCE)])
    (HERE / 'collisions.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(dict(collision_cases=len(cases),
                         temporal_words=len(words), horizon=horizon,
                         largest_seed_span=max(max(r)-min(r)+1
                            for c in cases.values() for r in c['seeds']))))


if __name__ == '__main__':
    main()
