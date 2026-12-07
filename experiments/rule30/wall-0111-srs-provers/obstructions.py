"""Witnesses for the two structural obstructions in RESULTS.md section 5.

1. Additive weights (every letter a interpreted as x -> x + w_a) cannot prove the relative
   system: it suffices to exhibit an event-free block on which the number of zero cells grows and
   another on which the number of one cells grows (each block adds exactly four cells).
2. Every completed update lengthens the wall-to-E segment by exactly one letter; checked here on
   orbits, and argued in RESULTS.md to exclude looping derivations through the strict rule.
Writes obstructions.json.
"""

import json

from check_encoding import DRIVE, G, in_H, row_word, run_update


def ones(y):
    return bin(y).count("1")


def main():
    out = {}
    z_up = o_up = None
    for y in range(2, 1 << 10):
        n = y.bit_length()
        gy = G(y)
        if in_H(y):
            continue
        dz = (n + 4 - ones(gy)) - (n - ones(y))
        do = ones(gy) - ones(y)
        if z_up is None and dz > 0 and do >= 0:
            z_up = {"y": y, "G(y)": gy, "zeros": [n - ones(y), n + 4 - ones(gy)], "ones": [ones(y), ones(gy)]}
        if o_up is None and do > 0 and dz >= 0:
            o_up = {"y": y, "G(y)": gy, "zeros": [n - ones(y), n + 4 - ones(gy)], "ones": [ones(y), ones(gy)]}
    out["event_free_block_zeros_and_ones_both_nondecreasing_zeros_up"] = z_up
    out["event_free_block_zeros_and_ones_both_nondecreasing_ones_up"] = o_up
    # segment growth per update on sample orbits
    growth = set()
    for y in (8, 56, 912, 2354, 12002928):
        word = ["L0"] + row_word(y, max(y.bit_length(), 2)) + ["E"]
        for _ in range(4 * 30):
            n0 = len(word)
            word, _, _ = run_update(word)
            growth.add(len(word) - n0)
    out["segment_growth_per_update_observed"] = sorted(growth)
    print(json.dumps(out, indent=1))
    with open("obstructions.json", "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
