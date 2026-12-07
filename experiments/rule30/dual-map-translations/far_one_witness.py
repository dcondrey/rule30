"""Does a single far one in the tail change the zero-set response, for every short prefix?

For each prefix u (length <= MAXN) and each m in n+1..n+MSPAN, compare the
zero-time responses of the finite rows  u 0^inf  and  u 0^(m-n-1) 1 0^inf
under the drive, through time 2m + 40 (exact finite-row simulation).  A
differing zero time witnesses that [u] is not a zero-set shield.  Prints, per
n, the number of prefixes with no witness among the m tested, and the largest
first-witness delay (first differing zero time minus m) over all (u, m).

Run:  uv run --no-project python far_one_witness.py DRIVE [MAXN] [MSPAN]
"""
import itertools
import sys

drive = [int(ch) for ch in sys.argv[1]]
MAXN = int(sys.argv[2]) if len(sys.argv) > 2 else 10
MSPAN = int(sys.argv[3]) if len(sys.argv) > 3 else 24


def responses(row, T):
    """x_1 at zero times through T for a finite right row (list, cell i at index i-1)."""
    row = list(row) + [0] * (T + 3)
    out = []
    for t in range(T):
        if drive[t % len(drive)] == 0:
            out.append(row[0])
        b = drive[t % len(drive)]
        row = [(b if i == 0 else row[i - 1]) ^ (row[i] | row[i + 1]) for i in range(len(row) - 1)]
    return out


for n in range(1, MAXN + 1):
    no_witness, worst, missing = 0, -1, []
    for u in itertools.product((0, 1), repeat=n):
        base = responses(list(u), 3 * (n + MSPAN) + 60)
        found = False
        for m in range(n + 1, n + MSPAN + 1):
            row = list(u) + [0] * (m - n - 1) + [1]
            T = 3 * m + 60
            alt = responses(row, T)
            zt = [t for t in range(T) if drive[t % len(drive)] == 0]
            diff = [zt[k] for k in range(len(alt)) if alt[k] != base[k]]
            if diff:
                found = True
                worst = max(worst, diff[0] - m)
        if not found:
            no_witness += 1
            missing.append(''.join(map(str, u)))
    print(f"n={n:2d}: prefixes without a far-one witness = {no_witness:4d} of {1 << n}; max first-witness delay (t - m) = {worst}; {' '.join(missing[:8])}", flush=True)
