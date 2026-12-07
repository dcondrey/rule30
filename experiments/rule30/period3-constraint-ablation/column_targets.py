"""Drive the Rule 30 left half by the centre word (011)^infinity from phase 0
and observe column 0 (low bit) at one phase p of every period. For each phase
p and target bit b, report finite rows x < 2^NBITS with low(x_{3k+p}) = b for
every k < CAP (exact (x, phase-0) repeats prove it for all k).
Pins of the actual lemma: (p=1, b=0) and (p=2, b=1).
Usage: uv run python column_targets.py NBITS CAP
"""
import sys

from ablate_py import F


def run(x, p, b, cap):
    seen = set()
    for k in range(cap):
        if x in seen:
            return -1
        seen.add(x)
        y = x
        for ph, c in enumerate((0, 1, 1)):
            if ph == p and (y & 1) != b:
                return k
            y = F(30, y, c)
        x = y
    return -2


def main():
    nbits, cap = int(sys.argv[1]), int(sys.argv[2])
    for p in (0, 1, 2):
        for b in (0, 1):
            imm, caps, mx, arg = [], 0, -1, 0
            for x in range(1 << nbits):
                t = run(x, p, b, cap)
                if t == -1:
                    imm.append(x)
                elif t == -2:
                    caps += 1
                elif t > mx:
                    mx, arg = t, x
            print(f'phase {p} target {b}: immortal (exact repeat) {len(imm)} first {imm[:5]}; '
                  f'cap hits {caps}; max finite lifetime {mx} at x={arg}')


if __name__ == '__main__':
    main()
