"""Full raw per-word max_zero_run/verdict for every period-p necklace word,
p=3..10, at width 20 (validated sufficient for this range in
width_saturation_and_necklace_sweep.py section 3: the 27 width-16/20
mismatches agreed at 20, 22, 24, 26 with no further movement).

width_saturation_and_necklace_sweep.py only persisted a deduplicated
analysis, not the raw word -> result mapping needed to look for a
closed-form pattern over the general necklace population. This fills
that gap without recomputing anything already validated: just re-runs at
the one width already shown sufficient, and saves everything.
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


def necklace_word(bits):
    return ''.join(map(str, bits))


def main():
    width = 20
    out = {}
    t0 = time.monotonic()
    for p in range(3, 11):
        words = [bits for bits in product([0, 1], repeat=p)
                 if not all(b == 0 for b in bits) and not all(b == 1 for b in bits)]
        per_period = {}
        for bits in words:
            w = necklace_word(bits)
            per_period[w] = sg.probe_zero_run(list(bits), width)
        out[p] = per_period
        print(f'p={p} done, {len(words)} words, {time.monotonic() - t0:.1f}s', flush=True)
    result = dict(width=width, seconds=time.monotonic() - t0, results=out)
    dest = HERE / 'raw-necklace-sweep-p3-10.json'
    dest.write_text(json.dumps(result, indent=2) + '\n')
    print('wrote', dest, flush=True)


if __name__ == '__main__':
    main()
