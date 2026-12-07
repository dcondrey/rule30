"""Zero-set shielding: is the response on the drive's zero set tail-independent from some prefix on?

The Baire argument (see RESULTS.md section 2) applies to the response read on
the zero set Z(c) only, so the necessary condition is: some cylinder [u] on
which x_1(t) is the same for every tail at every zero time t.  Applied inside
every cylinder, the condition strengthens to: every prefix v extends to such
a u.  For each prefix u of length n and a free tail of FREE cells, the script
records the last zero time within the horizon n+FREE-1 at which x_1 takes both
values over the tail (L(u) = -1 if none), and prints, per n, the number of
prefixes with no undetermined zero time at all and the largest final run of
determined zero times, (horizon - L(u)) over u.  A prefix whose final run is
short is breached up to the horizon; a prefix whose final run is long is a
candidate shield to re-test wider.

Run:  uv run --no-project python shielding_zero_set.py [FREE] [MAXN]
"""
import itertools
import sys

DRIVES = ("01", "001", "011", "0111", "01111111", "1111111110")


def masks(free):
    n = 1 << free
    full = (1 << n) - 1
    out = []
    for i in range(free):
        block = ((1 << (1 << i)) - 1) << (1 << i)
        m, size = block, 1 << (i + 1)
        while size < n:
            m |= m << size
            size <<= 1
        out.append(m)
    return full, out


def last_undetermined_zero_time(drive, prefix, full, free_masks):
    cells = [full if b else 0 for b in prefix] + list(free_masks)
    horizon = len(cells) - 1
    last = -1
    for t in range(horizon + 1):
        if drive[t % len(drive)] == 0 and cells[0] not in (0, full):
            last = t
        if t == horizon:
            break
        b = full if drive[t % len(drive)] else 0
        cells = [(b if i == 0 else cells[i - 1]) ^ (cells[i] | cells[i + 1]) for i in range(len(cells) - 1)]
    return last, horizon


if __name__ == "__main__":
    FREE = int(sys.argv[1]) if len(sys.argv) > 1 else 18
    MAXN = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    full, fm = masks(FREE)
    for d in DRIVES:
        drive = [int(ch) for ch in d]
        print(f"drive {d} (FREE={FREE}): n, horizon, prefixes with no undetermined zero time, max final determined run, its prefixes")
        for n in range(1, MAXN + 1):
            none, best, bestu = 0, -1, []
            for u in itertools.product((0, 1), repeat=n):
                last, horizon = last_undetermined_zero_time(drive, u, full, fm)
                if last < 0:
                    none += 1
                run = horizon - last
                if run > best:
                    best, bestu = run, ["".join(map(str, u))]
                elif run == best:
                    bestu.append("".join(map(str, u)))
            print(f"  {n:2d} {horizon:3d}  none={none:4d}  maxrun={best:3d}  {' '.join(bestu[:5])}{' ...' if len(bestu) > 5 else ''}", flush=True)
