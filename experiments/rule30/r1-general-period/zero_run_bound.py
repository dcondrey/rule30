"""General-period analogue of the p=2 "five-zero theorem" (rho avoids 00000).

For a period-p centre word (a list of bits, length p, at least one 0 and one
1), generalize rho: sample column 1 at every time whose centre bit is 0, in
increasing time order. Ask: over an arbitrary (finite, sufficiently wide)
initial right row, what is the longest run of consecutive zero rho-samples
achievable?

This is an EXACT, exhaustive computation (every possible initial right row
up to a chosen width N is enumerated), the same style as
RESULTS-RIGHT-FILTERED-MORTALITY.md section 1's "second integer
implementation evaluates all 512 assignments", generalized from a fixed
9-cell light cone to an arbitrary width N. It is not the strip method's
sound-but-lossy over-approximation (see strip_general_p.py in this
directory for that): this script assumes a free/arbitrary but FINITE-width
initial row, exactly the same assumption as
experiments/rule30/p1-period2-invariant/right_trace_forbidden.numeric_rho's
`realized_language`. As there, this is exact for any width, and the
achievable-max-run is monotone non-decreasing in width by the standard
light-cone/prefix-extension argument, so a stabilized value over increasing
widths is good (not yet asymptotic-strength) evidence for the true bound.

This is a NEW script generalizing numeric_rho's convention (`time & 1` as
the period-2 centre bit and boundary), not an edit of the frozen file.
"""
from __future__ import annotations
import argparse
import json
import time as time_module
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def max_zero_run(centre_word, width, time_steps, rule=30):
    """Exhaustive: enumerate all 2**width initial right rows (columns
    1..width, exterior assumed 0 -- valid as long as width exceeds the
    light cone of time_steps), drive Rule 30 (or 90) at column 0 with the
    given period-p centre word, sample column 1 whenever the centre bit is
    0, and return (max run of consecutive zero samples seen anywhere,
    the total number of samples taken per seed, the count of distinct
    sample-sequences realized [small width only]).
    """
    p = len(centre_word)
    n_states = 1 << width
    dtype = np.uint32 if width <= 32 else np.uint64
    rows = np.arange(n_states, dtype=dtype)
    mask = dtype(n_states - 1)
    top = dtype(1 << (width - 1))

    run_len = np.zeros(n_states, dtype=np.int32)
    max_run = np.zeros(n_states, dtype=np.int32)
    n_samples = 0
    for t in range(time_steps):
        b = centre_word[t % p]
        if b == 0:
            n_samples += 1
            sample_is_zero = (rows & 1) == 0
            run_len = np.where(sample_is_zero, run_len + 1, 0)
            max_run = np.maximum(max_run, run_len)
        boundary = dtype(b)
        if rule == 30:
            rows = (((rows << 1) | boundary) ^ (rows | (rows >> 1))) & mask
        else:
            rows = (((rows << 1) | boundary) ^ (rows >> 1)) & mask
    return dict(max_run=int(max_run.max()), n_samples=n_samples,
                width=width, time_steps=time_steps)


def sufficient_time_steps(centre_word, n_samples_wanted):
    """Smallest T such that the word emits >= n_samples_wanted zero-phase
    samples within T time steps (starting at t=0)."""
    p = len(centre_word)
    count = 0
    for t in range(10 * p * (n_samples_wanted + 2) + 10):
        if centre_word[t % p] == 0:
            count += 1
            if count >= n_samples_wanted:
                return t + 1
    raise RuntimeError("centre word never produces enough zero samples")


def scan_word(centre_word, n_samples_wanted, widths, rule=30):
    T = sufficient_time_steps(centre_word, n_samples_wanted)
    out = {'centre_word': ''.join(map(str, centre_word)), 'period': len(centre_word),
           'rule': rule, 'time_steps_for_target_samples': T, 'rows': []}
    for w in widths:
        if w < T + 1:
            continue
        t0 = time_module.time()
        r = max_zero_run(centre_word, w, T, rule)
        r['seconds'] = round(time_module.time() - t0, 2)
        out['rows'].append(r)
        print(out['centre_word'], r, flush=True)
    return out


WORDS = {
    2: ['01', '10'],
    3: ['001', '010', '100', '011', '101', '110'],
    4: ['0001', '0010', '0100', '1000', '0011', '0110', '1100', '1001', '0101', '1010', '0111', '1011', '1101', '1110'],
    5: ['00001', '00010', '00100', '01000', '10000', '00011', '00110', '01100', '11000', '10001',
        '00101', '01010', '10100', '01001', '10010'],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--periods', type=int, nargs='+', default=[2, 3, 4])
    ap.add_argument('--n-samples', type=int, default=6)
    ap.add_argument('--widths', type=int, nargs='+', default=[16, 18, 20, 22, 24])
    ap.add_argument('--rule', type=int, default=30, choices=[30, 90])
    ap.add_argument('--words', type=str, nargs='*', default=None,
                     help='override: explicit bit strings, e.g. 001 011')
    args = ap.parse_args()

    results = {}
    if args.words:
        words = [[int(c) for c in w] for w in args.words]
    else:
        words = []
        for p in args.periods:
            for w in WORDS.get(p, []):
                words.append([int(c) for c in w])

    for cw in words:
        key = ''.join(map(str, cw))
        print(f"=== centre word {key} (period {len(cw)}) ===", flush=True)
        results[key] = scan_word(cw, args.n_samples, args.widths, args.rule)

    outfile = HERE / f"zero-run-results-rule{args.rule}.json"
    outfile.write_text(json.dumps(results, indent=2) + '\n')
    print("wrote", outfile)


if __name__ == '__main__':
    main()
