"""Check the bare-wall trigger G(y) mod 2 = 1_H(y), H = {y mod 32 in {8,16,24}}, the peeling
identity G(y) = 1_H(y) + 2 Phi_W(y)(floor(y/2)) with W from column 1's actual trace, and the two
first-return witnesses (0111 drive). Exhaustive over 5 cells for the trigger (cell 1 after four
updates reads only cells 1..5); peeling checked for every y < 2^16. Writes trigger_check.json.
"""
import json
from pathlib import Path


def run(y, word):
    trace = []
    for c in word:
        trace.append(y & 1)
        y = ((y << 1) | c) ^ (y | (y >> 1))
    return y, trace


def G(y):
    return run(y, (0, 1, 1, 1))[0]


H = lambda y: y % 32 in (8, 16, 24)
trig = all((G(y) & 1) == H(y) for y in range(32)) and all((G(y) & 1) == H(y) for y in range(1 << 16))
peel = True
for y in range(1 << 16):
    g, tr = run(y, (0, 1, 1, 1))
    phi, _ = run(y >> 1, tuple(tr))   # the inner row's boundary is x_1 at times 0..3
    peel &= g == (1 if H(y) else 0) + 2 * phi
def first_return(h, T=200):
    path, y = [h], h
    for _ in range(T):
        y = G(y); path.append(y)
        if H(y):
            return path
    return None
out = dict(trigger_all_32=trig, peeling_y_lt_2_16=peel,
           witness_8=first_return(8) == [8, 141, 2128], witness_56=first_return(56) == [56, 953, 14542, 242872],
           H_has_no_leading_P=all(h % 128 != 50 for h in range(1 << 12) if H(h)))
print(out)
Path(__file__).with_suffix(".json").write_text(json.dumps(out) + "\n")
