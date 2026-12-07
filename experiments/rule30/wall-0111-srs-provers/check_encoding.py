"""Checks that the SRS in wall_srs.py simulates G exactly and that its strict rule marks H-visits.

1. One update, exhaustively: for every phase p and every cell word w with 2 <= |w| <= WMAX, the
   derivation from L_p w E has exactly one redex at every step, ends at L_{p+1} w' E with
   int(w') = U_{b_p}(int(w)) and |w'| = |w| + 1, and uses the strict rule exactly when p = 3 and
   U_1(int(w)) is odd.
2. The trigger identity G(y) mod 2 = 1_H(y) for every y < 2^16.
3. Whole orbits: all seeds of width <= ORB_W for ORB_BLOCKS blocks, plus random seeds, run on the
   word with a redex count at every step, against the integer orbit of G; the k-th strict step
   falls in block k' exactly when G^k'(y) is in H.
4. Junk words: random words over the full alphabet, random redex choice; the per-segment token
   balance N - w is conserved, and a segment whose balance is not 0 fires the strict rule at most once.
Writes encoding_checks.json.
"""

import json
import random
import sys

from wall_srs import DRIVE, build

STRICT, WEAK = build()
RULES = [(tuple(l), tuple(r), True) for l, r in STRICT] + [(tuple(l), tuple(r), False) for l, r in WEAK]
BYFIRST = {}
for rule in RULES:
    BYFIRST.setdefault(rule[0][0], []).append(rule)
CELLS = ("z", "o")
ALL_LETTERS = {s for l, r, _ in RULES for s in l + r}


def U(b, y):
    return ((y << 1) | b) ^ (y | (y >> 1))


def G(y):
    for b in DRIVE:
        y = U(b, y)
    return y


def in_H(y):
    return y % 32 in (8, 16, 24)


# Every left-hand side starts with a wall, a cursor, or a cell directly followed by r, so the
# redexes of a word are found from the positions of its non-cell letters.
SPECIAL = {s for s in ALL_LETTERS if s not in ("z", "o")}


def redexes(word):
    out = []
    starts = set()
    for i, s in enumerate(word):
        if s in SPECIAL:
            starts.add(i)
            if s == "r" and i > 0:
                starts.add(i - 1)
    for i in sorted(starts):
        for lhs, rhs, strict in BYFIRST.get(word[i], ()):
            if tuple(word[i:i + len(lhs)]) == lhs:
                out.append((i, lhs, rhs, strict))
    return out


def redexes_bruteforce(word):
    out = []
    for i in range(len(word)):
        for lhs, rhs, strict in RULES:
            if tuple(word[i:i + len(lhs)]) == lhs:
                out.append((i, lhs, rhs, strict))
    return out


def apply(word, red):
    i, lhs, rhs, _ = red
    return word[:i] + list(rhs) + word[i + len(lhs):]


def row_word(y, width):
    return [CELLS[(y >> j) & 1] for j in range(width)]


def word_int(cells):
    return sum(1 << j for j, s in enumerate(cells) if s == "o")


def run_update(word, finder=None):
    """Run from an L-word to the next L-word; return (word, strict_count, steps)."""
    finder = finder or redexes
    strict = steps = 0
    while True:
        reds = finder(word)
        assert len(reds) == 1, (word, reds)
        strict += reds[0][3]
        word = apply(word, reds[0])
        steps += 1
        if word[0][0] == "L":
            return word, strict, steps


def check_one_update(wmax):
    count = 0
    for p in range(4):
        for n in range(2, wmax + 1):
            for y in range(1 << n):
                start = [f"L{p}"] + row_word(y, n) + ["E"]
                word, strict, steps = run_update(start, redexes_bruteforce if n <= 10 else redexes)
                assert steps == 2 * n + 1
                assert word[0] == f"L{(p + 1) % 4}" and word[-1] == "E"
                cells = word[1:-1]
                assert len(cells) == n + 1 and all(c in CELLS for c in cells)
                assert word_int(cells) == U(DRIVE[p], y)
                assert strict == (p == 3 and U(1, y) & 1 == 1)
                count += 1
    return count


