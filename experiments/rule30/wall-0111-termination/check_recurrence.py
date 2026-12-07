"""Solver-free lower bound on M_n from a prefix recurrence on a real orbit.

Usage: uv run --offline --no-project python -B check_recurrence.py [SEED=12002928] [K1=66] [K2=122]
If the L-prefix of G^K1(y) equals that of G^K2(y) and some block in [K1, K2) has x_1 = 1, the prefixes
between form a closed walk of length n = K2 - K1 through a bad state in the window-L graph, so
STRIP(n, L) is satisfiable and M_n > L. Reports the longest common prefix L and the bad blocks.
Writes check_recurrence.json.
"""
import json
import sys

from wlib import G

y = int(sys.argv[1]) if len(sys.argv) > 1 else 12002928
k1 = int(sys.argv[2]) if len(sys.argv) > 2 else 66
k2 = int(sys.argv[3]) if len(sys.argv) > 3 else 122
rows, z = [], y
for k in range(k2 + 1):
    rows.append(z)
    z = G(z)
a, b = rows[k1], rows[k2]
L = ((a ^ b) & -(a ^ b)).bit_length() - 1 if a != b else min(a.bit_length(), b.bit_length())
bad = [k for k in range(k1, k2) if rows[k] & 1]
out = {"seed": y, "K1": k1, "K2": k2, "n": k2 - k1, "common_prefix_L": L, "bad_blocks_between": bad,
       "lower_bound": "M_%d >= %d" % (k2 - k1, L + 1) if bad else None}
json.dump(out, open("check_recurrence.json", "w"), indent=1)
print(out)
