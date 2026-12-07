"""Separates two hypotheses for the 11 p=11 words still UNRESOLVED at
width 26 after 90 samples (p11_mismatch_widths_24_26.py): is 90 samples
too few to see the stable cycle (budget-limited, cheap to fix), or is
width 26 itself too narrow to reach a fixed point at all (width-limited,
the thing that would actually motivate a GPU)? Same width, 4x the sample
budget, nothing else changed.
"""
from __future__ import annotations
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAMILY_SEAM = HERE.parent / "family-seam"
sys.path.insert(0, str(FAMILY_SEAM))
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

import survey as sg  # noqa: E402

prior = json.loads((HERE / 'p11-mismatch-widths-24-26.json').read_text())
UNRESOLVED_WORDS = [w for w, by_width in prior['results'].items()
                     if by_width['26']['verdict'] == 'UNRESOLVED']


def main():
    width = 26
    max_samples = 360
    out = {}
    t0 = time.monotonic()
    for word in UNRESOLVED_WORDS:
        bits = [int(c) for c in word]
        out[word] = sg.probe_zero_run(bits, width, max_samples=max_samples)
        print(word, out[word].get('verdict'), out[word].get('max_zero_run'),
              time.monotonic() - t0, flush=True)
    result = dict(width=width, max_samples=max_samples,
                  seconds=time.monotonic() - t0, results=out)
    dest = HERE / 'p11-unresolved-more-samples.json'
    dest.write_text(json.dumps(result, indent=2) + '\n')
    print('wrote', dest, flush=True)


if __name__ == '__main__':
    main()
