"""Does saturation still hold at width 22 for p=11, or has the required
width moved past what width_saturation_and_necklace_sweep.py measured for
p<=10? Full necklace sweep, widths 20 and 22 only.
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


def main():
    p = 11
    widths = (20, 22)
    words = [bits for bits in product([0, 1], repeat=p)
             if not all(b == 0 for b in bits) and not all(b == 1 for b in bits)]
    t0 = time.monotonic()
    mismatches = []
    for bits in words:
        w = ''.join(map(str, bits))
        by_width = {width: sg.probe_zero_run(list(bits), width) for width in widths}
        verdicts = {width: by_width[width]['verdict'] for width in widths}
        if len(set(verdicts.values())) > 1:
            mismatches.append(dict(word=w, verdicts=verdicts))
            continue
        v = next(iter(verdicts.values()))
        if v == 'DIES':
            runs = {by_width[width]['max_zero_run'] for width in widths}
            if len(runs) > 1:
                mismatches.append(dict(word=w, max_zero_run_by_width=
                                        {width: by_width[width]['max_zero_run'] for width in widths}))
    result = dict(p=p, widths=widths, words_checked=len(words),
                  mismatches=mismatches, seconds=time.monotonic() - t0)
    dest = HERE / 'p11-saturation-check.json'
    dest.write_text(json.dumps(result, indent=2) + '\n')
    print('mismatches:', len(mismatches), 'of', len(words), flush=True)
    print('wrote', dest, flush=True)


if __name__ == '__main__':
    main()
