"""Two checks before authorizing any GPU scale-up of the general-p strip search.

1. Width-saturation timing: does the DIES/SURVIVES verdict change as the
   strip width grows, or does cost explode on an axis where the answer has
   already stopped moving? (single_isolated_one_family in survey.py already
   showed the verdict is width-invariant from 12 through 24 for p=5 and
   p=10; this reruns the timing side on a SURVIVES case, which runs the
   full sample budget instead of dying early.)

2. Necklace-sweep width-invariance and scope of the p+2 law: for every
   period-p necklace word (not just the isolated-one family), does the
   DIES/SURVIVES verdict and (for DIES) the exact max_zero_run agree
   between two widths (16 and 20)? And does max_zero_run = p+2 hold
   outside the isolated-one family, or is {3,4} SURVIVES specific to it?
"""
from __future__ import annotations
import json
import sys
import time
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAMILY_SEAM = HERE.parent / "family-seam"
sys.path.insert(0, str(FAMILY_SEAM))
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

import survey as sg  # noqa: E402


def timing_curve():
    cw = [0, 0, 1, 1]  # p=4, a SURVIVES case: runs the full sample budget
    rows = []
    for width in (20, 22, 24, 26):
        t0 = time.monotonic()
        r = sg.probe_zero_run(cw, width=width, rule=30, max_samples=40)
        rows.append(dict(width=width, seconds=time.monotonic() - t0, verdict=r['verdict']))
        print('timing', rows[-1], flush=True)
    return rows


def necklace_word(bits):
    return ''.join(map(str, bits))


def sweep(periods, widths):
    out = {}
    for p in periods:
        words = [bits for bits in product([0, 1], repeat=p)
                 if not all(b == 0 for b in bits) and not all(b == 1 for b in bits)]
        per_period = {}
        for bits in words:
            w = necklace_word(bits)
            by_width = {width: sg.probe_zero_run(list(bits), width) for width in widths}
            per_period[w] = by_width
        out[p] = per_period
        print(f'p={p} done, {len(words)} words', flush=True)
    return out


def analyze(sweep_result, widths):
    mismatches = []
    dies_run_by_p = {}
    for p, words in sweep_result.items():
        runs = set()
        for w, by_width in words.items():
            verdicts = {width: by_width[width]['verdict'] for width in widths}
            if len(set(verdicts.values())) > 1:
                mismatches.append(dict(p=p, word=w, verdicts=verdicts))
                continue
            v = next(iter(verdicts.values()))
            if v == 'DIES':
                runs_this_word = {by_width[width]['max_zero_run'] for width in widths}
                if len(runs_this_word) > 1:
                    mismatches.append(dict(p=p, word=w, max_zero_run_by_width=
                                            {width: by_width[width]['max_zero_run'] for width in widths}))
                else:
                    runs.add(next(iter(runs_this_word)))
        dies_run_by_p[p] = sorted(runs)
    return dict(width_invariance_mismatches=mismatches, dies_max_zero_run_values_by_p=dies_run_by_p)


def main():
    result = {}
    result['timing_curve'] = timing_curve()
    widths = (16, 20)
    periods = range(6, 11)
    result['sweep_widths'] = widths
    result['sweep_periods'] = list(periods)
    t0 = time.monotonic()
    raw = sweep(periods, widths)
    result['sweep_seconds'] = time.monotonic() - t0
    result['analysis'] = analyze(raw, widths)
    out = HERE / 'width-saturation-and-necklace-sweep.json'
    out.write_text(json.dumps(result, indent=2) + '\n')
    print('wrote', out, flush=True)


if __name__ == '__main__':
    main()
