"""Finite gates for the uniform driven-cylinder-cover obstruction.

The all-width/all-return-time argument is symbolic in the companion report.
These checks calibrate its four-state inverse map with frozen engines.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
LADDER = HERE.parent / 'ladder' / 'ladder.py'
FROZEN = '589ab8443e8e61a604561823335d1066eeac5d6b093800a70e8d4a1f943ff96e'
assert hashlib.sha256(LADDER.read_bytes()).hexdigest() == FROZEN
sys.path[:0] = [str(LADDER.parent), str(HERE.parent / 'ladder-rung2')]
from ladder import FWD
from controls import rule90_control


def inverse_maps(rule):
    maps = []
    for output in (0, 1):
        mapping = []
        for state in range(4):
            centre, right = divmod(state, 2)
            choices = [left for left in (0, 1)
                       if FWD[rule](left, centre, right) == output]
            assert len(choices) == 1
            mapping.append(2*choices[0] + centre)
        maps.append(mapping)
    return maps


def inverse_word(maps, word):
    result = []
    for state in range(4):
        for output in reversed(word):
            state = maps[output][state]
        result.append(state)
    return result


def main():
    maps30, maps90 = inverse_maps(30), inverse_maps(90)
    assert maps30 == [[0, 2, 3, 3], [2, 0, 1, 1]]
    assert all(sorted(mapping) == list(range(4)) for mapping in maps90)
    reset_words = []
    tested = 0
    for length in range(1, 5):
        for word in itertools.product((0, 1), repeat=length):
            tested += 1
            mapping = inverse_word(maps30, word)
            if len(set(mapping)) == 1:
                reset_words.append(dict(word=''.join(map(str, word)), mapping=mapping))
            assert len(set(inverse_word(maps90, word))) == 4
    assert reset_words == [dict(word='0010', mapping=[3]*4),
                           dict(word='1010', mapping=[1]*4)]
    # Inverse reset is also checked by enumerating every actual six-cell
    # Rule 30 input, independently of inverse composition.
    six_cell_inputs = 0
    reset_preimages = []
    for row in itertools.product((0, 1), repeat=6):
        six_cell_inputs += 1
        output = tuple(FWD[30](*row[i:i+3]) for i in range(4))
        if output == (1, 0, 1, 0):
            assert row[:2] == (0, 1)
            reset_preimages.append(''.join(map(str, row)))
    assert len(reset_preimages) == 4
    assert [FWD[30](1, 0, 1), FWD[30](0, 1, 0)] == [0, 1]
    # Rule 90 has TWO full half-line inverse branches, one for each x_1.
    # The recursion works for arbitrary infinite targets. This finite
    # target-word check is a calibration of that symbolic formula.
    target_words = 0
    inverse_branches = 0
    control_cells = 0
    for boundary in (0, 1):
        for target in itertools.product((0, 1), repeat=8):
            target_words += 1
            for first in (0, 1):
                row = [boundary, first]
                for i, output in enumerate(target, start=1):
                    row.append(output ^ row[i-1])
                actual = tuple(FWD[90](*row[i:i+3]) for i in range(8))
                control_cells += len(actual)
                inverse_branches += 1
                assert actual == target and row[1] == first
    control = rule90_control(6)
    assert all(item['L90_bijective'] and item['torus_ok'] for item in control)
    report = dict(
        evidence='U symbolic theorem plus C finite inverse gates and controls',
        scope='No two disjoint source cylinders can both cover a nonempty target cylinder under any finite driven Rule 30 composition; R1 remains open',
        pair_encoding='state = 2*left_bit + right_bit',
        rule30_inverse_maps=maps30, rule90_inverse_maps=maps90,
        words_checked_per_rule=tested, shortest_reset_words=reset_words,
        frozen_six_cell_inputs=six_cell_inputs,
        reset_1010_six_cell_preimages=reset_preimages,
        rule90_target_words=target_words, rule90_inverse_branches=inverse_branches,
        rule90_forward_cells=control_cells,
        unchanged_rule90_control=control, frozen_ladder_sha256=FROZEN)
    path = HERE / 'cylinder-cover-obstruction.json'
    if path.exists():
        assert json.loads(path.read_text()) == report
    else:
        path.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
