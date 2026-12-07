"""Sound finite-width relation, with an arbitrary exterior cell at every time.

Bit 0 is column 1. States are even-time rows just after observing rho=1.
G prescribes subsequent samples 001; E prescribes 0000100001.
"""
from __future__ import annotations
import argparse
import json
import sys
import time
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True


def micro(rows, phase, width, rule=30):
    top = np.uint32(1 << (width-1))
    mask = np.uint32((1 << width)-1)
    if rule == 30:
        nxt = (((rows << 1) | phase) ^ (rows | (rows >> 1))) & mask
        branching = (rows & top) == 0
    else:
        nxt = (((rows << 1) | phase) ^ (rows >> 1)) & mask
        branching = np.ones(len(rows), dtype=bool)
    return np.unique(np.concatenate((nxt, nxt[branching] ^ top)))


def block(rows, word, width, rule=30):
    for bit in word:
        rows = micro(micro(rows, 0, width, rule), 1, width, rule)
        rows = rows[(rows & 1) == int(bit)]
        if not len(rows):
            break
    return rows


def fixed_point(width, word, rule=30):
    rows = np.arange(1, 1 << width, 2, dtype=np.uint32)
    counts = [len(rows)]
    while True:
        nxt = block(rows, word, width, rule)
        assert np.all(np.isin(nxt, rows, assume_unique=True))
        counts.append(len(nxt))
        if np.array_equal(nxt, rows):
            return rows, counts
        rows = nxt


def run(width, rule):
    start = time.monotonic()
    rows, counts = fixed_point(width, '001', rule)
    filename = f'strip-w{width}-r{rule}-sinf.txt'
    (HERE / filename).write_text(''.join(f'{int(r)}\n' for r in rows))
    excursion = block(rows, '0000100001', width, rule)
    after = [len(excursion)]
    # At most 64 blocks: sufficient to see extinction or a stable set here;
    # this trajectory need not be nested until it lies inside S_inf.
    seen = {excursion.tobytes(): 0}
    cycle = None
    for m in range(1,65):
        excursion = block(excursion, '001', width, rule)
        after.append(len(excursion))
        key = excursion.tobytes()
        if key in seen:
            cycle = [seen[key], m]
            break
        seen[key] = m
    out = dict(width=width, rule=rule, gap2_counts=counts,
               stabilized_after_blocks=len(counts)-2, sinf_file=filename,
               excursion_then_gap2_counts=after, repeated_set_indices=cycle,
               seconds=time.monotonic()-start)
    if len(rows) <= 256:
        out['sinf_column1_first'] = [format(int(r),f'0{width}b')[::-1] for r in rows]
    (HERE / f'strip-w{width}-r{rule}.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out),flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--widths', type=int, nargs='+', default=[8,12,16,20])
    parser.add_argument('--rule', type=int, choices=[30,90], default=30)
    args = parser.parse_args()
    for width in args.widths:
        run(width,args.rule)

if __name__ == '__main__':
    main()
