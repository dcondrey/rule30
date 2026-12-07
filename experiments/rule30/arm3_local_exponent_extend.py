"""Row 12 (Arm 3) local follow-up: extend the exponent-fit calibration well
past n=4031 without the sealed WASM tournament. Same two candidates as
RESULTS-arm3-run1.md (naive byte-array, bit-parallel bigint), same fit
methodology (log-log power law over fuel/wall-time vs n). This measures the
two KNOWN algorithms further; it is not a search for a new one and does not
touch the n>=10**6 decision bands from the pre-registration, which need the
sealed tournament's fair-comparison harness, not this script.
"""
import sys
import time
import json


def bit_parallel_center(n: int) -> int:
    off = n + 2
    row = 1 << off
    ones = 0
    for _ in range(n):
        ones += (row >> off) & 1
        row = (row << 1) ^ (row | (row >> 1))
    return ones


def naive_center(n: int) -> int:
    width = 2 * (n + 2) + 1
    center = n + 2
    row = bytearray(width)
    row[center] = 1
    ones = 0
    for _ in range(n):
        ones += row[center]
        new = bytearray(width)
        for x in range(1, width - 1):
            l = row[x - 1]
            c = row[x]
            r = row[x + 1]
            new[x] = l ^ (c | r)
        row = new
    return ones


def time_it(fn, n, repeats=1):
    best = None
    result = None
    for _ in range(repeats):
        t0 = time.perf_counter()
        result = fn(n)
        dt = time.perf_counter() - t0
        best = dt if best is None else min(best, dt)
    return best, result


def fit_exponent(ns, ts):
    import math
    xs = [math.log(n) for n in ns]
    ys = [math.log(t) for t in ts]
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    slope = num / den
    intercept = my - slope * mx
    # R^2
    ss_res = sum((y - (slope * x + intercept)) ** 2 for x, y in zip(xs, ys))
    ss_tot = sum((y - my) ** 2 for y in ys)
    r2 = 1 - ss_res / ss_tot if ss_tot else 1.0
    return slope, r2


def main():
    naive_ns = [531, 1031, 2031, 4031, 8031]
    bp_ns = [531, 1031, 2031, 4031, 8031, 16031, 32031, 64031, 128031, 256031, 512031, 1000031]

    print("bit-parallel (bigint), best-of-3 wall time:", file=sys.stderr)
    bp_rows = []
    for n in bp_ns:
        dt, ones = time_it(bit_parallel_center, n, repeats=3)
        bp_rows.append({"n": n, "seconds": dt, "ones": ones})
        print(f"  n={n:>8} t={dt:.6f}s ones={ones}", file=sys.stderr)

    print("naive byte-array, best-of-2 wall time (capped: O(n^2) python-level loop):", file=sys.stderr)
    naive_rows = []
    for n in naive_ns:
        dt, ones = time_it(naive_center, n, repeats=2)
        naive_rows.append({"n": n, "seconds": dt, "ones": ones})
        print(f"  n={n:>8} t={dt:.6f}s ones={ones}", file=sys.stderr)

    bp_slope, bp_r2 = fit_exponent([r["n"] for r in bp_rows], [r["seconds"] for r in bp_rows])
    bp_slope_tail, bp_r2_tail = fit_exponent(
        [r["n"] for r in bp_rows[-4:]], [r["seconds"] for r in bp_rows[-4:]]
    )
    naive_slope, naive_r2 = fit_exponent([r["n"] for r in naive_rows], [r["seconds"] for r in naive_rows])

    out = {
        "bit_parallel": bp_rows,
        "naive": naive_rows,
        "bit_parallel_fit_all": {"alpha_hat": bp_slope, "r2": bp_r2},
        "bit_parallel_fit_tail4": {"alpha_hat": bp_slope_tail, "r2": bp_r2_tail},
        "naive_fit_all": {"alpha_hat": naive_slope, "r2": naive_r2},
    }
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
