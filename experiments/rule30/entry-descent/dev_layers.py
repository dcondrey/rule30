"""Leading-P layer count L_k: row = E^L(v), v mod 128 != 50. Transition statistics over seeds."""
import sys
from collections import Counter
from dev_lib import G, orbit, bits


def split(y):
    L = 0
    while y % 128 == 50 and y > 0:   # y == 50 is P followed by the empty row
        y >>= 7
        L += 1
    if y == 50:
        y, L = 0, L + 1
    return L, y


def stats(W, extra=40):
    trans = Counter()
    for z in range(1 << W):
        rows, k, c = orbit(z)
        y = rows[-1]
        for _ in range(extra):
            y = G(y)
            rows.append(y)
        prev = None
        for r in rows:
            L, v = split(r)
            if prev is not None:
                pL, pv = prev
                trans[(min(pL, 3), pv & 1, L - pL)] += 1
            prev = (L, v)
    return trans


if __name__ == "__main__":
    if sys.argv[1] == "show":
        for z in map(int, sys.argv[2:]):
            rows, k, c = orbit(z)
            print("seed", z, "entry", k, c)
            for i, r in enumerate(rows):
                L, v = split(r)
                print("%3d L=%d b=%d v=%s" % (i, L, r & 1, bits(v, 50).replace("0", ".")))
    else:
        t = stats(int(sys.argv[1]))
        for key in sorted(t):
            print(key, t[key])
