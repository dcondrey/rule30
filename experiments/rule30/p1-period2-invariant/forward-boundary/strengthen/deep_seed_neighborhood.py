"""Are the width-26/28 seeds with Z >= line+3 (census_scale_w{26,28}_M4096.log) a systematic
family, or isolated fair-coin tail events?  All four W28 seeds and both W26 seeds share the
same low 24 bits (cells 1..24) 0xd3e775; they differ only in the width-extension bits (cells
25..28).  Sweeps the other 12 of the 16 possible extension-bit settings at width 28 for that
same low-24-bit prefix.

usage: uv run --no-project --with numpy python forward-boundary/strengthen/deep_seed_neighborhood.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)) + "/.."
sys.path.insert(0, HERE)
from census_scale import zero_runs  # noqa: E402
from right_seed_margin import pack, reconstruct, right_traces, unpack  # noqa: E402


def main():
    W, M = 28, 4096
    low24 = 0xD3E775
    seeds16 = np.array([low24 | (h << 24) for h in range(16)])
    seeds = np.zeros(64, dtype=np.int64)
    seeds[:16] = seeds16
    sbits = ((seeds[None, :] >> np.arange(W)[:, None]) & 1).astype(np.uint8)
    r = right_traces(pack(sbits), M)
    x = reconstruct(r[0::2], M)
    bits = unpack(x, len(seeds)).T
    Z, tail = zero_runs(bits)
    for h in range(16):
        print(f"high nibble {h:04b} seed {hex(int(seeds16[h]))}: Z={int(Z[h])} tail={int(tail[h])}")


if __name__ == "__main__":
    main()
