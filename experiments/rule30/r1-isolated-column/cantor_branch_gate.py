"""Exact positive inverse branches between two proper closed row sets.

This is not a return map and does not construct an R1 counterdiagram.
"""
import hashlib
import itertools
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
LADDER = HERE.parent/'ladder'/'ladder.py'
FROZEN = '589ab8443e8e61a604561823335d1066eeac5d6b093800a70e8d4a1f943ff96e'
assert hashlib.sha256(LADDER.read_bytes()).hexdigest() == FROZEN
sys.path.insert(0, str(LADDER.parent))
from ladder import FWD


def step(row, boundary, count, rule=30):
    padded = [boundary]+row
    return [FWD[rule](*padded[i:i+3]) for i in range(count)]


def main():
    local_source = local_target = 0
    for a, following in itertools.product((0, 1), repeat=2):
        row = [a, 1-a, 0, following]
        assert step(row, 0, 3) == [1, 1, 1 ^ a ^ following]
        local_source += 3
    for e, following in itertools.product((0, 1), repeat=2):
        row = [1, 1, e, 1, 1, following, 1]
        assert step(row, 1, 6) == [0, 0, 0, 1-e, 0, 0]
        local_target += 6
    branches = forward_cells = 0
    for target in itertools.product((0, 1), repeat=8):
        rows = []
        for first in (0, 1):
            data = [first]
            for bit in target:
                data.append(1 ^ data[-1] ^ bit)
            row = [bit for a in data for bit in (a, 1-a, 0)]
            desired = [bit for e in target for bit in (1, 1, e)]
            assert step(row, 0, 24) == desired
            forward_cells += 24
            branches += 1
            rows.append(row)
        assert all(rows[0][i] ^ rows[1][i] == int(i % 3 != 2) for i in range(27))
    # The saturating first output does not hold under Rule90.
    rule90_gate = [step([a, 1-a, 0, 0], 0, 3, rule=90) for a in (0, 1)]
    assert rule90_gate[0][0] == 1 and rule90_gate[1][0] == 0
    report = dict(evidence='U exact block identities; C frozen truth-table calibration',
                  source_local_cells=local_source, target_local_cells=local_target,
                  eight_bit_targets=256, inverse_branches=branches, forward_cells=forward_cells,
                  rule90_block_outputs=rule90_gate, frozen_ladder_sha256=FROZEN,
                  scope='Two inverse branches from Y to S, but G1(G0(S)) is disjoint from S; no return map or R1 counterdiagram')
    path = HERE/'cantor-branch-gate.json'
    if path.exists():
        assert json.loads(path.read_text()) == report
    else:
        path.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
