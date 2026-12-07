"""Refutation depth of the alternating tail at the actual onsets T = 1..N of the lone seed, two-sided left completion
(the quantity of addendum 1, there computed to T = 200). d(T) = first k > T with x_(-k)(T) = 1 in the left completion
of the actual right half y_T against the phase-matched alternating column, minus T. Prints the running maximum of
d(T) against log2(T), the fair-coin expectation for the longest leading zero run among T independent trials.
Usage: actual_onset_depths.py N [cap]"""
import sys, time
from left_reconstruct import left_row
N = int(sys.argv[1]); cap = int(sys.argv[2]) if len(sys.argv) > 2 else 120
t0 = time.time()
R = 1 << N; rows = []
for t in range(N + 1):
    rows.append(R); R = (R << 1) ^ (R | (R >> 1))
hist = {}; M = 0; records = []; unrefuted = []
for T in range(1, N + 1):
    row = rows[T]; c = (row >> N) & 1
    y = (row >> (N + 1)) & ((1 << T) - 1)          # x_1..x_T as bits 0..T-1
    drive = '01' if c == 0 else '10'
    L = left_row(y, drive, T + cap)
    k = next((k for k in range(T + 1, T + cap + 1) if L[k - 1] == 1), None)
    if k is None:
        unrefuted.append(T); continue
    d = k - T; hist[d] = hist.get(d, 0) + 1
    if d > M: M = d; records.append((T, d))
print(f"onsets 1..{N}, cap {cap}: {time.time() - t0:.0f}s; unrefuted within cap: {unrefuted}")
print(f"depth histogram: {dict(sorted(hist.items()))}")
print(f"records of the running maximum (T, d): {records}")
import math
print("checkpoints X: max_{T<=X} d(T) vs log2(X)+1:", {X: (max(d for T, d in records if T <= X), round(math.log2(X) + 1, 1)) for X in (100, 200, 500, 1000, 2000, 5000, 10000, 20000) if X <= N})
