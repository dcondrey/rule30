"""Exact zero-phase sample law, sample language and first-return gaps for the drive 01.

Right row as integer y, cell j in bit j-1. One update with boundary bit b:
    U_b(y) = ((y << 1) | b) ^ (y | (y >> 1)).
The drive 01 puts boundary 0 at even times and 1 at odd times (centre s(t,0) = t mod 2), so one
block is G2 = U_1 o U_0 and the visible sample after k blocks is rho_k(y) = G2^k(y) & 1 = s(2k, 1).

Checks, each against two implementations (packed integer update and a cell-list update read from
Rule 30's eight-entry table):
  1. trigger identity  G2(y) & 1 == [y % 8 == 0]  for every y < 2^20 (packed) and y < 2^14 (cells);
  2. width law  bitlen(U_b(y)) == bitlen(y) + 1  for every 0 < y < 2^20 and b in {0,1};
  3. sample language: the set of length-L words rho_0..rho_(L-1) over ALL rows (finite or infinite),
     exact because rho_(L-1) reads only cells 1..2L-1; minimal forbidden words through L = 12;
  4. first returns to H2 = 8Z: every return gap lies in {2,3,4,5}; distribution over H2 rows < 2^16;
     every complete return widens the row by 2*tau cells.

usage: uv run --offline --no-project python trigger_01.py   (writes trigger_01.json, about 1 minute)
"""
import json
from itertools import product

RULE30 = {(a, b, c): a ^ (b | c) for a, b, c in product((0, 1), repeat=3)}


def U(y, b):
    return ((y << 1) | b) ^ (y | (y >> 1))


def G2(y):
    return U(U(y, 0), 1)


def cells_step(cells, b):
    """cells[0] is cell 1; the row is extended by one cell (support grows by one per step)."""
    ext = cells + [0, 0]
    out = []
    for j in range(len(cells) + 1):
        left = b if j == 0 else ext[j - 1]
        out.append(RULE30[(left, ext[j], ext[j + 1])])
    return out


def to_cells(y, n):
    return [(y >> j) & 1 for j in range(n)]


def from_cells(c):
    return sum(v << j for j, v in enumerate(c))


def main():
    res = {}

    # 1. trigger identity, derived from the table first
    table = {}
    for x1, x2, x3 in product((0, 1), repeat=3):
        c = cells_step(cells_step([x1, x2, x3, 0, 0], 0), 1)
        table[f"{x1}{x2}{x3}"] = c[0]
    res["sample_after_one_block_by_cells_1_2_3"] = table
    trig = sorted(int(k[::-1], 2) for k, v in table.items() if v == 1)
    assert trig == [0], trig
    bad = [y for y in range(1 << 20) if (G2(y) & 1) != (y % 8 == 0)]
    assert not bad, bad[:5]
    for y in range(1 << 14):
        c = cells_step(cells_step(to_cells(y, 15), 0), 1)
        assert from_cells(c) == G2(y), y
        assert c[0] == (y % 8 == 0)
    res["trigger_identity"] = "G2(y) & 1 == 1 iff y % 8 == 0; checked y < 2^20 packed, y < 2^14 cell-list (whole row equal)"

    # 2. width law
    for y in range(1, 1 << 20):
        L = y.bit_length()
        assert U(y, 0).bit_length() == L + 1 and U(y, 1).bit_length() == L + 1, y
    assert G2(0) == 1
    res["width_law"] = "bitlen(U_b(y)) = bitlen(y)+1 for 0<y<2^20, b in {0,1}; G2(0)=1"

    # 3. sample language over all rows: length-L words read cells 1..2L-1, so 2^(2L-1) rows are exhaustive
    lang = {}
    for L in range(1, 13):
        n = 2 * L - 1
        words = set()
        for y in range(1 << n):
            z, w = y, 0
            for k in range(L):
                w |= (z & 1) << k
                z = G2(z)
            words.add(w)
        lang[L] = words
    counts = {L: len(lang[L]) for L in lang}
    forb = []
    for L in range(1, 13):
        for w in range(1 << L):
            if w in lang[L]:
                continue
            # minimal: both length-(L-1) factors present
            if L == 1 or ((w & ((1 << (L - 1)) - 1)) in lang[L - 1] and (w >> 1) in lang[L - 1]):
                forb.append("".join(str((w >> k) & 1) for k in range(L)))
    res["sample_language_counts"] = counts
    res["minimal_forbidden_sample_words_to_L12"] = forb
    # hard-core and five-zero laws hold for every row and every k (rho_k.. of y = rho_0.. of G2^k(y))
    assert "11" in forb and "00000" in forb
    # is the language exactly the hard-core, 00000-free words?
    def hc5(w, L):
        s = "".join(str((w >> k) & 1) for k in range(L))
        return "11" not in s and "00000" not in s
    res["language_equals_hardcore_and_no_00000"] = {L: lang[L] == {w for w in range(1 << L) if hc5(w, L)} for L in lang}

    # 4. first returns to H2 = 8Z
    gaps = {}
    widen = set()
    for h in range(0, 1 << 16, 8):
        z, tau = G2(h), 1
        while z % 8:
            z, tau = G2(z), tau + 1
        gaps[tau] = gaps.get(tau, 0) + 1
        if h:
            widen.add(z.bit_length() - h.bit_length() - 2 * tau)
    assert set(gaps) <= {2, 3, 4, 5} and widen == {0}
    res["first_return_gaps_H2_rows_below_2^16"] = gaps
    res["return_widening"] = "bitlen(h') = bitlen(h) + 2*tau, tau in {2..5}: +4..+10 cells per return (h>0)"
    print(json.dumps({k: v for k, v in res.items() if k != "minimal_forbidden_sample_words_to_L12"}, indent=1))
    print("minimal forbidden:", forb)
    json.dump(res, open(__file__.replace("trigger_01.py", "trigger_01.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
