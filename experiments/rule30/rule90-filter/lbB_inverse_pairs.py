"""Inverse-pair maps, reset words, preimage counts and the latch pin for each control.

Bears on: finite-origin-kernel-rigidity, deep-finite-ancestry, entropy-profile, corridor,
characteristic-zero-basin, five-row, backward-gauge, cylinder-cover, clock40, OR-latch pin.
"""
import itertools
from lbB_common import G, RULES, inverse_pair, step_full

PAIRS = [(0, 0), (0, 1), (1, 0), (1, 1)]


def pair_map(rule, y):
    return {bc: inverse_pair(rule, y, *bc) for bc in PAIRS}


def compose(maps):
    """maps applied rightmost first (spatial word read right to left)."""
    def run(bc):
        for m in reversed(maps):
            bc = m[bc]
        return bc
    return {bc: run(bc) for bc in PAIRS}


for rule in RULES:
    g = G[rule]
    print(f"=== Rule {rule}: g={g}")
    print("  latch pin (q=1 ignores r):", g[(1, 0)] == g[(1, 1)],
          " absorbing value:", g[(1, 0)] if g[(1, 0)] == g[(1, 1)] else None)
    T = {y: pair_map(rule, y) for y in (0, 1)}
    for y in (0, 1):
        img = set(T[y].values())
        print(f"  T_{y} = {[PAIRS.index(T[y][bc]) for bc in PAIRS]} injective={len(img)==4}")
    # shortest reset (synchronizing) words
    shortest = None
    for L in range(1, 9):
        for w in itertools.product((0, 1), repeat=L):
            m = compose([T[y] for y in w])
            if len(set(m.values())) == 1:
                shortest = ("".join(map(str, w)), PAIRS.index(next(iter(m.values()))))
                break
        if shortest:
            break
    print("  shortest reset word (read left-to-right as spatial output), target pair:", shortest)
    # full-line preimages of small periodic rows: count cyclic states of the period map
    for word in ("0", "1", "01", "0011", "00111", "1010"):
        m = compose([T[int(ch)] for ch in word])
        # cyclic states of m^k for k=1..4 (period may multiply up to 4)
        cyc = set()
        for k in (1, 2, 3, 4):
            mk = m
            for _ in range(k - 1):
                mk = {bc: m[mk[bc]] for bc in PAIRS}
            cyc |= {bc for bc in PAIRS if mk[bc] == bc}
        print(f"  periodic row ({word})^Z: {len(cyc)} full-line preimage(s) of period <= 4*|word|")
    # singleton centre and left reconstruction from (centre, right half) to depth 200
    row = {0: 1}
    rows = [row]
    for _ in range(200):
        row = step_full(rule, row)
        rows.append(row)
    centre = [r.get(0, 0) for r in rows]
    # reconstruct s(t,x-1) = s(t+1,x) XOR g(s(t,x), s(t,x+1)) from columns 0 and 1
    ok = True
    for t in range(0, 199):
        for x in range(0, -t, -1):
            val = rows[t + 1].get(x, 0) ^ G[rule][(rows[t].get(x, 0), rows[t].get(x + 1, 0))]
            if val != rows[t].get(x - 1, 0):
                ok = False
    print("  singleton centre prefix:", "".join(map(str, centre[:24])),
          "| left half reconstructs from (centre,right) through depth 200:", ok)
