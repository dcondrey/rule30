from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'panel'))
from cert33 import direct_step
from bounded_capacity_language import root, capped_edge, terminal
from column_seam_intertwining import local_step


def replay(word, history):
    a = [int(x) >> 1 for x in word]
    b = [int(x) & 1 for x in word]
    for record in history['steps']:
        assert ''.join(str(2 * x + y) for x, y in zip(a, b)) == record['input']
        a, b, passed, scalar = direct_step(a, b, 1)
        output = ''.join(str(2 * x + y) for x, y in zip(a, b))
        assert bool(passed) == record['guard_passed']
        assert scalar == record['candidate_scalar']
        assert output[:-1] == record['bulk']
        assert (output if passed else None) == record['next_endpoint']
        assert [a[-2], b[-2]] == record['terminal_pair']
    assert not passed
    assert history['successful_tape'] == ''.join(
        str(r['candidate_scalar']) for r in history['steps'][:-1])


def inverse_from_table(a, c, output):
    candidates = []
    for symbol in range(4):
        state, emitted = local_step(2 * a + c, symbol)
        if emitted == output:
            p, A, B = state >> 2, (state >> 1) & 1, state & 1
            candidates.append(((A, p | B), symbol))
    assert len(candidates) == 1
    return candidates[0]


def main():
    artifact = HERE / 'counterexample.json'
    data = json.loads(artifact.read_text())
    for path, digest in data['source_sha256'].items():
        assert hashlib.sha256((ROOT.parent.parent / path).read_bytes()).hexdigest() == digest
    checked_ancestors = 0
    for record in data['counterexample']:
        word = record['endpoint']
        replay(word, record['history'])
        state = root(int(word[0]) - 2)
        for symbol in map(int, word[1:-2]):
            state = capped_edge(state, symbol, 100)
        assert terminal(state, 100) == ((0, 1, 18),)
        assert len(set(record['original_fiber'])) == 18
        for original in record['original_fiber']:
            assert len(original) == record['original_length'] == 9
            a = [int(x) >> 1 for x in original]
            b = [int(x) & 1 for x in original]
            for expected in (0, 1):
                a, b, passed, scalar = direct_step(a, b, 1)
                assert passed and scalar == expected
            assert ''.join(str(2 * x + y) for x, y in zip(a, b)) == word
            checked_ancestors += 1
    for record in data['positive_control']:
        replay(record['endpoint'], record['history'])
        assert record['history']['successful_tape'] == '10000'
    for record in data['inverse_memory_two']:
        x, y = record['output_pair']
        for a in range(2):
            for c in range(2):
                first, _ = inverse_from_table(a, c, x)
                following, _ = inverse_from_table(*first, y)
                assert list(following) == record['common_state']
    assert inverse_from_table(0, 0, 0)[0] != inverse_from_table(1, 0, 0)[0]
    corrupt = json.loads(json.dumps(data['counterexample'][0]['history']))
    corrupt['steps'][0]['guard_passed'] = False
    try:
        replay(data['counterexample'][0]['endpoint'], corrupt)
    except AssertionError:
        corruption_rejected = True
    else:
        raise AssertionError('Corrupt guard control was not rejected')
    result = dict(verified=True, exact_original_ancestors_replayed=checked_ancestors,
                  independent_counted_fibers=[18, 18], positive_control_tape='10000',
                  inverse_two_output_synchronization_cases=64,
                  inverse_one_output_synchronization=False,
                  corrupt_guard_rejected=corruption_rejected,
                  artifact_sha256=hashlib.sha256(artifact.read_bytes()).hexdigest(),
                  source_sha256={str(p.relative_to(ROOT.parent.parent)):
                      hashlib.sha256(p.read_bytes()).hexdigest() for p in
                      [Path(__file__), ROOT / 'panel/cert33.py',
                       ROOT / 'bounded_capacity_language.py']})
    (HERE / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
