"""Follow-up to width_saturation_and_necklace_sweep.py: the 27 words whose
verdict or max_zero_run moved between width 16 and 20 (all in the sound
monotone direction: coarser width never finds MORE contradiction than a
finer one). Does the value settle by width 24, matching the isolated-one
family's saturation point, or is it still moving at 26?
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

MISMATCH_WORDS = [
    '00110111', '01101110', '01110011', '10011011', '10111001',
    '11001101', '11011100', '11100110',
    '011011111', '011111011', '101101111', '101111101', '110110111',
    '110111110', '111011011', '111101101', '111110110',
    '0001100101', '0010100011', '0011001010', '0100011001', '0101000110',
    '0110010100', '1000110010', '1001010001', '1010001100', '1100101000',
]


def main():
    widths = (22, 24, 26)
    out = {}
    t0 = time.monotonic()
    for word in MISMATCH_WORDS:
        bits = [int(c) for c in word]
        out[word] = {width: sg.probe_zero_run(bits, width) for width in widths}
        print(word, {w: out[word][w].get('verdict') for w in widths},
              {w: out[word][w].get('max_zero_run') for w in widths}, flush=True)
    result = dict(widths=widths, seconds=time.monotonic() - t0, results=out)
    dest = HERE / 'mismatch-words-widths-22-24-26.json'
    dest.write_text(json.dumps(result, indent=2) + '\n')
    print('wrote', dest, flush=True)


if __name__ == '__main__':
    main()
