"""Section 4-5 of RESULTS-p1-clustered-ones-rotation-sawtooth.md: does the
two-ones separated-gap peak grow smoothly with p (ruling it in as a
tractable generalization), or is it sporadic? Reuses
raw-necklace-sweep-p3-10.json; no new CA runs.
"""
from __future__ import annotations
import json
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rotations(word):
    return [word[i:] + word[:i] for i in range(len(word))]


def main():
    raw = json.loads((HERE / 'raw-necklace-sweep-p3-10.json').read_text())['results']
    out = {}
    for p in range(5, 11):
        for g1 in range(0, p - 1):
            g2 = p - 2 - g1
            if g1 > g2:
                continue
            word = '1' + '0' * g1 + '1' + '0' * g2
            words = raw[str(p)]
            peaks = [words[rw]['max_zero_run'] for rw in rotations(word)
                     if words.get(rw) and words[rw]['verdict'] == 'DIES']
            out[f'p{p}_g{g1}_{g2}'] = dict(
                p=p, g1=g1, g2=g2,
                peak=max(peaks) if peaks else None,
                floor=min(peaks) if peaks else None,
                all_survive=not peaks,
                gcd_g1p1_g2p1=gcd(g1 + 1, g2 + 1),
            )
    dest = HERE / 'separated-gap-resonance-sweep.json'
    dest.write_text(json.dumps(out, indent=2) + '\n')
    for key, row in out.items():
        print(key, row['peak'], 'gcd=', row['gcd_g1p1_g2p1'],
              'all_survive=', row['all_survive'], flush=True)
    print('wrote', dest, flush=True)


if __name__ == '__main__':
    main()
