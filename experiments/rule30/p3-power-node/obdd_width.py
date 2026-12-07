"""MSB-first OBDD level widths of the length-ell slice f_ell(y) = x_(2^(ell-1)+y).

Width at level j (j index bits read after the leading 1) = number of distinct aligned
blocks x[2^(ell-1) + P*2^(ell-1-j) : ... + 2^(ell-1-j)], P < 2^j: the number of distinct
subfunctions, i.e. the quasi-reduced OBDD width.  Reported: max over j, per ell.
c is read from the WDR payload (offset 239, MSB-first), which verify.py checks against two
independent computations on this range.
Run from 13-rule30: uv run python experiments/rule30/p3-power-node/obdd_width.py
"""
from __future__ import annotations

import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
WDR = HERE.parent.parent / "attack-series/frontier_attack/a20_deep_simulation/ref/wdr_billion.bin"
LMAX = 22
N = 1 << LMAX


def bits_c(n: int) -> bytes:
    raw = WDR.read_bytes()[239:239 + n // 8]
    out = bytearray(n)
    for i, byte in enumerate(raw):
        for j in range(8):
            out[8 * i + j] = (byte >> (7 - j)) & 1
    return bytes(out)


def iroot(n: int, q: int) -> int:
    m = int(round(n ** (1.0 / q)))
    while m ** q > n:
        m -= 1
    while (m + 1) ** q <= n:
        m += 1
    return m


def sequences(c: bytes) -> dict:
    rng = random.Random(1)
    champ, m = [], 1
    while len(champ) < N:
        champ.extend(int(ch) for ch in format(m, "b"))
        m += 1
    return {
        "c": c,
        "bernoulli": bytes(rng.getrandbits(1) for _ in range(N)),
        "champernowne": bytes(champ[:N]),
        "d_log": bytes([c[0]] + [c[i.bit_length() - 1] for i in range(1, N)]),
        "d_pow_beta_1_4": bytes(c[iroot(i, 4)] for i in range(N)),
        "d_pow_beta_1_3": bytes(c[iroot(i, 3)] for i in range(N)),
        "e_bit": bytes([0] + [(i >> (i.bit_length() // 2)) & 1 for i in range(1, N)]),
        "thue_morse": bytes(bin(i).count("1") & 1 for i in range(N)),
    }


def widths(x: bytes, ell: int) -> list[int]:
    base, half = 1 << (ell - 1), 1 << (ell - 1)
    out = []
    for j in range(ell):
        size = half >> j
        out.append(len({x[base + p * size: base + (p + 1) * size] for p in range(1 << j)}))
    return out


def main() -> None:
    seqs = sequences(bits_c(N))
    table = {}
    for name, x in seqs.items():
        table[name] = {ell: max(widths(x, ell)) for ell in range(4, LMAX + 1)}
        print(name, [table[name][ell] for ell in range(4, LMAX + 1)])
    (HERE / "obdd_width.json").write_text(json.dumps(
        {"definition": "max over levels of distinct aligned blocks (quasi-reduced MSB-first OBDD width)",
         "ell_range": [4, LMAX], "max_width": table}, indent=1))


if __name__ == "__main__":
    main()
