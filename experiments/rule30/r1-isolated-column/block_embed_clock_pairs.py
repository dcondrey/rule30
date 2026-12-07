"""Replay all ten unordered clock-phase code pairs against Rule 150.

Rule150 is conjugate to itself by bit complement, so swapping the two
codewords preserves the embedding question. All eight macro triples are
tested for each unordered pair. Failure witnesses use frozen ladder FWD.
"""
from __future__ import annotations

import itertools
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from block_embed_sat import FWD


def main():
    clocks = [7, 19, 123, 18, 126]
    out = []
    for left, right in itertools.combinations(clocks, 2):
        codes = [tuple((v >> (i % 8)) & 1 for i in range(40)) for v in (left, right)]
        failures = []
        for a, b, c in itertools.product((0, 1), repeat=3):
            row = list(codes[a] + codes[b] + codes[c])
            for _ in range(40):
                row = [FWD[30](*row[i:i+3]) for i in range(len(row)-2)]
            target = codes[a ^ b ^ c]
            bad = [i for i, (actual, expected) in enumerate(zip(row, target)) if actual != expected]
            if bad:
                failures.append({'macro_triple': [a, b, c],
                                 'first_bad_output_offset': bad[0],
                                 'actual': row[bad[0]], 'expected': target[bad[0]],
                                 'mismatch_count': len(bad)})
        assert len(failures) == 6
        out.append({'clock_pair': [left, right], 'status': 'FAILED',
                    'macro_triples': 8, 'failures': failures})
    report = {'scope': 'ten pairs from one five-cycle only; no general embedding exclusion',
              'frozen_FWD_cells_checked': 10*8*(2*40*40-40), 'pairs': out}
    path = Path(__file__).resolve().with_name('block_embed_rule150_clock_pairs.json')
    path.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'pairs': len(out), 'macro_triples': 80,
                      'failed_macro_triples': 60,
                      'frozen_FWD_cells_checked': report['frozen_FWD_cells_checked']}))


if __name__ == '__main__':
    main()
