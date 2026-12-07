"""Full raw per-word max_zero_run/verdict for every period-11 necklace
word, at width 26 with a 360-sample budget (both validated sufficient in
p11_mismatch_widths_24_26.py / p11_unresolved_more_samples.py this
session). Companion to raw_necklace_sweep_p3_10.py, needed for the same
reason: no raw word -> result mapping was persisted by the saturation
checks, only deduplicated analysis.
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
    width = 26
    max_samples = 360
    words = [bits for bits in product([0, 1], repeat=p)
             if not all(b == 0 for b in bits) and not all(b == 1 for b in bits)]
    out = {}
    t0 = time.monotonic()
    for i, bits in enumerate(words):
        w = ''.join(map(str, bits))
        out[w] = sg.probe_zero_run(list(bits), width, max_samples=max_samples)
        if i % 200 == 0:
            print(f'{i}/{len(words)} {time.monotonic() - t0:.1f}s', flush=True)
    result = dict(p=p, width=width, max_samples=max_samples,
                  seconds=time.monotonic() - t0, results=out)
    dest = HERE / 'raw-necklace-sweep-p11.json'
    dest.write_text(json.dumps(result, indent=2) + '\n')
    print('wrote', dest, flush=True)


if __name__ == '__main__':
    main()
