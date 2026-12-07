"""Sampled cross-check of entry_family.py on Python integers, no bit slicing and no numpy stepping.

For 4,000 seeds drawn uniformly (fixed RNG seed) at each width 24, 26 and 28, simulate the whole
row as one integer with a zero tail and record the first time 4k at which the 20-prefix is in S20
or a (13+7m)-prefix is in C_m (m <= 6, members built from the words, not the bit-sliced matcher).
Every sampled seed must enter by 3000. Writes entry_sample_check.json.
"""
import json, random
from pathlib import Path
import numpy as np
from pumped_check import C

HERE = Path(__file__).resolve().parent
S20 = np.load(HERE / "safe_L20.npy")
CM = [(13 + 7 * m, set(C(m))) for m in range(7)]


def first_entry(seed, T=3000):
    row = seed
    for t in range(T):
        if t % 4 == 0:
            if S20[row & 0xFFFFF]:
                return t, "S20"
            for m, (L, s) in enumerate(CM):
                if row & ((1 << L) - 1) in s:
                    return t, f"C_{m}"
        row = ((row << 1) | (0, 1, 1, 1)[t % 4]) ^ (row | (row >> 1))
    return None, None


def main():
    rng = random.Random(20261002)
    out = {}
    for W in (24, 26, 28):
        res = [first_entry(rng.getrandbits(W)) for _ in range(4000)]
        kinds = {}
        for _, k in res:
            kinds[k] = kinds.get(k, 0) + 1
        out[W] = dict(samples=4000, never=sum(t is None for t, _ in res),
                      latest=max(t for t, _ in res if t is not None), kinds=kinds)
        print(W, out[W], flush=True)
    (HERE / "entry_sample_check.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
