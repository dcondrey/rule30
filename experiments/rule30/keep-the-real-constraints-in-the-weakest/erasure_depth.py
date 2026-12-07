"""Sharp depth of the guarded prefix erasures of the RW defect cocycle.

RESULTS-rw-defect-cocycle.md displays each guarded erasure at the length of its
own prefix: (1) at F^(4k+3), (3) at F^7, (11) at F^8.  The depth at which the
two images actually coincide is a second parameter and is not the padding.

J(wv)=J(w)M_w(J(v)) and J(F(u))=J(u)[1:], so for every suffix v

    F^d(left v) = F^d(right v)   <=>   M_left ~ M_right  and  J(left)[d:]==J(right)[d:].

Both halves are exact finite checks, so the depth below is an all-length
statement about every four-state suffix, not a census.  The control is the
empty suffix at depth d-1, where the J images already differ.
"""
import json
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
RULE30 = HERE.parent
sys.path.insert(0, str(RULE30))
sys.path.insert(0, str(RULE30/'p1-period2-invariant'))

from endpoint_section_machine import J, bisimilar, block_section
from rw_homogeneous_source_exclusion import morph, power, text_word

CAP = 2_000_000


def padding(k):
    """f(k) of identity (10): the sharp pure-2 padding."""
    return 0 if k <= 1 else (2 if k <= 3 else 3*k - 8)


def sharp_depth(left, right):
    """Least d with J(left)[d:] == J(right)[d:]."""
    jl, jr = J(left), J(right)
    assert len(jl) == len(jr) == len(left)
    d = len(jl)
    while d > 0 and jl[d-1] == jr[d-1]:
        d -= 1
    return d, jl, jr


def control_at(left, right, d):
    """The empty suffix must separate the two words one step earlier."""
    if d == 0:
        return None
    a, b = power(morph, left, d-1), power(morph, right, d-1)
    assert a != b, 'control did not fire: depth %d is not sharp' % d
    return text_word(a), text_word(b)


def main(max_k):
    rows = []
    for k in range(max_k + 1):
        left = (2,)*k + (1,) + (2,)*(padding(k) + 2)
        right = (2,)*len(left)
        d, jl, jr = sharp_depth(left, right)
        start = time.time()
        bis = bisimilar(block_section(left)[1], block_section(right)[1], cap=CAP)
        rows.append({
            'k': k,
            'prefix': text_word(left),
            'displayed_depth': len(left),
            'sharp_depth': d,
            'earlier_by': len(left) - d,
            'bisimulation_equal': bis['equal'],
            'bisimulation_pairs': bis['states_checked'],
            'bisimulation_seconds': round(time.time() - start, 2),
            'J_left': text_word(jl),
            'J_right': text_word(jr),
            'control_empty_suffix_at_depth': d - 1,
            'control_images': control_at(left, right, d),
        })
    print(json.dumps({
        'identity': 'F^d(2^k 1 2^(f(k)+2) v) = F^d(2^(k+f(k)+3) v) for every four-state v',
        'cap': CAP,
        'rows': rows,
        'scope': ('Sharp erasure depth for k<=%d, all-length in the suffix v. '
                  'The erasure identity itself is the proved theorem of '
                  'RESULTS-rw-defect-cocycle.md; only its depth is computed here. '
                  'No RW separator, SEP certificate or period-two exclusion follows.'
                  % max_k),
    }, indent=1))


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
