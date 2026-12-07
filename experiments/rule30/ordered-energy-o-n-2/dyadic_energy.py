"""Dyadic tree energy H_k of the Rule 30 seed, shells k = 8..28.

E_(k,j) is the sum of squared aligned block sums of length 2^j over shell k,
H_k = sum_(j<=k) E_(k,j). H_k/N^2 -> 0 is equivalent to P2, and
M_k^2 <= (k+1) H_k is proved, so this is the quantity the ordered-energy node's
target is about. The published table in RESULTS-p2-time-index-walsh.md stops at
k=20, even k only.

The shell is read in chunks of 2^CHUNK bits. Every aligned block of length at
most 2^CHUNK lies inside one chunk, so its square is accumulated there; the
chunk totals are then folded for the longer blocks. Exact integer arithmetic
throughout, and memory stays near one chunk regardless of k.

Control: the published H_k at k = 8, 10, ..., 20 must reappear exactly, from
this code over the same payload. The payload alignment is re-derived against
regenerated centre-column bits on every run rather than inherited.

Finite measurement over k <= 28. Nothing here bounds H_k asymptotically.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
RULE30 = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RULE30))

from center_column import center_column
from p2_cross_science_explore import SOURCE

OFFSET, ORDER = 239, 'big'
CHUNK = 22
PUBLISHED = {8: 1768, 10: 10256, 12: 54856, 14: 291952, 16: 1230080,
             18: 3907312, 20: 23676184}


def check_alignment(bits=8192):
    reference = np.frombuffer(center_column(bits), dtype=np.uint8)
    blob = np.memmap(SOURCE, dtype=np.uint8, mode='r')
    got = np.unpackbits(blob[OFFSET:OFFSET + bits // 8], bitorder=ORDER)
    if not np.array_equal(reference, got):
        raise SystemExit('payload alignment failed at offset %d %s' % (OFFSET, ORDER))


def level_energies(k):
    """E_(k,j) for j = 0..k as exact Python ints."""
    blob = np.memmap(SOURCE, dtype=np.uint8, mode='r')[OFFSET:]
    n = 1 << k
    chunk = 1 << min(CHUNK, k)
    inner = min(CHUNK, k)
    energy = [0] * (k + 1)
    totals = []
    for start in range(n, 2 * n, chunk):
        bits = np.unpackbits(blob[start // 8:(start + chunk) // 8], bitorder=ORDER)
        s = (1 - 2 * bits.astype(np.int64))
        for j in range(inner + 1):
            energy[j] += int(np.dot(s, s))
            if j < inner:
                s = s[0::2] + s[1::2]
        totals.append(int(s[0]))
    s = totals
    for j in range(inner + 1, k + 1):
        s = [s[i] + s[i + 1] for i in range(0, len(s), 2)]
        energy[j] = sum(v * v for v in s)
    return energy


def main(kmin, kmax):
    t0 = time.monotonic()
    check_alignment()
    rows = []
    for k in range(kmin, kmax + 1):
        e = level_energies(k)
        n = 1 << k
        h = sum(e)
        jmax = max(range(k + 1), key=lambda j: e[j])
        rows.append({'k': k, 'N': n, 'H_k': h,
                     'H_over_N': round(h / n, 4),
                     'H_over_k1_N': round(h / ((k + 1) * n), 4),
                     'H_over_N2': float('%.4g' % (h / n / n)),
                     'max_j_E': e[jmax], 'argmax_j': jmax,
                     'max_E_over_N2': float('%.4g' % (e[jmax] / n / n))})
    control = {k: next(r['H_k'] for r in rows if r['k'] == k) == v
               for k, v in PUBLISHED.items() if kmin <= k <= kmax}
    if not all(control.values()):
        raise SystemExit('CONTROL FAILED against the published table: %s' % control)
    print(json.dumps({
        'alignment_reverified_bits': 8192,
        'control_reproduces_published_H_k': control,
        'rows': rows,
        'seconds': round(time.monotonic() - t0, 1),
        'scope': ('Exact H_k and E_(k,j) on the seed for shells %d <= k <= %d. Finite data; '
                  'no bound H_k = O(N^(2-eps)) is proved or refuted, and nothing is '
                  'extrapolated past k = %d.' % (kmin, kmax, kmax)),
    }, indent=1))


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8,
         int(sys.argv[2]) if len(sys.argv) > 2 else 28)
