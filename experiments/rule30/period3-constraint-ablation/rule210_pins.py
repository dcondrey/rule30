"""Rule 210 under schedule 011 with all pins, only the phase-1 pin, or only the
phase-2 pin: per-row step lifetime L(x) (completed steps before the first
rejected check) against bit_length(x) + 4, every x < 2^NBITS.
Usage: uv run python rule210_pins.py NBITS
"""
import sys

from ablate_py import F, f3

SCHED = (0, 1, 1)


def steps(x, phases, cap=5000):
    for t in range(cap):
        p = t % 3
        c, cn = SCHED[p], SCHED[(p + 1) % 3]
        if p in phases:
            x0 = x & 1
            if f3(210, x0, c, 0) != cn and f3(210, x0, c, 1) != cn:
                return t
        x = F(210, x, c)
    return -2


def main():
    nb = int(sys.argv[1])
    for name, ph in (('both pins', {1, 2}), ('phase-1 pin only', {1}), ('phase-2 pin only', {2})):
        worst, arg, viol = -10 ** 9, 0, 0
        for x in range(1 << nb):
            L = steps(x, ph)
            assert L >= 0, (name, x)
            ex = L - x.bit_length()
            viol += ex > 4
            if ex > worst:
                worst, arg = ex, x
        print(f'Rule 210, {name}: max L(x) - bit_length(x) = {worst} at x={arg}; '
              f'rows with L > n + 4: {viol} of {1 << nb}')


if __name__ == '__main__':
    main()
