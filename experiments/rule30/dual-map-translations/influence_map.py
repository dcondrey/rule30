"""Which free tail cells influence x_1 at each zero time, for a fixed prefix under a periodic drive.

With cells 1..n fixed to u and cells n+1..n+FREE free, x_1(t) is a Boolean
function of the free cells (bit-sliced).  Cell j influences it iff swapping the
two halves of the truth table along variable j changes it.  Prints, per zero
time t, the list of influencing cells (absolute indices).

Run:  uv run --no-project python influence_map.py DRIVE PREFIX [FREE]
"""
import sys
from shielding_zero_set import masks

drive = [int(ch) for ch in sys.argv[1]]
u = sys.argv[2]
FREE = int(sys.argv[3]) if len(sys.argv) > 3 else 22
n = len(u)
full, fm = masks(FREE)
low = [full ^ m for m in fm]          # positions where variable j is 0


def depends(f, j):
    sh = 1 << j
    swapped = ((f >> sh) & low[j]) | ((f & low[j]) << sh)
    return f != swapped


cells = [full if ch == "1" else 0 for ch in u] + list(fm)
horizon = len(cells) - 1
for t in range(horizon + 1):
    if drive[t % len(drive)] == 0:
        f = cells[0]
        inf = [n + 1 + j for j in range(FREE) if depends(f, j)]
        print(f"t={t:3d} zero time: influencing cells {inf if inf else 'none'}", flush=True)
    if t == horizon:
        break
    b = full if drive[t % len(drive)] else 0
    cells = [(b if i == 0 else cells[i - 1]) ^ (cells[i] | cells[i + 1]) for i in range(len(cells) - 1)]
