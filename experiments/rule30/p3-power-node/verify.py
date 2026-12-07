"""Independent checks for Part A (decimation-window collisions).

1. Source agreement: WDR payload versus depth24h_column.bin (full 33,464,991-bit
   overlap) and versus rule30_center_8388608.bin, plus a fresh big-int Rule 30
   simulation of the first SIM bits.
2. Every reported c-witness re-verified from the raw bits (and from depth24h
   when 2n+1 < 33,464,991).
3. A second implementation of maxR (dictionary grouping, no sorting, no bit
   interleaving) compared with decim_collide at N = 2^21 for c and controls.

Run from 13-rule30:  uv run python experiments/rule30/p3-power-node/verify.py
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
A20 = HERE.parent.parent / "attack-series/frontier_attack/a20_deep_simulation"
WDR = A20 / "ref/wdr_billion.bin"
DEEP = A20 / "depth24h_column.bin"
ARCH = HERE.parent.parent / "rule30-subword-extended/rule30_center_8388608.bin"
N1 = 33_464_991
SIM = 20_000


def msb_bits(raw: bytes, offset: int, n: int) -> bytearray:
    out = bytearray(n)
    for i in range(n):
        out[i] = (raw[offset + (i >> 3)] >> (7 - (i & 7))) & 1
    return out


def lsb_bits(raw: bytes, n: int) -> bytearray:
    out = bytearray(n)
    for i in range(n):
        out[i] = (raw[i >> 3] >> (i & 7)) & 1
    return out


def simulate30(n: int) -> bytearray:
    """Centre column of Rule 30 from a single 1; cell x is bit (x + n) of the row."""
    row = 1 << n
    out = bytearray(n)
    for t in range(n):
        out[t] = (row >> n) & 1
        l, r = row << 1, row >> 1  # bit i of l is cell i-1 (left neighbour), of r is cell i+1
        row = (l ^ (row | r)) & ((1 << (2 * n + 1)) - 1)
    return out


def ell(n: int) -> int:
    return n.bit_length()


def check_sources() -> dict:
    raw_w = WDR.read_bytes()
    raw_d = DEEP.read_bytes()
    nd = min(N1, len(raw_d) * 8)
    wd = msb_bits(raw_w, 239, nd)
    dd = msb_bits(raw_d, 0, nd)
    mism_deep = sum(1 for i in range(nd) if wd[i] != dd[i])
    raw_a = ARCH.read_bytes()
    na = len(raw_a) * 8
    aa = lsb_bits(raw_a, na)
    mism_arch = sum(1 for i in range(na) if wd[i] != aa[i])
    sim = simulate30(SIM)
    mism_sim = sum(1 for i in range(SIM) if sim[i] != wd[i])
    return {"wdr_sha256": hashlib.sha256(raw_w).hexdigest(),
            "depth24h_bits_compared": nd, "depth24h_mismatches": mism_deep,
            "archive8M_bits_compared": na, "archive8M_mismatches": mism_arch,
            "fresh_simulation_bits": SIM, "fresh_simulation_mismatches": mism_sim}, wd, dd


def check_witnesses(wd: bytearray, dd: bytearray) -> list:
    raw_w = WDR.read_bytes()
    results = []
    for path in sorted(glob.glob(str(HERE / "runs/c_N*_k*.jsonl"))):
        for line in open(path):
            rec = json.loads(line)
            if rec.get("summary") or rec.get("hist"):
                continue
            R, (a, b) = rec["maxR"], rec["witness"]
            if R < 0:
                continue
            need = 2 * max(a, b) + 2
            if need <= len(wd):
                src = wd
            else:
                class _Lazy:
                    def __getitem__(self, i):
                        return (raw_w[239 + (i >> 3)] >> (7 - (i & 7))) & 1
                src = _Lazy()
            k, br = rec["k"], rec["branch"]
            ok = (ell(a) == ell(b) == rec["ell"] and a % (1 << k) == b % (1 << k)
                  and all(src[a + j] == src[b + j] for j in range(-R, R + 1))
                  and src[2 * a + br] != src[2 * b + br])
            two_source = need <= len(dd)
            if two_source:
                ok = ok and all(dd[a + j] == dd[b + j] for j in range(-R, R + 1)) \
                    and dd[2 * a + br] != dd[2 * b + br]
            assert ok, (path, rec)
            results.append({"N": rec["N"], "k": k, "ell": rec["ell"], "branch": br, "R": R,
                            "pair": [a, b], "two_sources": two_source})
    return results


def splitmix_bits(seed: int, n: int) -> bytearray:
    s, out, M = seed, bytearray(n), (1 << 64) - 1
    for w in range((n + 63) // 64):
        s = (s + 0x9E3779B97F4A7C15) & M
        z = s
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & M
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & M
        z ^= z >> 31
        for i in range(64):
            if 64 * w + i < n:
                out[64 * w + i] = (z >> i) & 1
    return out


def control(name: str, n: int, c: bytearray) -> bytearray:
    if name == "c":
        return c[:n]
    if name == "bern:1":
        return splitmix_bits(1, n)
    if name == "tm":
        return bytearray(bin(i).count("1") & 1 for i in range(n))
    if name == "champ":
        out, m = [], 1
        while len(out) < n:
            out.extend(int(ch) for ch in format(m, "b"))
            m += 1
        return bytearray(out[:n])
    if name == "rule90":
        return bytearray([1] + [0] * (n - 1))
    if name == "dlog":
        return bytearray([c[0]] + [c[ell(i) - 1] for i in range(1, n)])
    if name == "dpow:4":
        def r4(i):
            m = int(round(i ** 0.25))
            while m ** 4 > i:
                m -= 1
            while (m + 1) ** 4 <= i:
                m += 1
            return m
        return bytearray(c[r4(i)] for i in range(n))
    if name == "ebit":
        return bytearray([0] + [(i >> (ell(i) // 2)) & 1 for i in range(1, n)])
    raise ValueError(name)


def max_r_dict(x: bytearray, n_total: int, k: int) -> dict:
    """Second implementation: for each (ell, branch), grow R until no group of equal
    (residue, window) contains both outputs. Returns {(ell, branch): maxR}."""
    nmax = (n_total - 2) // 2
    res = {}
    for L in range(6, ell(nmax) + 1):
        lo, hi = max(1 << (L - 1), 31), min((1 << L) - 1, nmax)
        if lo > hi:
            continue
        ns = range(lo, hi + 1)
        for br in (0, 1):
            best = -2
            # R = -1: groups by residue only
            for R in range(-1, 32):
                groups = {}
                found = False
                for n in ns:
                    key = (n % (1 << k), bytes(x[n - R:n + R + 1]) if R >= 0 else b"")
                    o = x[2 * n + br]
                    prev = groups.get(key)
                    if prev is None:
                        groups[key] = o
                    elif prev != o and prev != 2:
                        groups[key] = 2
                        found = True
                if not found:
                    break
                best = R
            res[(L, br)] = best
    return res


def compare_impls(c: bytearray) -> list:
    n_total = 1 << 21
    binary = Path(os.environ.get("DECIM_BINARY", HERE / "decim_collide"))
    out = []
    for name in ("c", "bern:1", "tm", "champ", "rule90", "dlog", "dpow:4", "ebit"):
        x = control(name, n_total, c)
        py = max_r_dict(x, n_total, 2)
        for env in (None, {"DECIM_SUB_THRESHOLD": "20000"}):  # second run forces sub-buckets
            proc = subprocess.run([str(binary), name, str(n_total), "2", str(WDR)],
                                  capture_output=True, text=True, check=True,
                                  env=None if env is None else {**os.environ, **env})
            cc = {}
            for line in proc.stdout.splitlines():
                rec = json.loads(line)
                if not rec.get("summary") and not rec.get("hist"):
                    cc[(rec["ell"], rec["branch"])] = rec["maxR"]
            assert cc == py, (name, env, {k: (cc.get(k), py.get(k)) for k in set(cc) | set(py) if cc.get(k) != py.get(k)})
        out.append({"seq": name, "N": n_total, "k": 2, "cells_agreeing": len(py),
                    "max_over_ell": [max(v for (L, b), v in py.items() if b == br) for br in (0, 1)]})
        print("impl agreement", name, out[-1]["max_over_ell"], file=sys.stderr)
    return out


def main() -> None:
    src, wd, dd = check_sources()
    print("sources", src, file=sys.stderr)
    assert src["depth24h_mismatches"] == 0 and src["archive8M_mismatches"] == 0 \
        and src["fresh_simulation_mismatches"] == 0
    wit = check_witnesses(wd, dd)
    print("witnesses verified", len(wit), file=sys.stderr)
    impl = compare_impls(wd[: 1 << 21])
    json.dump({"sources": src, "witnesses": wit, "second_implementation": impl},
              open(HERE / "verification.json", "w"), indent=1)
    print("ok")


if __name__ == "__main__":
    main()
