"""Smallest lag-q mismatch rate in the second half of a long sample string, for q up to QMAX.

Usage: uv run --offline --no-project --with numpy python lag_scan.py FILE QMAX
An eventually periodic sequence with period q and preperiod below n/2 has rate 0 at q. Prints the five
lags with the smallest rate, and the rate expected for independent bits of the same density.
"""
import sys
import numpy as np
s = np.frombuffer(open(sys.argv[1]).read().strip().encode(), dtype=np.uint8) - 48
qmax = int(sys.argv[2]); n = len(s); h = s[n // 2:]
rates = np.array([np.mean(h[:-q] != h[q:]) for q in range(1, qmax + 1)])
order = np.argsort(rates)[:5]
dens = h.mean()
print(sys.argv[1], "samples", n, "density", round(float(dens), 4), "iid mismatch", round(float(2 * dens * (1 - dens)), 4))
print("smallest:", [(int(q + 1), round(float(rates[q]), 4)) for q in order])
