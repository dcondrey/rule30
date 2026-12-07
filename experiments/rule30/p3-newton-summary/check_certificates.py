"""Independent checker of the L <= 3 kernel-closure certificates.

For each nonzero kernel vector k the certificate lists witness pairs of actual
transitions by their coordinates "n,J:n',J'" (coarse time n, coarse site J). Every
block is recomputed here from a list-based Rule-30 lookup simulation (or the
truth-table Newton implementation), not from the exported .bin files. Replaying
the pairs in order, each pair must have inputs differing by vectors of the current
span K (and equal driver bits); the output difference is added to K. The check
passes if K reaches all of F2^(2^L) for every k, and the diagonal centre bit takes
both values (so pi = 0 fails decoding).

Run from 13-rule30: uv run python experiments/rule30/p3-newton-summary/check_certificates.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fields import literal_newton2_cell  # noqa: E402

T = 4096
SEEDS = {"rule30": 1, "rule30_randseed": 0x9F3A5C71D2E4B86B}


def lookup_rows(seed: int, T: int) -> list[list[int]]:
    """Right-edge coordinate, numbered gate lookup with inputs (u_j, u_(j-1), u_(j-2))."""
    row = [(seed >> j) & 1 for j in range(seed.bit_length())]
    out = [row]
    for _ in range(T):
        p = row + [0, 0]
        row = [(30 >> (4 * p[j] + 2 * (p[j - 1] if j >= 1 else 0) + (p[j - 2] if j >= 2 else 0))) & 1
               for j in range(len(p))]
        out.append(bytes(row))
    return out


def a150_rows(T: int) -> list[list[int]]:
    a = [[1]]
    for _ in range(T):
        p = a[-1] + [0, 0]
        a.append([p[j] ^ (p[j - 1] if j >= 1 else 0) ^ (p[j - 2] if j >= 2 else 0) for j in range(len(p))])
    return a


def block(rows, t, J, m):
    if J < 0:
        return 0
    r = rows[t]
    return sum((r[m * J + b] if m * J + b < len(r) else 0) << b for b in range(m))


def reduce(v, basis):
    for p in sorted(basis, reverse=True):
        if (v >> p) & 1:
            v ^= basis[p]
    return v


def add(v, basis):
    v = reduce(v, basis)
    if v:
        basis[v.bit_length() - 1] = v
    return bool(v)


def check(name, rows, driver, L):
    m = 1 << L
    def trans(i):
        n, J = map(int, i.split(","))
        ins = tuple(block(rows, m * n, J - d, m) for d in (2, 1, 0))
        out = block(rows, m * (n + 1), J, m)
        drv = tuple((driver[n][J - d] if driver and 0 <= J - d < len(driver[n]) else 0) for d in (2, 1, 0))
        return ins, out, drv

    ok_k = 0
    lines = (HERE / "certificates" / f"{name}_L{L}.txt").read_text().splitlines()
    assert len(lines) == (1 << m) - 1, (name, L, len(lines))
    for line in lines:
        parts = line.split()
        k = int(parts[1], 16)
        basis: dict[int, int] = {}
        add(k, basis)
        for w in parts[2:-2]:
            i, j = w.split(":")
            (ai, oi, di), (aj, oj, dj) = trans(i), trans(j)
            assert di == dj, (name, L, k, w, "driver")
            for x, y in zip(ai, aj):
                assert reduce(x ^ y, basis) == 0, (name, L, k, w, "inputs not congruent")
            add(oi ^ oj, basis)
        assert len(basis) == m, (name, L, k, len(basis))
        ok_k += 1
    centres = {rows[m * n][m * n] if m * n < len(rows[m * n]) else 0 for n in range(T // m + 1)}
    assert centres == {0, 1}, (name, L, centres)
    return ok_k


def convert() -> None:
    """Rewrite raw m3 certificates (m2_data/cert_raw_<name>_L<L>.txt, transition
    indices) into coordinate form using m2_data/<name>_L<L>_T4096.loc."""
    import struct
    for name in ("rule30", "rule30_randseed", "newton2"):
        for L in (1, 2, 3):
            raw = (HERE / "m2_data" / f"{name}_L{L}_T{T}.loc").read_bytes()
            co = [struct.unpack_from("<2I", raw, 8 * i) for i in range(len(raw) // 8)]
            out = []
            for line in (HERE / "m2_data" / f"cert_raw_{name}_L{L}.txt").read_text().splitlines():
                p = line.split()
                w = []
                for x in p[2:-2]:
                    i, j = map(int, x.split(":"))
                    w.append("%d,%d:%d,%d" % (*co[i], *co[j]))
                out.append(" ".join(p[:2] + w + p[-2:]))
            (HERE / "certificates" / f"{name}_L{L}.txt").write_text("\n".join(out) + "\n")


def main() -> None:
    if "--convert" in sys.argv:
        convert()
    res = {}
    a = a150_rows(T)
    data = {name: (lookup_rows(seed, T), None) for name, seed in SEEDS.items()}
    data["newton2"] = ([bytes(r) for r in literal_newton2_cell(T)], a)
    for name, (rows, drv) in data.items():
        for L in (1, 2, 3):
            res[f"{name}_L{L}"] = check(name, rows, drv, L)
            print(name, L, "kernels certified:", res[f"{name}_L{L}"])
    (HERE / "certificates" / "check.json").write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
