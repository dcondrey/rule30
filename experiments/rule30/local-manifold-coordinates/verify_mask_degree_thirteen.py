"""Independently replay the saved depth-thirteen witness; no search imports."""
from itertools import combinations, product
from pathlib import Path
import hashlib
import json

BASE = Path(__file__).resolve().parent
PATH = BASE / 'mask_degree_thirteen.json'
DEPTH = 13
# Indexed by 4*left+2*center+right, independently of the generator's XOR/OR map.
TRUTH_TABLE = (0, 1, 1, 1, 1, 0, 0, 0)
CENTER = '01101110010000'
FREE = (0, 3, 8, 11)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def replay(initial, center, mask):
    row = set(initial)
    for t in range(DEPTH + 1):
        require(int(0 in row) == int(center[t]), 'forward center mismatch')
        if t == DEPTH:
            break
        require(int(0 not in row and 1 in row) == int(mask[t]), 'forward mask mismatch')
        lo, hi = min(row, default=0)-1, max(row, default=0)+1
        row = {i for i in range(lo, hi+1)
               if TRUTH_TABLE[4*int(i-1 in row) + 2*int(i in row) + int(i+1 in row)]}


def check(witnesses):
    require(len(witnesses) == 16, 'wrong witness count')
    by_corner = {}
    masks = []
    for w in witnesses:
        z = list(map(int, w['mask']))
        require(len(z) == DEPTH, 'wrong mask length')
        corner = tuple(z[i] for i in FREE)
        a, b, c, d = corner
        require(z == [a, 0, 0, b, 0, 0, 0, 0, c, 0, 0, d, 1], 'wrong cube shape')
        require(corner not in by_corner, 'duplicate cube corner')
        initial = set(w['initial_ones'])
        require(all(-DEPTH <= i <= DEPTH for i in initial), 'initial support outside cone')
        require(''.join(str(int(i in initial)) for i in range(1, DEPTH+1)) == w['right_seed'],
                'right seed mismatch')
        require(''.join(str(int(-i in initial)) for i in range(1, DEPTH+1)) == w['initial_left'],
                'left seed mismatch')
        value = int(-DEPTH in initial)
        require(value == w['value'], 'initial output mismatch')
        replay(initial, CENTER, w['mask'])
        # C13 enters alone: toggle initial x_-13 to prescribe C13=1.
        changed = initial ^ {-DEPTH}
        replay(changed, CENTER[:-1]+'1', w['mask'])
        require(int(-DEPTH in changed) == 1 ^ value, 'center extension output mismatch')
        by_corner[corner] = value
        masks.append(z)
    require(set(by_corner) == set(product((0, 1), repeat=4)), 'missing cube corner')
    features = 0
    for degree in range(4):
        for indices in combinations(range(DEPTH), degree):
            require(sum(all(z[i] for i in indices) for z in masks) % 2 == 0,
                    'nonzero cubic feature parity')
            features += 1
    require(features == 378, 'wrong feature count')
    require(sum(by_corner.values()) % 2 == 1, 'even output parity')
    # Exact four-variable Moebius transform of the saved output table.
    coefficients = [by_corner[tuple((n >> i) & 1 for i in range(4))] for n in range(16)]
    for i in range(4):
        for n in range(16):
            if n & (1 << i):
                coefficients[n] ^= coefficients[n ^ (1 << i)]
    terms = [n for n, value in enumerate(coefficients) if value]
    require(terms == [4, 5, 6, 7, 10, 13, 15], 'unexpected cube polynomial')
    for (a, b, c, d), value in by_corner.items():
        require(value == c ^ (a & c) ^ (b & c) ^ (a & b & c) ^ (b & d)
                ^ (a & c & d) ^ (a & b & c & d), 'cube formula mismatch')
    return dict(verified=True, depth=DEPTH, witness_count=len(witnesses),
                scalar_full_row_replays=32, vanishing_cubic_feature_parities=features,
                output_parity=1, center_prefix=CENTER, free_mask_indices=list(FREE),
                mask_cube='(a,0,0,b,0,0,0,0,c,0,0,d,1)',
                output='c+ac+bc+abc+bd+acd+abcd', parameter_anf_terms=terms,
                full_driven_center='C_0...C_12=0110111001000; C_t=1 for t>=13',
                full_driven_masks='the certified thirteen-bit prefixes followed by zeros',
                full_driven_output='1+c+ac+bc+abc+bd+acd+abcd',
                scope='Finite rows share fourteen center bits. Common full driven centers may require infinite initial left support. No LE counterexample.')


def run():
    saved = json.loads(PATH.read_text())
    witness = saved['first_obstruction']
    require(saved['depth'] == DEPTH and witness['center'] == CENTER, 'wrong source certificate')
    out = check(witness['witnesses'])
    corrupt = json.loads(json.dumps(witness['witnesses']))
    corrupt[0]['value'] ^= 1
    try:
        check(corrupt)
    except ValueError as error:
        out['negative_control'] = dict(rejected=True, error=str(error))
    else:
        raise ValueError('altered output was accepted')
    out['data_sha256'] = hashlib.sha256(PATH.read_bytes()).hexdigest()
    out['checker_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    out['witnesses'] = witness['witnesses']
    BASE.joinpath('mask_degree_thirteen_certificate.json').write_text(json.dumps(out, indent=2)+'\n')
    print(json.dumps({k: v for k, v in out.items() if k != 'witnesses'}, indent=2))


if __name__ == '__main__':
    run()
