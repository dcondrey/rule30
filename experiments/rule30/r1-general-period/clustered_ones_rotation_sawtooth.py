"""max_zero_run depends on rotation phase, not just necklace class: this
was undocumented before this review (survey.py's isolated-one-family
table stores one canonical rotation per period and reports it as THE
value for that period, which is true only because that rotation happens
to be the family's peak).

For a period-p word with k ones forming one contiguous block (the rest
zeros), sweep every rotation and record max_zero_run at width 20
(validated sufficient for p<=10 in width_saturation_and_necklace_sweep.py
section 3). Reuses raw-necklace-sweep-p3-10.json rather than recomputing.
"""
from __future__ import annotations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rotations(word):
    return [word[i:] + word[:i] for i in range(len(word))]


def main():
    raw = json.loads((HERE / 'raw-necklace-sweep-p3-10.json').read_text())['results']
    out = {}
    for p in range(5, 11):
        words = raw[str(p)]
        for k in range(1, min(p - 1, 5)):
            base = '1' * k + '0' * (p - k)
            vals = []
            for rw in rotations(base):
                r = words.get(rw)
                vals.append(r['max_zero_run'] if r and r['verdict'] == 'DIES' else r['verdict'])
            dies_vals = [v for v in vals if isinstance(v, int)]
            out[f'p{p}_k{k}'] = dict(
                p=p, k=k, rotation_values=vals,
                peak=max(dies_vals) if dies_vals else None,
                floor=min(dies_vals) if dies_vals else None,
                predicted_peak_p_minus_k_plus_3=p - k + 3,
            )
    dest = HERE / 'clustered-ones-rotation-sawtooth.json'
    dest.write_text(json.dumps(out, indent=2) + '\n')
    for key, row in out.items():
        matches = row['peak'] == row['predicted_peak_p_minus_k_plus_3']
        print(key, 'peak=', row['peak'], 'floor=', row['floor'],
              'formula_holds=', matches, flush=True)
    print('wrote', dest, flush=True)


if __name__ == '__main__':
    main()
