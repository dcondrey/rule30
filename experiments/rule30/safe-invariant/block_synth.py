"""Synthetic higher-k misses: insert 7j alternating-orbit columns after column a of a late row.

Base: seed 301362 (k = 3, a = 22), row at t = 2400 (= 0 mod 8). The orbit has spatial period 7
on columns >= 2 (asserted on its 7 x 4 time-period-4 columns), so in the space-time diagram the
inserted columns keep every column's left/right neighbour histories, given columns 1..a of the
base stay on the orbit at all later times (b4 = a measured by block_shape.py). The new row is
used as a time-0 row (same drive phase). Writes block_synth_k<k>.json = [row as int].
"""
import json, sys
from block_shape import rows, orbit_cols
def orbit_row(t, n): return sum(((orbit_cols[j if j < 8 else 1 + (j - 1) % 7] >> (t % 8)) & 1) << j for j in range(n))
assert all(orbit_cols[j] & 0xF == orbit_cols[j + 7] & 0xF for j in range(1, 30))  # 0-based index j = column j+1
if __name__ == "__main__":
    BASE, A, T0 = 301362, 22, 2400
    row = rows(BASE, T0 + 1)[T0]
    for k in [int(x) for x in sys.argv[1].split(",")]:
        j = k - 3
        ins = (orbit_row(0, A + 7 * j) >> A)
        new = (row & ((1 << A) - 1)) | (ins << A) | ((row >> A) << (A + 7 * j))
        json.dump([new], open(f"block_synth_k{k}.json", "w"))
        print("k", k, "a", A + 7 * j, "bits", new.bit_length())
