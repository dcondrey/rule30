"""Survivor mass of index 15 at layers 17 and 18 from two nested census boxes.

Pre-registered in PREREGISTRATION-cap18-survivor-mass-census.md. Imports `sweep` from
cap18_lifetime_census.py unmodified and keeps one lifetime histogram per box, a < 2^13 with b < 2^18
(box A) and b < 2^19 (box B), instead of the census's full lifetime array. One sweep per a over
b < 2^19 gives both boxes, since every sweep member below the sweep count is exact.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from functools import lru_cache
import hashlib
import json
import time
from pathlib import Path

import numpy as np

import cap18_lifetime_census as census

HERE = Path(__file__).resolve().parent
A_EXP, B_EXPS = 13, (18, 19)
PREDICTED_DEPTHS = (17, 18)


@lru_cache(maxsize=1)
def words():
    fam = census.family(15)
    return fam['prefix'], fam['body1'], fam['seam'], fam['body2'], fam['suffix']


def row(a):
    prefix, body1, seam, body2, suffix = words()
    life, censored = census.sweep(prefix+body1*a+seam, body2, suffix, 1 << max(B_EXPS))
    out = {}
    for e in B_EXPS:
        part = life[:1 << e]
        best = int(part.max())
        out[e] = (np.bincount(part, minlength=census.STEP_CAP+1).astype(np.int64), best, int(np.argmax(part == best)))
    return a, out, int(censored.size)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--workers', type=int, default=6)
    parser.add_argument('--mass', type=Path, default=HERE/'cap18-survivor-mass.json')
    parser.add_argument('--output', type=Path, default=HERE/'cap18-mass-census.json')
    args = parser.parse_args()
    started = time.monotonic()
    committed = {int(n): Fraction(v) for n, v in json.loads(args.mass.read_text())['mass_by_depth'].items()}
    assert committed[16] == Fraction(2513, 2**27)
    predicted = {17: committed[16]/2, 18: committed[16]/4}
    hist = {e: np.zeros(census.STEP_CAP+1, np.int64) for e in B_EXPS}
    record = {e: (-1, None) for e in B_EXPS}
    censored = 0
    with ProcessPoolExecutor(args.workers) as pool:
        for a, out, cens in pool.map(row, range(1 << A_EXP), chunksize=16):
            censored += cens
            for e, (h, best, b) in out.items():
                hist[e] += h
                if best > record[e][0]:
                    record[e] = (best, [a, b])
    assert censored == 0, 'a member reached the step cap'
    fractions = {}
    for e in B_EXPS:
        total = 1 << (A_EXP+e)
        assert int(hist[e].sum()) == total
        tail = np.cumsum(hist[e][::-1])[::-1]
        fractions[e] = {n: Fraction(int(tail[n]), total) for n in range(1, len(tail)) if tail[n]}
    for n in range(1, 17):
        for e in B_EXPS:
            assert fractions[e][n] == committed[n], f'validation: box b<2^{e} disagrees with mu_{n}'
    verdicts = {}
    for n in PREDICTED_DEPTHS:
        fa, fb = (fractions[e].get(n, Fraction(0)) for e in B_EXPS)
        verdict = 'I' if fa != fb else ('Y' if fa == predicted[n] else 'K')
        verdicts[str(n)] = {'box_A': str(fa), 'box_B': str(fb), 'predicted': str(predicted[n]),
                            'counts': {f'b<2^{e}': int(fractions[e].get(n, 0)*(1 << (A_EXP+e))) for e in B_EXPS},
                            'verdict': verdict}
    result = {
        'schema': 'rule30.cap18-mass-census.v1',
        'preregistration': 'PREREGISTRATION-cap18-survivor-mass-census.md',
        'boxes': {f'b<2^{e}': [1 << A_EXP, 1 << e] for e in B_EXPS},
        'validation': {'censored': censored, 'mu_1_to_16_equal_committed_in_both_boxes': True},
        'predictions': verdicts,
        'exploratory_fraction_times_2^n': {f'b<2^{e}': {str(n): float(f*2**n) for n, f in sorted(fractions[e].items()) if n >= 17}
                                           for e in B_EXPS},
        'exploratory_fraction': {f'b<2^{e}': {str(n): str(f) for n, f in sorted(fractions[e].items())} for e in B_EXPS},
        'record': {f'b<2^{e}': {'max_ell': record[e][0], 'least_pair': record[e][1]} for e in B_EXPS},
        'histograms': {f'b<2^{e}': {str(n): int(c) for n, c in enumerate(hist[e]) if c} for e in B_EXPS},
        'source_sha256': {p: hashlib.sha256((HERE/p).read_bytes()).hexdigest()
                          for p in ('cap18_mass_census.py', 'cap18_lifetime_census.py', 'panel/cert33.py')},
        'mass_sha256': hashlib.sha256(args.mass.read_bytes()).hexdigest(),
        'seconds': time.monotonic()-started,
        'scope': 'Index 15, a < 2^13, b < 2^19. Exact at depth n only where the two boxes agree; beyond depth 18 '
                 'P_n exceeds the a range, so those fractions are not the mass.',
    }
    args.output.write_text(json.dumps(result, indent=1)+'\n')
    print(json.dumps({'predictions': verdicts, 'record': result['record'], 'seconds': result['seconds']}, indent=1))


if __name__ == '__main__':
    main()
