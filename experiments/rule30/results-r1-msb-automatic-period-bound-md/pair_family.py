"""Minimal MSB DFAO size of [2^a*b | n] versus a+b (the proof's lower bound)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent


def minimal_size(p):
    delta = [((2 * r) % p, (2 * r + 1) % p) for r in range(p)]
    cls = [int(r == 0) for r in range(p)]
    while True:
        ids = {}
        new = [ids.setdefault((cls[r], cls[delta[r][0]], cls[delta[r][1]]), len(ids)) for r in range(p)]
        if len(set(new)) == len(set(cls)):
            return len(set(cls))
        cls = new


def main():
    rows = []
    for b in range(1, 16, 2):
        for a in range(0, 9):
            rows.append(dict(a=a, b=b, period=2 ** a * b, minimal_states=minimal_size(2 ** a * b)))
    bad = [r for r in rows if r["minimal_states"] != r["a"] + r["b"]]
    # control: the same predicate at a+b+1 and a+b-1 must reject every pair
    off_by_one = [sum(r["minimal_states"] == r["a"] + r["b"] + d for r in rows) for d in (1, -1)]
    assert off_by_one == [0, 0]
    print(json.dumps(dict(pairs=len(rows), equal_to_a_plus_b=len(rows) - len(bad), exceptions=bad,
                          control_equal_to_a_plus_b_plus_1=off_by_one[0],
                          control_equal_to_a_plus_b_minus_1=off_by_one[1])))
    (HERE / "pair-family.json").write_text(json.dumps(rows, indent=1) + "\n")


if __name__ == "__main__":
    main()