def run_blocks(y, width, blocks):
    """Return the list of blocks k (0-based) in which the strict rule fired."""
    word = ["L0"] + row_word(y, width) + ["E"]
    fired = []
    yy = y
    for k in range(blocks):
        s = 0
        for _ in range(4):
            word, st, _ = run_update(word)
            s += st
        yy_next = G(yy)
        assert word[0] == "L0" and word_int(word[1:-1]) == yy_next
        assert s == (1 if in_H(yy) else 0)
        if s:
            fired.append(k)
        yy = yy_next
    return fired


# ---- junk words -------------------------------------------------------------

WALLS = {f"L{p}" for p in range(4)} | {f"M{p}" for p in range(4)}
ALPHABET = ["z", "o", "E", "c0", "c1", "r"] + sorted(WALLS)


def balances(word):
    """For each wall position: N - w over the region up to the first E or next wall."""
    out = {}
    for i, s in enumerate(word):
        if s in WALLS:
            n = 0
            for t in word[i + 1:]:
                if t in WALLS or t == "E":
                    break
                n += t in ("c0", "c1", "r")
            out[i] = n - (s[0] == "M")
    return out


def check_junk(trials, length, steps, rng):
    fired_unbalanced = 0
    for _ in range(trials):
        word = [rng.choice(ALPHABET) for _ in range(rng.randint(1, length))]
        # walls never move, so wall positions shift only by insertions to their left
        bal0 = balances(word)
        order = sorted(bal0)
        strict_by_wall = [0] * len(order)
        for _ in range(steps):
            reds = redexes_bruteforce(word)
            if not reds:
                break
            red = rng.choice(reds)
            if red[3]:
                walls_left = sum(1 for t in word[:red[0]] if t in WALLS)
                strict_by_wall[walls_left] += 1
            word = apply(word, red)
            bal = balances(word)
            assert [bal[i] for i in sorted(bal)] == [bal0[i] for i in order]
        for idx, w in enumerate(order):
            if bal0[w] != 0:
                assert strict_by_wall[idx] <= 1, (word, idx)
                fired_unbalanced += strict_by_wall[idx]
    return fired_unbalanced


def main():
    wmax = int(sys.argv[1]) if len(sys.argv) > 1 else 14
    orb_w = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    orb_blocks = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    rng = random.Random(20261007)
    res = {}
    res["one_update_words_checked"] = check_one_update(wmax)
    res["one_update_max_width"] = wmax
    assert all((G(y) & 1) == in_H(y) for y in range(1 << 16))
    res["trigger_identity_checked_below"] = 1 << 16
    visits = 0
    for y in range(1 << orb_w):
        visits += len(run_blocks(y, max(orb_w, 2), orb_blocks))
    res["orbit_all_seeds"] = {"width": orb_w, "blocks": orb_blocks, "seeds": 1 << orb_w, "events": visits}
    samples = []
    for y in (8, 56, 184, 912, 2354):
        width = max(y.bit_length(), 2)
        samples.append({"seed": y, "blocks": 60, "event_blocks": run_blocks(y, width, 60)})
    for _ in range(40):
        y = rng.randrange(1 << 14)
        run_blocks(y, 14, 30)
    res["orbit_named_seeds"] = samples
    res["orbit_random_width14_seeds"] = {"count": 40, "blocks": 30}
    res["junk_trials"] = {"trials": 3000, "max_length": 16, "max_steps": 400,
                          "strict_steps_in_unbalanced_segments": check_junk(3000, 16, 400, rng)}
    print(json.dumps(res, indent=1))
    with open("encoding_checks.json", "w") as f:
        json.dump(res, f, indent=1)


if __name__ == "__main__":
    main()
