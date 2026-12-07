"""Late near-wall block of seeds: time-periodic leading columns and their space-time pattern.

For seed R, at late times t = 0 mod 4 in [2400, 2800): b8(t) = (first column j with
x_j(t) != x_j(t+8)) - 1, likewise b4 for t+4. Prints min/max over t, the 8 rows of columns
1..b+12 at the first sampled time, and the first column where the seed's row differs from the
alternating periodic orbit (block_orbit_P8.json) at matching time phase mod 4.
"""
import json, sys
from cycle_closure import block
orbit_cols = [x[0] for x in json.load(open("block_orbit_P8.json"))["cols_by_depth"]]
def orbit_row(t, n): return sum(((orbit_cols[j] >> (t % 8)) & 1) << j for j in range(n))
def rows(R, T):
    row = R; out = []
    for t in range(T):
        out.append(row)
        row = (((row << 1) | (0, 1, 1, 1)[t % 4]) ^ (row | (row >> 1))) & ((1 << (R.bit_length() + t + 3)) - 1)
    return out
def first_diff(a, b):
    d = a ^ b
    return (d & -d).bit_length()  # 1-based column of first difference
def shape(R, lo=2400, hi=2800):
    rs = rows(R, hi + 9)
    b8 = [first_diff(rs[t], rs[t + 8]) - 1 for t in range(lo, hi, 4)]
    b4 = [first_diff(rs[t], rs[t + 4]) - 1 for t in range(lo, hi, 4)]
    orb = [first_diff(rs[t], orbit_row(t, 40)) - 1 for t in range(lo, hi, 4)]
    return dict(R=R, b8_min=min(b8), b8_max=max(b8), b4_min=min(b4), b4_max=max(b4),
                orbit_agree_min=min(orb), orbit_agree_max=max(orb), rs=rs, lo=lo)
if __name__ == "__main__":
    seeds = [int(x) for x in sys.argv[1].split(",")]
    for R in seeds:
        s = shape(R); n = s["b8_min"] + 12
        print({k: v for k, v in s.items() if k not in ("rs", "lo")})
        for t in range(s["lo"], s["lo"] + 8):
            print("  t%8=" + str(t % 8), "".join(str((s["rs"][t] >> j) & 1) for j in range(n)))
