"""Exact deep check of a response word's rigidity by big-int bit-slicing.

Tails: cells 1..FREE all free (2^FREE assignments, one bit each).  The set of
tails realising the response word w on the first K0 zero times is a mask;
x_1 at each later zero time is single-valued on the mask or not (exact for
zero times t <= FREE-1).

Run:  uv run --no-project python rigid_bitsliced.py DRIVE WORD [FREE]
"""
import sys
from shielding_zero_set import masks

drive = [int(ch) for ch in sys.argv[1]]
w = sys.argv[2]
FREE = int(sys.argv[3]) if len(sys.argv) > 3 else 27
p = len(drive)
full, fm = masks(FREE)
cells = list(fm)
horizon = len(cells) - 1
sel = full
j = 0
out = []
for t in range(horizon + 1):
    if drive[t % p] == 0:
        if j < len(w):
            sel &= cells[0] if w[j] == "1" else (full ^ cells[0])
            j += 1
        else:
            v = cells[0] & sel
            out.append((t, "0" if v == 0 else "1" if v == sel else "BOTH"))
    if t == horizon:
        break
    b = full if drive[t % p] else 0
    cells = [(b if i == 0 else cells[i - 1]) ^ (cells[i] | cells[i + 1]) for i in range(len(cells) - 1)]
print(f"drive {sys.argv[1]} word {w}: tails realising it = {bin(sel).count('1')} of 2^{FREE}; continuation at zero times (exact to t={horizon}):")
print("  " + " ".join(f"{t}:{v}" for t, v in out))
