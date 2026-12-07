"""String rewriting encoding of the 0111-driven Rule 30 right half-line.

Alphabet (14 letters):
  z, o          row cells 0 and 1 (cell 1 is leftmost)
  E             right end marker; everything beyond it is 0
  L0..L3        idle wall at phase p (next update uses drive bit DRIVE[p])
  M0..M3        busy wall at phase p (an update sweep is in flight)
  c0, c1        update cursor carrying the OLD value of the cell to its left
  r             return token travelling back to the wall

Rules (x, y range over cells, a over {0,1}, CA is the local rule):
  wall      L_p x y   -> M_p x' c_x y      x' = CA(b_p, x, y)
  sweep     c_a x y   -> x' c_x y          x' = CA(a, x, y)
  end       c_a x E   -> x' r x E          x' = CA(a, x, 0), new last cell = CA(x, 0, 0) = x
  return    x r       -> r x
  phase     M_p r     -> L_{p+1 mod 4}

The event R is the single wall rule L3 z z -> M3 o c0 z: the update closing a block
writes cell 1 = 1, i.e. G(y) is odd, i.e. y in H.  Every other rule is in B.
"""

import sys

DRIVE = (0, 1, 1, 1)
CELL = ("z", "o")


def rule30(a, x, y):
    return a ^ (x | y)


def rule90(a, x, y):
    return a ^ y


def build(ca=rule30, drive=DRIVE):
    """Return (strict, weak) as lists of (lhs, rhs) tuples of letter lists."""
    strict, weak = [], []
    n = len(drive)
    for p in range(n):
        for x in (0, 1):
            for y in (0, 1):
                nx = ca(drive[p], x, y)
                rule = ([f"L{p}", CELL[x], CELL[y]], [f"M{p}", CELL[nx], f"c{x}", CELL[y]])
                # event: last update of the block writes cell 1 = 1
                (strict if (p == n - 1 and nx == 1) else weak).append(rule)
    for a in (0, 1):
        for x in (0, 1):
            for y in (0, 1):
                weak.append(([f"c{a}", CELL[x], CELL[y]], [CELL[ca(a, x, y)], f"c{x}", CELL[y]]))
            weak.append(([f"c{a}", CELL[x], "E"], [CELL[ca(a, x, 0)], "r", CELL[ca(x, 0, 0)], "E"]))
    for x in (0, 1):
        weak.append(([CELL[x], "r"], ["r", CELL[x]]))
    for p in range(n):
        weak.append(([f"M{p}", "r"], [f"L{(p + 1) % n}"]))
    return strict, weak


def letters(strict, weak):
    seen = []
    for l, r in strict + weak:
        for s in l + r:
            if s not in seen:
                seen.append(s)
    return seen


def to_ari(strict, weak, comment):
    def term(word):
        t = "x"
        for s in reversed(word):
            t = f"({s} {t})"
        return t

    out = [f"; {line}" for line in comment.splitlines()]
    out.append("(format TRS)")
    out += [f"(fun {s} 1)" for s in letters(strict, weak)]
    out += [f"(rule {term(l)} {term(r)})" for l, r in strict]
    out += [f"(rule {term(l)} {term(r)} :cost 0)" for l, r in weak]
    return "\n".join(out) + "\n"


def to_tpdb(strict, weak, comment):
    body = [f"{' '.join(l)} -> {' '.join(r)}" for l, r in strict]
    body += [f"{' '.join(l)} ->= {' '.join(r)}" for l, r in weak]
    return f"(COMMENT {comment})\n(RULES\n  " + ",\n  ".join(body) + "\n)\n"


if __name__ == "__main__":
    outdir = sys.argv[1] if len(sys.argv) > 1 else "srs"
    systems = {
        "wall0111_rule30": (build(), "Rule 30 right half-line driven by 0111; strict rule = H-visit event; weak rules = simulation"),
        "wall0111_rule90_control": (build(rule90), "Control: same encoding with Rule 90 (x' = a XOR y); known to have infinitely many events from the zero seed"),
    }
    for name, ((s, w), comment) in systems.items():
        with open(f"{outdir}/{name}.ari", "w") as f:
            f.write(to_ari(s, w, comment))
        with open(f"{outdir}/{name}.srs", "w") as f:
            f.write(to_tpdb(s, w, comment))
        print(name, "strict", len(s), "weak", len(w), "letters", len(letters(s, w)))
