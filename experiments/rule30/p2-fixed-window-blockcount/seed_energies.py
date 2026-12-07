"""Dyadic block energies E_(k,j) of the Rule 30 centre-column shells k = 1..28.

Same object as verify_fixed_window.ordered_levels: shell k is c[2^k, 2^(k+1)),
z = 1 - 2c, E_(k,j) = sum over aligned blocks of length 2^j of (block sum)^2.

Source: wdr_billion.bin (10^9 bits, offset 239, MSB first, 29-bit witness), read
with chunked numpy summation; this is a second implementation of the energy
computation, independent of the code that produced p2-cross-science-explore.json.
Cross-checks, all exact and asserted:
  - every shell k = 1..28 against the E arrays stored in p2-cross-science-explore.json;
  - k <= 24 against the band cache band30_T33554432.bin (a separate simulation);
  - k <= 12 against center_column.py through a pure-Python block-sum loop.
k = 28 is a hard cap: 10^9 < 2^30.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))
from center_column import center_column  # noqa: E402

WDR = REPO / "experiments/attack-series/frontier_attack/a20_deep_simulation/ref/wdr_billion.bin"
WDR_OFFSET = 239
WITNESS = "11011100110001011001001110101"
BAND = REPO / "experiments/attack-series/frontier_attack/a25_checkerboard_growth_extended/cache/band30_T33554432.bin"
STORED = REPO / "experiments/rule30/p2-cross-science-explore.json"
CHUNK_LOG = 22
KMAX = 28


def energies_from_bits(bits_of, k):
    """E_(k,0..k) for the shell whose bits are returned by bits_of(start, length)."""
    n = 1 << k
    c = min(CHUNK_LOG, k)
    E = [0] * (k + 1)
    tops = []
    for off in range(0, n, 1 << c):
        s = 1 - 2 * bits_of(n + off, 1 << c).astype(np.int64)
        for j in range(c + 1):
            E[j] += int(np.dot(s, s))
            if j < c:
                s = s[0::2] + s[1::2]
        tops.append(int(s[0]))
    s = tops
    for j in range(c + 1, k + 1):
        s = [s[i] + s[i + 1] for i in range(0, len(s), 2)]
        E[j] = sum(v * v for v in s)
    return E


def pure_python_energies(z):
    blocks = list(z)
    out = []
    while True:
        out.append(sum(v * v for v in blocks))
        if len(blocks) == 1:
            return out
        blocks = [blocks[i] + blocks[i + 1] for i in range(0, len(blocks), 2)]


def main():
    raw = np.memmap(WDR, dtype=np.uint8, mode="r")
    packed = raw[WDR_OFFSET:WDR_OFFSET + (1 << 29) // 8]
    head = "".join(map(str, np.unpackbits(packed[:4])[:29]))
    assert head == WITNESS, "WDR prefix does not match the witness"

    def wdr_bits(start, length):
        assert start % 8 == 0 or length < 8
        if length < 8:
            return np.unpackbits(packed[:4])[start:start + length]
        return np.unpackbits(packed[start // 8:(start + length) // 8])

    rows = np.fromfile(BAND, dtype="<u4", count=1 << 25)
    assert rows.size == 1 << 25
    band = ((rows >> 15) & 1).astype(np.uint8)
    del rows

    stored = {s["k"]: s["E"] for s in json.loads(STORED.read_text())["shells"]}
    cc = center_column(1 << 13)
    shells = []
    for k in range(1, KMAX + 1):
        E = energies_from_bits(wdr_bits, k)
        assert E == stored[k], f"stored E differs at k={k}"
        if k <= 24:
            assert E == energies_from_bits(lambda a, m: band[a:a + m], k), f"band differs at k={k}"
        if k <= 12:
            z = [1 - 2 * b for b in cc[1 << k:1 << (k + 1)]]
            assert E == pure_python_energies(z), f"center_column differs at k={k}"
        shells.append({"k": k, "E": E})
        print(f"k={k:2d} E checked: stored{' band' if k <= 24 else ''}{' center_column' if k <= 12 else ''}", flush=True)
    out = {
        "source": "wdr_billion.bin offset 239, witness-checked",
        "checks": {"stored_json_shells": "1..28 exact", "band_cache_shells": "1..24 exact",
                   "center_column_shells": "1..12 exact"},
        "shells": shells,
    }
    (HERE / "seed-energies.json").write_text(json.dumps(out) + "\n")


if __name__ == "__main__":
    main()
