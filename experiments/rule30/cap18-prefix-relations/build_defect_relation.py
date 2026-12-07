from __future__ import annotations

import hashlib
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
INITIAL = ((0, 1), (0, 0), (0, 1), (1, 1))
INVERSES = (False, False, True, True)


def letter(state, symbol, inverse=False):
    a, c = state
    high, low = symbol >> 1, symbol & 1
    if inverse:
        u = high ^ (low | a)
        v = low ^ c
        return (high, u | low), 2 * u + v
    V = low ^ c
    U = high ^ (V | a)
    return (U, high | V), 2 * U + V


def apply(state, word, inverse=False):
    result = []
    for symbol in word:
        state, output = letter(state, symbol, inverse)
        result.append(output)
    return result


def defect_step(state, symbol):
    phase, bit = state
    if phase == 0:
        return (1, int(symbol < 2)), (symbol + 1) % 4
    if phase == 1:
        return (2, 0), symbol ^ bit
    return state, symbol


def product_certificate():
    start = INITIAL, (0, 0)
    vertices, ids, edges = [start], {start: 0}, []
    for index, (states, explicit) in enumerate(vertices):
        assert len(vertices) < 10000, 'Incomplete product cap'
        for symbol in range(4):
            following = []
            output = symbol
            for state, inverse in zip(states, INVERSES):
                state, output = letter(state, output, inverse)
                following.append(state)
            next_explicit, expected = defect_step(explicit, symbol)
            assert output == expected
            target = tuple(following), next_explicit
            if target not in ids:
                ids[target] = len(vertices)
                vertices.append(target)
            edges.append([index, symbol, output, ids[target]])
    return dict(vertices=vertices, edges=edges,
                all_temporal_depths=True,
                expression='D^-1 B^-1 A B',
                explicit='(x0+1 mod4, x1 XOR [x0<2], x2, x3,...)')


def trim(word):
    while word and word[-1] == 0:
        word.pop()
    return word


def main():
    certificate = product_certificate()
    zero, moved = [], [1, 1]
    witnesses = []
    for j in range(13):
        witnesses.append(dict(j=j, input=zero, output=moved,
                              last_changed_pair=j + 1))
        assert len(moved) == j + 2 and moved[-1] == 1
        assert len(zero) == (j + 1 if j else 0)
        zero = trim(apply((1, 1), zero + [0, 0], True))
        moved = trim(apply((1, 1), moved + [0, 0], True))
    prefix_start = ((1, 1), (0, 1), (1, 1), (1, 1), (1, 1))
    prefix_states, prefix_outputs, seen = [], [], {}
    state = prefix_start
    while state not in seen:
        seen[state] = len(prefix_states)
        prefix_states.append(state)
        following, output = [], 0
        for local in state:
            local, output = letter(local, output)
            following.append(local)
        prefix_outputs.append(output)
        state = tuple(following)
    prefix_ray = [0] * 8
    for local in prefix_start:
        prefix_ray = apply(local, prefix_ray)
    changed = prefix_ray
    for _ in range(6):
        changed = apply((1, 1), changed)
    changed = [(changed[0] + 1) % 4,
               changed[1] ^ int(changed[0] < 2)] + changed[2:]
    for _ in range(6):
        changed = apply((1, 1), changed, True)
    assert max(i for i, (x, y) in enumerate(zip(prefix_ray, changed)) if x != y) == 3
    boundary_permutations = []
    for initial in product(range(2), repeat=2):
        permutation = []
        for x in product(range(4), repeat=2):
            y = apply(initial, apply((0, 0), list(x)), True)
            permutation.append(y)
        boundary_permutations.append(dict(state=initial, images=permutation))
    signature_controls = []
    for scalar in (0, 1):
        pairs = [3 * ((i + scalar) % 2) for i in range(24)]
        birth, previous = [], 1
        for pair in pairs:
            u, v, p, following = pair >> 1, pair & 1, previous, []
            for symbol in birth:
                a, b = symbol >> 1, symbol & 1
                v ^= p | b
                u ^= v | a
                p = a
                following.append(2 * u + v)
            assert u == v == scalar
            birth, previous = following + [3 - scalar], pair >> 1
        signature_controls.append(dict(scalar=scalar, pairs=pairs,
                                       final_birth_suffix=birth))
    out = dict(product=certificate, conjugate_witnesses=witnesses,
               actual_prefix=dict(spatial_word='30322', states=prefix_states,
                   outputs=prefix_outputs, return_to=seen[state],
                   exact_ray='100(3322)^infinity'),
               actual_prefix_control=dict(j=6, input_prefix=prefix_ray,
                   output_prefix=changed, global_support_depth=8,
                   last_changed_pair_on_actual_prefix=3),
               constant_target_controls=dict(boundary_permutations=boundary_permutations,
                   signatures=signature_controls,
                   theorem_scope='No finite signed column-letter word applied to zero equals either constant-future signature; integer exponents of either sign are included.'),
               support_claim='For every j>=0, E_j=D^-j E D^j has exact temporal depth j+2 and order4.',
               scope='All full temporal columns. Finite correction-action closure is excluded; actual-prefix and guarded-observable quotients remain possible.',
               source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE / 'defect_relation.json').write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps(dict(closed_product_vertices=len(certificate['vertices']),
                          closed_product_edges=len(certificate['edges']),
                          conjugate_witnesses=len(witnesses))))


if __name__ == '__main__':
    main()
