"""Audit: for each of the seven words, the depth to which two finite seeds keep
x_1 different on some zero residue.

A cone certificate at depth T for residue r needs x_1(T) equal over every right row,
so two finite rows with different x_1(T) rule out a certificate at depth T, and by the
shift lemma at every depth T - kp too.  This script finds, over all seeds of width at
most W, the zero residues r at which the seeds take both values at every time
t = r (mod p) in [H/2, H]; by the shift lemma no certificate for r then exists at
any depth up to H.  It says
nothing about depths beyond H.

Rows are Python integers, bit j-1 holding cell j; one update with boundary b is
((y << 1) | b) ^ (y | (y >> 1)), exact because a finite row's support only grows.
"""
from __future__ import annotations

import json
import sys

WORDS = ["100", "1000", "1100", "11100000000000", "11110", "1111110000000000000", "1111111000"]


def responses(word: str, seed: int, H: int) -> list[int]:
    y, out, p = seed, [], len(word)
    for t in range(H + 1):
        out.append(y & 1)
        y = ((y << 1) | int(word[t % p])) ^ (y | (y >> 1))
    return out


def audit(word: str, W: int, H: int) -> dict:
    """Residues r on which x_1(t), over all seeds of width at most W, takes both values
    at every t = r (mod p) in [H/2, H]; for each, a pair of seeds per sampled time
    exists, so no cone certificate for r exists at any depth up to H."""
    p = len(word)
    zeros = [r for r in range(p) if word[r] == "0"]
    seen0 = [False] * (H + 1)
    seen1 = [False] * (H + 1)
    for seed in range(1 << W):
        for t, v in enumerate(responses(word, seed, H)):
            if v:
                seen1[t] = True
            else:
                seen0[t] = True
    free = [r for r in zeros
            if all(seen0[t] and seen1[t] for t in range(H // 2, H + 1) if t % p == r)]
    return {"word": word, "W": W, "H": H, "residues_unforced_on_[H/2,H]": free}


if __name__ == "__main__":
    W, H = int(sys.argv[1]), int(sys.argv[2])
    res = [audit(w, W, H) for w in WORDS]
    print(json.dumps(res, indent=1))
