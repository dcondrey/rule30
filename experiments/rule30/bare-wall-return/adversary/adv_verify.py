"""Phase 1.1: independent exhaustive checks of the local claims, from the Rule 30 truth table.
Writes adv_verify.json."""
import json
import random
import time
from adv_returns import (R30, R90, D, G, G90, inH, cells_step, to_cells, from_cells, first_return)

t0 = time.time()
out = {}


def G_cells(y, table=R30, word=D, n_extra=0):
    xs, trace = to_cells(y), []
    for c in word:
        trace.append(xs[0] if xs else 0)
        xs = cells_step(xs, c, table)
    return from_cells(xs), trace


# 0. bitwise G agrees with the truth-table stepper
random.seed(1)
samp = list(range(1 << 12)) + [random.getrandbits(random.randint(13, 400)) for _ in range(3000)]
out["G_bitwise_equals_truth_table"] = all(G(y) == G_cells(y)[0] for y in samp)
out["G90_bitwise_equals_truth_table"] = all(G90(y) == G_cells(y, R90)[0] for y in samp)

# 1. trigger: x_1 after one block depends on cells 1..5 (light cone); check all 2^9 rows of cells 1..9
#    so that the 32 local assignments are each checked under all 16 exteriors.
trig = {}
for y in range(1 << 9):
    trig.setdefault(y & 31, set()).add(G_cells(y)[0] & 1)
out["trigger_depends_only_on_cells_1_5"] = all(len(v) == 1 for v in trig.values())
out["trigger_equals_1H_all_32"] = all(trig[a] == {int(inH(a))} for a in range(32))
out["trigger_table_ones"] = sorted(a for a in range(32) if trig[a] == {1})

# 2. gap >= 2: G(y) mod 32 depends on cells 1..9; check all 2^13 rows (cells 1..13)
dep = {}
for y in range(1 << 13):
    dep.setdefault(y & 511, set()).add(G(y) & 31)
out["Gmod32_depends_on_cells_1_9"] = all(len(v) == 1 for v in dep.values())
out["h_in_H_implies_G_h_not_in_H"] = all(not inH(next(iter(dep[a]))) for a in range(512) if inH(a))

# 3. next column-1 word after an H-trigger block: x_1 at times 4..7 depends on cells 1..8
words = {}
for y in range(1 << 12):
    if inH(y):
        g, _ = G_cells(y)
        _, tr = G_cells(g)
        words.setdefault(y & 255, set()).add("".join(map(str, tr)))
out["next_word_depends_on_cells_1_8"] = all(len(v) == 1 for v in words.values())
allw = sorted(set().union(*words.values()))
out["next_words_after_H"] = allw
out["next_word_by_h_mod_256"] = {str(a): sorted(v)[0] for a, v in sorted(words.items())}

# 4. peeling G(y) = 1_H(y) + 2 Phi_W(floor(y/2)), W = x_1 trace at times 0..3.
#    Structural: cells j >= 2 see the outside only through x_1, which acts as their drive.
def peel_ok(y):
    g, tr = G_cells(y) if y < (1 << 14) else (None, None)
    if g is None:
        z, tr = y, []
        for c in D:
            tr.append(z & 1)
            z = ((z << 1) | c) ^ (z | (z >> 1))
        g = z
    phi = y >> 1
    for c in tr:
        phi = ((phi << 1) | c) ^ (phi | (phi >> 1))
    return g == int(inH(y)) + 2 * phi
out["peeling_truth_table_y_lt_2_14"] = all(peel_ok(y) for y in range(1 << 14))
out["peeling_bitwise_y_lt_2_20"] = all(peel_ok(y) for y in range(1 << 20))

# 5. width growth: width(G y) = width(y) + 4 for y != 0
out["width_plus_4_y_lt_2_16"] = all(G(y).bit_length() == y.bit_length() + 4 for y in range(1, 1 << 16))
out["G0"] = G(0)

# 6. witnesses as first returns (every intermediate state checked for H)
def path(h):
    p, y = [h], h
    while True:
        y = G(y)
        p.append(y)
        if inH(y):
            return p
out["witness_8"] = dict(path=path(8), first_return=list(first_return(8)), intermediates_in_H=[inH(z) for z in path(8)[1:-1]])
out["witness_56"] = dict(path=path(56), first_return_chain=[list(first_return(56)), list(first_return(14542)) if inH(14542) else "14542 not in H"],
                         intermediates_in_H=[inH(z) for z in path(56)[1:-1]])
# 56 -> 953 -> 14542 -> 242872: is 14542 in H?  (if not, the whole list is one first return)
out["inH_of_listed"] = {v: inH(v) for v in (8, 141, 2128, 56, 953, 14542, 242872)}

# 7. Rule 90 trigger: x_1 after one block as an affine form in cells 1..9
c0 = G90(0) & 1
coef = [i + 1 for i in range(9) if (G90(1 << i) & 1) ^ c0]
out["rule90_trigger"] = dict(constant=c0, cells=coef,
                             affine_exact_2_12=all((G90(y) & 1) == (c0 ^ (sum((y >> (j - 1)) & 1 for j in coef) & 1))
                                                   for y in range(1 << 12)))
out["seconds"] = round(time.time() - t0, 1)
print(json.dumps(out, indent=1, default=str))
open("adv_verify.json", "w").write(json.dumps(out, indent=1, default=str) + "\n")
