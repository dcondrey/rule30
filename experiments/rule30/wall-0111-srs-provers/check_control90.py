"""The Rule 90 control: the strict rule fires without end from the zero row.

Rule 90 driven by 0111: V_b(y) = ((y << 1) | b) XOR (y >> 1).  The strict rules of
wall0111_rule90_control are the phase-3 wall rules writing cell 1 = 1, i.e. the block's last
update makes V_1(...) odd.  The SRS word is replayed for the first SRS_BLOCKS blocks and must agree
with the integer map; the integer map then counts firings per 100 blocks up to INT_BLOCKS (bursts recur near powers of two).
Writes control90_checks.json.
"""

import json

from wall_srs import DRIVE, build, rule90

STRICT, WEAK = build(rule90)
RULES = [(tuple(l), tuple(r), True) for l, r in STRICT] + [(tuple(l), tuple(r), False) for l, r in WEAK]
SRS_BLOCKS, INT_BLOCKS = 40, 9000


def V(b, y):
    return ((y << 1) | b) ^ (y >> 1)


def block(y):
    fired = False
    for p, b in enumerate(DRIVE):
        y = V(b, y)
        if p == 3 and y & 1:
            fired = True
    return y, fired


def srs_block(word):
    fired = 0
    for _ in range(4):
        while True:
            reds = [(i, l, r, s) for i in range(len(word)) for l, r, s in RULES if tuple(word[i:i + len(l)]) == l]
            assert len(reds) == 1
            i, l, r, s = reds[0]
            fired += s
            word = word[:i] + list(r) + word[i + len(l):]
            if word[0][0] == "L":
                break
    return word, fired


def main():
    word, y = ["L0", "z", "z", "E"], 0
    for k in range(SRS_BLOCKS):
        word, f = srs_block(word)
        y, fi = block(y)
        assert f == fi and sum(1 << j for j, s in enumerate(word[1:-1]) if s == "o") == y
    y, per100, total = 0, [], 0
    for k in range(INT_BLOCKS):
        y, fi = block(y)
        total += fi
        if (k + 1) % 100 == 0:
            per100.append(total - sum(per100))
    out = {"srs_blocks_replayed": SRS_BLOCKS, "int_blocks": INT_BLOCKS, "firings_per_100_blocks": per100,
           "total_firings": total}
    print(json.dumps(out))
    with open("control90_checks.json", "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
