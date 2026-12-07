"""Exhaustive max-repeat sweep of the k=2 sparse-high-row family.

RESULTS-sparse-high-history-obstruction.md exhibits one member of the family
`2^p 0 2^(r-p-1)` with exactly one non-terminal high zero: r=46735, D=18, which
refutes the fixed-high-row c=1, epsilon=1/8 proposal. Its section 6 states that
a uniform conditional positive-rate estimate on k=2 rows is equivalent to a
uniform repeat bound on that whole family, and no such bound is established.

This sweeps the family exhaustively in r and in the hole position. By the rank
theorem the first scalar fixes both visible low bits, so each (r, p) carries at
most four effective originals and the sweep is 4(r-2) evolutions per r, not
2^r. D is counted exactly as the source verifier counts it: adjacent equal
symbols in the successful tape.

Exhaustive over the stated range only. Nothing here extrapolates past it, and
the one known large-D member sits at r=46735, far outside any dense sweep.
"""
import json
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
RULE30 = HERE.parent
sys.path.insert(0, str(RULE30))

from sparse_high_history_obstruction import scalar_scan

LIFETIME_CAP = 81


def canonical(case, r, hole):
    """The source verifier's canonical(), with r and the hole as parameters."""
    word = bytearray([2]) * r
    word[0] |= case & 1
    word[hole] = 0
    word[hole + 1] |= (case >> 1) & 1
    return word


def replay(case, r, hole):
    """Successful tape of one effective original; None if it outlives the cap."""
    word, tape = canonical(case, r, hole), ''
    for _ in range(LIFETIME_CAP):
        output, u, v = scalar_scan(word)
        if u != v:
            return tape
        tape += str(v)
        output.append(3 - v)
        word = output
    return None


def sweep(max_r):
    best = {'D': -1}
    rows = []
    for r in range(3, max_r + 1):
        row_best = {'D': -1}
        for hole in range(1, r - 1):
            for case in range(4):
                tape = replay(case, r, hole)
                assert tape is not None, 'lifetime cap at r=%d hole=%d case=%d' % (r, hole, case)
                d = sum(x == y for x, y in zip(tape, tape[1:]))
                if d > row_best['D']:
                    row_best = {'D': d, 'N': len(tape), 'r': r, 'hole': hole,
                                'case': case, 'tape': tape}
        rows.append(row_best)
        if row_best['D'] > best['D']:
            best = row_best
    return best, rows


def main(max_r):
    start = time.monotonic()
    best, rows = sweep(max_r)
    violations = [x for x in rows if x['D'] >= x['r']]
    print(json.dumps({
        'family': '2^p 0 2^(r-p-1), exactly one non-terminal high zero (k=2)',
        'range': {'r_min': 3, 'r_max': max_r, 'evolutions': sum(4*(r-2) for r in range(3, max_r+1))},
        'max_D': best,
        'necessary_c1_epsilon_upper_bound_at_max_D': '2/%d' % best['D'],
        'D_ge_r_violations_of_H_sharp': violations,
        'max_D_by_r_tail': [{'r': x['r'], 'D': x['D'], 'N': x['N'], 'hole': x['hole']}
                            for x in rows[-8:]],
        'seconds': round(time.monotonic() - start, 1),
        'scope': ('Exhaustive in r and hole position for 3 <= r <= %d. No claim past it. '
                  'The known D=18 member is at r=46735 and no dense sweep reaches it.' % max_r),
    }, indent=1))


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 400)
