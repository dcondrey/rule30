from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from canonical_ancestry_certificate import column
from column_seam_intertwining import scan_column


def step(word):
    u = v = previous = 0
    output = []
    for symbol in map(int, word):
        a, b = symbol >> 1, symbol & 1
        v ^= previous | b
        u ^= v | a
        output.append(str(2 * u + v))
        previous = a
    return ''.join(output) + str(3 - v), u == v, v, [u, v]


def history(word):
    records = []
    for index in range(40):
        following, passed, scalar, pair = step(word)
        records.append(dict(input=word, bulk=following[:-1],
                            terminal_pair=pair, guard_passed=passed,
                            candidate_scalar=scalar,
                            next_endpoint=following if passed else None))
        if not passed:
            return dict(steps=records, successful_tape=''.join(
                str(r['candidate_scalar']) for r in records[:-1]))
        word = following
    raise RuntimeError('Finite probe cap, no complete history')


def original_fiber(endpoint):
    candidates = [((0, 0, 0, 0, 0), '')]
    for i, y in enumerate(map(int, endpoint[:-2])):
        following = []
        for state, original in candidates:
            for x in range(2 if i == 0 else 0, 4):
                target, emitted = column(state, x)
                if emitted == y:
                    following.append((target, original + str(x)))
        candidates = following
    answer = []
    for state, original in candidates:
        middle, passed, scalar, _ = step(original)
        final, passed2, scalar2, _ = step(middle)
        if passed and passed2 and scalar == 0 and scalar2 == 1 and final == endpoint:
            answer.append(original)
    return sorted(answer)


def inverse(state, symbol):
    a, c = state
    U, V = symbol >> 1, symbol & 1
    u = U ^ (V | a)
    v = V ^ c
    return (U, u | V), 2 * u + v


def main():
    words = ['30322100032', '30322210032']
    records = []
    for word in words:
        fiber = original_fiber(word)
        assert len(fiber) == 18
        records.append(dict(endpoint=word, original_length=len(word) - 2,
                            original_tape='01', original_fiber=fiber,
                            history=history(word),
                            unguarded_column_depth_one=scan_column(word, 1, 0)))
    assert [r['history']['successful_tape'] for r in records] == ['0', '']
    control_words = ['21213' + '031' + '31' * 2 + '303',
                     '21213' + '13' * 2 + '031303']
    controls = [dict(endpoint=w, history=history(w)) for w in control_words]
    assert len({r['history']['successful_tape'] for r in controls}) == 1
    synchronization = []
    for x in range(4):
        for y in range(4):
            states = [inverse(inverse((a, c), x)[0], y)[0]
                      for a in range(2) for c in range(2)]
            assert len(set(states)) == 1
            synchronization.append(dict(output_pair=[x, y], common_state=states[0]))
    out = dict(counterexample=records, positive_control=controls,
               inverse_memory_two=synchronization,
               negative_global_control=dict(left='1000', right='2100',
                   entering_column=1,
                   outputs=[scan_column(w, 1, 1) for w in ['1000', '2100']]),
               scope='Exact finite guarded counterexample; no mortality theorem.',
               source_sha256={str(p.relative_to(ROOT.parent.parent)): hashlib.sha256(
                   p.read_bytes()).hexdigest() for p in [Path(__file__),
                   ROOT / 'canonical_ancestry_certificate.py',
                   ROOT / 'column_seam_intertwining.py',
                   ROOT / 'constant_high_history_certificate.py']})
    (HERE / 'counterexample.json').write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps(dict(counterexample=[{k: r[k] for k in (
        'endpoint', 'original_length', 'unguarded_column_depth_one')} |
        {'tape': r['history']['successful_tape']} for r in records],
        original_fiber_sizes=[len(r['original_fiber']) for r in records],
        positive_control_tapes=[r['history']['successful_tape'] for r in controls])))


if __name__ == '__main__':
    main()
