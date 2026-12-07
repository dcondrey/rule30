"""Even-time column-1 trace rho^0 of the right half-line i >= 1 driven by s(t,0) = t mod 2 from the
empty seed (and random finite seeds), with its locally periodic segments.  Tests the hypothesis
that the near-wall trace is eventually periodic or a cascade of ever-longer periodic stretches
(the analogue of Rule 30's left-edge frame).  Outcome 2026-09-16: period 7 ("1010000") for
k = 2..154 only, then chaotic with short period-5 and period-18 stretches; not eventually
periodic to k = 65536 (p <= 4000); 1 of 60 random seeds of width <= 12 eventually periodic
(p <= 1000) on 4096 symbols."""
import sys
import time

import numpy as np


def right_trace(seed_bits, T):
    """r_t = s(t,1), t = 0..T-1, for the half-line i >= 1 with s(t,0) = t mod 2 and seed on i = 1..len."""
    W = T + len(seed_bits) + 2
    row = np.zeros(W, dtype=np.uint8)
    row[:len(seed_bits)] = seed_bits
    r = np.zeros(T, dtype=np.uint8)
    left = np.empty(W, dtype=np.uint8)
    right = np.zeros(W, dtype=np.uint8)
    for t in range(T):
        r[t] = row[0]
        left[0] = t & 1
        left[1:] = row[:-1]
        right[:-1] = row[1:]
        row = left ^ (row | right)
    return r


def eventual_period(x, pmax):
    n = len(x)
    for p in range(1, pmax + 1):
        mism = np.nonzero(x[:n - p] != x[p:])[0]
        pre = 0 if len(mism) == 0 else int(mism[-1]) + 1
        if pre <= n - 3 * p and pre <= n // 2:
            return p, pre
    return None


def local_segments(rho, pmax, min_periods):
    n = len(rho)
    segs = []
    for p in range(1, pmax):
        eq = rho[:n - p] == rho[p:]
        d = np.diff(np.concatenate([[0], eq.astype(np.int8), [0]]))
        for a, b in zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]):
            if b - a >= min_periods * p:
                segs.append((int(a), int(b + p), p))
    segs.sort(key=lambda s: (s[0], -(s[1] - s[0])))
    keep = []
    for a, b, p in segs:
        if any(a2 <= a and b <= b2 and p2 <= p for a2, b2, p2 in keep):
            continue
        keep.append((a, b, p))
    return sorted(keep)


LOG2T = int(sys.argv[1]) if len(sys.argv) > 1 else 17
t0 = time.time()
rho = right_trace(np.array([], dtype=np.uint8), 1 << LOG2T)[0::2]
print(f"rho^0: {len(rho)} symbols in {time.time() - t0:.1f}s; density {rho.mean():.4f}; "
      f"hard-core {not any(rho[k] and rho[k + 1] for k in range(len(rho) - 1))}")
print("first 96:", "".join(map(str, rho[:96])))
print("eventual period (p <= 4000, preperiod <= half):", eventual_period(rho, 4000))
segs = local_segments(rho, 3000, 8)
print(f"locally periodic segments with >= 8 periods, minimal period, first 40 of {len(segs)}:")
for a, b, p in segs[:40]:
    print(f"  k={a:6d}..{b:6d} p={p:4d} ({(b - a) / p:5.1f} periods) block={''.join(map(str, rho[a:a + min(p, 40)]))}")
longest = max(segs, key=lambda s: s[1] - s[0])
print(f"longest segment: k={longest[0]}..{longest[1]} p={longest[2]}")
rng = np.random.default_rng(1)
per = 0
for _ in range(60):
    w = int(rng.integers(1, 13))
    rr = right_trace(rng.integers(0, 2, size=w, dtype=np.uint8), 8192)[0::2]
    per += eventual_period(rr, 1000) is not None
print(f"random right seeds (60, width <= 12, 4096 symbols): eventually periodic with p <= 1000: {per}")
