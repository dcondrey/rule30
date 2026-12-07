"""Independent check of the external multi-drive cap families (0011, 0001) and the 0111 relay lemma.

Plain cell lists. Words: leftmost = x_1; prefix integer bit j-1 = x_j at a time 4k. A cap K is a
set of window-L prefixes; it is a pattern-v certificate if every member gives x_1 = v at the
drive's zero phases and lands in K after one four-step block, for each of the 16 exteriors.
Checks:
  1. caps X, Y (0011) and Z = {2u : u in X} (0001) are pattern certificates (X: 01, Y: 11, Z: 001);
  2. the five families A^m X, 000 A^m X, B^m Y (0011), D^m Z, 0 D^m Z (0001) are certificates for
     m = 0..8 by direct closure, and each interface block (0100, 000, 1111110 at 0011; 001000, 0
     at 0001) returns to itself with last cell equal to the drive given the required pattern;
  3. 0111 relay lemma: the leftward rule x_(j-1)(t) = x_j(t+1) XOR (x_j(t) OR x_(j+1)(t)) from the
     terminal column 0111 (right neighbour 0 at the zero phase) has a unique backward orbit of
     temporal columns of period 4, and the drive column recurs exactly every 7 columns;
Writes family_check.json.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CAPS = {c["name"]: c for c in json.loads((HERE / "caps.json").read_text())}
W0011, W0001, W0111 = (0, 0, 1, 1), (0, 0, 0, 1), (0, 1, 1, 1)


def cells(u, n):
    return [(u >> i) & 1 for i in range(n)]


def num(xs):
    return sum(b << i for i, b in enumerate(xs))


def step(xs, c):
    ext = [c] + xs
    return [ext[j - 1] ^ (ext[j] | ext[j + 1]) for j in range(1, len(xs))]


def block(u, z, L, w):
    xs = cells(u, L) + cells(z, 4)
    pat = []
    for c in w:
        if c == 0:
            pat.append(xs[0])
        xs = step(xs, c)
    return num(xs[:L]), "".join(map(str, pat))


def certificate(S, L, w, v):
    S = set(S)
    for u in S:
        for z in range(16):
            nxt, pat = block(u, z, L, w)
            if nxt not in S or pat != v:
                return False
    return True


def word(s):
    return [int(ch) for ch in s]


def family(prefix, rep, m, cap):
    pre = word(prefix) + word(rep) * m
    return sorted(num(pre + cells(u, cap[1])) for u in cap[0]), len(pre) + cap[1]


def relay(B, w, v):
    xs, trace, zi = word(B), [], 0
    own = []
    for c in w:
        trace.append(xs[-1])
        r = 0
        if c == 0:
            own.append(xs[0]); r = int(v[zi]); zi += 1
        xs = step(xs + [r], c)
    return xs == word(B) and trace == list(w), "".join(map(str, own))


def leftward(b, c, p):
    """Temporal columns as tuples of length p (cyclic); returns the column to the left of b."""
    return tuple(b[(t + 1) % p] ^ (b[t] | c[t]) for t in range(p))


def main():
    out = {}
    X = (CAPS["X"]["states"], 14)
    Y = (CAPS["Y"]["states"], 13)
    Z = ([2 * u for u in CAPS["X"]["states"]], 15)
    out["caps"] = dict(X=certificate(*X, W0011, "01"), Y=certificate(*Y, W0011, "11"), Z=certificate(*Z, W0001, "001"),
                       sizes=[len(X[0]), len(Y[0]), len(Z[0])])
    fams = [("0011", "", "0100000", X, W0011, "01"), ("0011", "000", "0100000", X, W0011, "00"),
            ("0011", "", "1111110", Y, W0011, "11"), ("0001", "", "0010000", Z, W0001, "001"),
            ("0001", "0", "0010000", Z, W0001, "000")]
    out["families"] = {}
    for d, pre, rep, cap, w, v in fams:
        res = []
        for m in range(9):
            S, L = family(pre, rep, m, cap)
            res.append(certificate(S, L, w, v))
        out["families"][f"{d} {pre}({rep})^m cap"] = all(res)
    inter = [("0100", W0011, "00", "01"), ("000", W0011, "01", "00"), ("1111110", W0011, "11", "11"),
             ("001000", W0001, "000", "001"), ("0", W0001, "001", "000"), ("0100110", W0111, "0", "0")]
    out["interfaces"] = {f"{B} on {v}": relay(B, w, v) == (True, own) for B, w, v, own in inter}
    # 3. 0111 backward orbit
    drive = (0, 1, 1, 1)
    first = tuple(drive[(t + 1) % 4] ^ (drive[t] | 0) for t in range(4))   # c = 0 at phase 0; b = 1 elsewhere
    cols = [drive, first]
    for _ in range(40):
        cols.append(leftward(cols[-1], cols[-2], 4))
    hits = [i for i, c in enumerate(cols) if c == drive]
    out["relay_0111"] = dict(first_predecessor="".join(map(str, first)), drive_positions=hits,
                             spacing=sorted({b - a for a, b in zip(hits, hits[1:])}),
                             block_word="".join(str(cols[j][0]) for j in range(6, -1, -1)))
    print(json.dumps(out, indent=1))
    (HERE / "family_check.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
