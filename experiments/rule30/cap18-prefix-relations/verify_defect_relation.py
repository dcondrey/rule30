from __future__ import annotations

import hashlib
from itertools import product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from column_seam_intertwining import local_step, scan_column
from cumulative_history_transfer import signature


def table(state, symbol, inverse=False):
    a, c = state
    if inverse:
        candidates = []
        for x in range(4):
            following, emitted = local_step(2 * a + c, x)
            if emitted == symbol:
                candidates.append((following, x))
        assert len(candidates) == 1
        following, emitted = candidates[0]
    else:
        following, emitted = local_step(2 * a + c, symbol)
    p, a, b = following >> 2, (following >> 1) & 1, following & 1
    return (a, p | b), emitted


def act(state, word, inverse=False):
    out = []
    for symbol in word:
        state, emitted = table(state, symbol, inverse)
        out.append(emitted)
    return out


def explicit(word):
    out = word.copy()
    out[0] = (word[0] + 1) % 4
    if len(word) > 1:
        out[1] ^= int(word[0] < 2)
    return out


def conjugate(j, word):
    for _ in range(j):
        word = act((1, 1), word)
    word = explicit(word)
    for _ in range(j):
        word = act((1, 1), word, True)
    return word


def main():
    path = HERE / 'defect_relation.json'
    data = json.loads(path.read_text())
    assert hashlib.sha256((HERE / 'build_defect_relation.py').read_bytes()).hexdigest() == data['source_sha256']
    vertices = data['product']['vertices']
    edges = data['product']['edges']
    assert vertices[0] == [[[0, 1], [0, 0], [0, 1], [1, 1]], [0, 0]]
    transitions = {}
    for source, symbol, output, target in edges:
        key = source, symbol
        assert key not in transitions
        transitions[key] = target
        states, reset = vertices[source]
        following, actual = [], symbol
        for state, inverse in zip(states, (False, False, True, True)):
            state, actual = table(state, actual, inverse)
            following.append(list(state))
        phase, bit = reset
        if phase == 0:
            expected, next_reset = (symbol + 1) % 4, [1, int(symbol < 2)]
        elif phase == 1:
            expected, next_reset = symbol ^ bit, [2, 0]
        else:
            assert phase == 2
            expected, next_reset = symbol, reset
        assert actual == expected == output
        assert vertices[target] == [following, next_reset]
    assert len(transitions) == 4 * len(vertices)
    reached = {0}
    queue = [0]
    for source in queue:
        for symbol in range(4):
            target = transitions[source, symbol]
            if target not in reached:
                reached.add(target)
                queue.append(target)
    assert len(reached) == len(vertices)
    for x in product(range(4), repeat=2):
        moved = list(x)
        for _ in range(4):
            moved = explicit(moved)
        assert moved == list(x)
        assert explicit(explicit(list(x))) != list(x)
    for witness in data['conjugate_witnesses']:
        j = witness['j']
        width = j + 4
        zero = [0] * width
        moved = [1, 1] + [0] * (width - 2)
        for _ in range(j):
            zero = act((1, 1), zero, True)
            moved = act((1, 1), moved, True)
        assert zero == witness['input'] + [0] * (width - len(witness['input']))
        assert moved == witness['output'] + [0] * (width - len(witness['output']))
        assert conjugate(j, zero) == moved
        assert max(i for i, (x, y) in enumerate(zip(zero, moved)) if x != y) == j + 1
    prefix = data['actual_prefix']
    for i, state in enumerate(prefix['states']):
        following, output = [], 0
        for local in state:
            local, output = table(local, output)
            following.append(list(local))
        assert output == prefix['outputs'][i]
        successor = i + 1 if i + 1 < len(prefix['states']) else prefix['return_to']
        assert following == prefix['states'][successor]
    assert prefix['states'][0] == [[1, 1], [0, 1], [1, 1], [1, 1], [1, 1]]
    ray = [1, 0, 0] + [3, 3, 2, 2] * 8
    assert prefix['outputs'] == ray[:len(prefix['outputs'])]
    period = len(prefix['outputs']) - prefix['return_to']
    assert period == 4
    control = data['actual_prefix_control']
    assert control['input_prefix'] == ray[:8]
    assert conjugate(6, ray[:8]) == control['output_prefix']
    assert max(i for i, (x, y) in enumerate(zip(ray, control['output_prefix'])) if x != y) == 3
    zeroization_controls = 0
    for record in data['constant_target_controls']['boundary_permutations']:
        for i, x in enumerate(product(range(4), repeat=2)):
            assert act(record['state'], act((0, 0), list(x)), True) == record['images'][i]
        for x in product(range(4), repeat=4):
            y = act(record['state'], act((0, 0), list(x)), True)
            assert y[2:] == list(x[2:])
            zeroization_controls += 1
    for record in data['constant_target_controls']['signatures']:
        scalar, pairs = record['scalar'], record['pairs']
        q = signature([scalar] * len(pairs))
        assert pairs == [(q >> (2 * i + 1)) & 3 for i in range(len(pairs))]
        if scalar == 0:
            expected_birth = [3 * ((i + len(pairs)) % 2) for i in range(len(pairs))]
        else:
            expected_birth = [3 * ((i + len(pairs) - 1) % 2)
                              for i in range(len(pairs) - 1)] + [2]
        assert record['final_birth_suffix'] == expected_birth
        x = pairs.copy()
        for n in range(8):
            assert all(x[i] == 3 * ((i + scalar + n) % 2) for i in range(2 * n, len(x)))
            x = act((0, 0), x, True)
    interval_checks = 0
    for a, b in product(range(4), repeat=2):
        word = '2' * a + '100' + '0' * b
        for q in range(64):
            pairs = [(q >> (2 * i)) & 3 for i in range(3)]
            current = pairs
            for j in range(a, a + b):
                current = conjugate(j, current)
            for _ in range(a + b):
                current = act((1, 1), current)
            current = act((0, 1), current)
            current = act((0, 0), act((0, 0), current))
            output = sum(x << (2 * i + 1) for i, x in enumerate(current))
            assert output == scan_column(word, 3, 1 + 2 * q)
            interval_checks += 1
    result = dict(verified=True, closed_product_vertices=len(vertices),
                  closed_product_edges=len(edges), all_depth_explicit_defect=True,
                  conjugate_support_witnesses=len(data['conjugate_witnesses']),
                  finite_interval_orientation_controls=interval_checks,
                  actual_prefix_ray_verified=True,
                  actual_prefix_sixth_defect_last_change=3,
                  finite_boundary_zeroization_controls=zeroization_controls,
                  constant_future_signature_controls=[0, 1],
                  support_scope='The uniform exact j+2 support theorem uses the written local-propagation proof; finite witnesses independently check its implementation.',
                  artifact_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                  source_sha256={str(p.relative_to(ROOT.parent.parent)):
                      hashlib.sha256(p.read_bytes()).hexdigest() for p in [
                      Path(__file__), ROOT / 'column_seam_intertwining.py',
                      ROOT / 'constant_high_history_certificate.py',
                      ROOT / 'cumulative_history_transfer.py']})
    (HERE / 'defect_verification.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
