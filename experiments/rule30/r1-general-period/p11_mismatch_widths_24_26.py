"""Follow-up to p11_saturation_check.py: does the p=11 width-20-vs-22
disagreement (31 of 2046 words) settle by width 24 or 26, the way the
p<=10 mismatches settled by 22 (see mismatch_widths_2224_26.py), or does
the required width keep rising past 22?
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

MISMATCH_WORDS = [w['word'] for w in json.loads(
    (HERE / 'p11-saturation-check.json').read_text())['mismatches']]


def main():
    widths = (24, 26)
    out = {}
    t0 = time.monotonic()
    for word in MISMATCH_WORDS:
        bits = [int(c) for c in word]
        out[word] = {width: sg.probe_zero_run(bits, width) for width in widths}
        print(word, {w: out[word][w].get('verdict') for w in widths},
              {w: out[word][w].get('max_zero_run') for w in widths},
              time.monotonic() - t0, flush=True)
    result = dict(widths=widths, seconds=time.monotonic() - t0, results=out)
    dest = HERE / 'p11-mismatch-widths-24-26.json'
    dest.write_text(json.dumps(result, indent=2) + '\n')
    print('wrote', dest, flush=True)


if __name__ == '__main__':
    main()
