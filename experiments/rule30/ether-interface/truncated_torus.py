"""The engineered periodic ether that forces an alternating centre, and what
truncating it to finite support actually costs.

The space-7/time-4 torus is a genuine infinite Rule 30 spacetime whose centre
column is exactly alternating.  So a periodic background CAN hold the centre
column periodic forever: no local or interface algebra forbids it.  This script
verifies that the torus closes, then measures how long a FINITE truncation to N
spatial periods keeps the centre alternating, which is the only thing the
finiteness hypothesis actually buys.

Rule 30:  x(t+1, i) = x(t, i-1) XOR (x(t, i) OR x(t, i+1)).
"""

from __future__ import annotations

TORUS_ROWS = ("0000001", "1000011", "0100110", "1111101")
PERIOD = len(TORUS_ROWS[0])


def step_ring(row):
    n = len(row)
    return tuple(row[(i - 1) % n] ^ (row[i] | row[(i + 1) % n])
                 for i in range(n))


def verify_torus() -> tuple[bool, str]:
    """Check the four rows close cyclically and that column 0 alternates."""
    rows = [tuple(int(ch) for ch in r) for r in TORUS_ROWS]
    for t, r in enumerate(rows):
        got = step_ring(r)
        want = rows[(t + 1) % len(rows)]
        if got != want:
            return False, f"row {t} -> {got} != {want}"
    col = [rows[t][0] for t in range(len(rows))]
    if col != [t % 2 for t in range(len(rows))]:
        return False, f"centre column {col} is not alternating"
    return True, f"closes, centre column {col}, spatial period {PERIOD}"


def step_line(row):
    """One Rule 30 step on a finite row padded with zeros on both sides."""
    padded = (0, 0) + tuple(row) + (0, 0)
    return tuple(padded[i - 1] ^ (padded[i] | padded[i + 1])
                 for i in range(1, len(padded) - 1))


def truncated_run(n_periods: int, steps: int):
    """Tile the torus row `n_periods` times on a zero background, keep the
    centre index aligned with torus column 0 of the middle copy, and return the
    first time the centre column leaves the alternating trace (or None)."""
    base = [int(ch) for ch in TORUS_ROWS[0]]
    row = tuple(base * n_periods)
    centre = (n_periods // 2) * PERIOD
    # step_line pads by one cell on each side per step, so the centre drifts.
    offset = centre
    for t in range(steps):
        if row[offset] != t % 2:
            return t, row
        row = step_line(row)
        offset += 1
    return None, row


def asymmetric_run(left_periods: int, right_periods: int, steps: int):
    """Same tiling, but with independent extents either side of the centre.

    Decides WHICH seam destroys the alternating centre: the left one, whose
    signal travels right at speed 1 because Rule 30 is left-permutive, or the
    right one, whose influence is not permutive.
    """
    base = [int(ch) for ch in TORUS_ROWS[0]]
    row = tuple(base * (left_periods + right_periods))
    offset = left_periods * PERIOD
    for t in range(steps):
        if row[offset] != t % 2:
            return t
        row = step_line(row)
        offset += 1
    return None


def main():
    ok, msg = verify_torus()
    print(f"TORUS {'PASS' if ok else 'FAIL'}: {msg}", flush=True)
    if not ok:
        raise SystemExit(1)

    print("\nfinite truncation to N spatial periods:")
    print(f"{'N':>4} {'width':>7} {'alternating until t':>20} {'t/width':>9}")
    for n in (1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64):
        width = n * PERIOD
        t, _ = truncated_run(n, steps=8 * width + 64)
        ratio = "-" if t is None else f"{t / width:.3f}"
        print(f"{n:>4} {width:>7} {str(t):>20} {ratio:>9}", flush=True)

    print("\nwhich seam kills it (L, R = periods left/right of centre):")
    print(f"{'L':>4} {'R':>4} {'alternating until t':>20} {'7L+1':>6}")
    for L, R in ((2, 2), (2, 8), (2, 32), (2, 128),
                 (8, 2), (8, 8), (8, 32),
                 (32, 2), (32, 8), (32, 32),
                 (64, 2), (64, 64)):
        t = asymmetric_run(L, R, steps=8 * PERIOD * (L + R) + 64)
        print(f"{L:>4} {R:>4} {str(t):>20} {7 * L + 1:>6}", flush=True)


if __name__ == "__main__":
    main()
