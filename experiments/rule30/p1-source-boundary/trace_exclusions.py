"""Exact right-trace exclusion languages under a periodic centre drive.

For a rule R in {30, 210, 90}, a centre word w of period p and a phase j, every
initial right row of width N is evolved N steps with the centre prescribed as
w[(j+t) mod p]; the column-1 word of length N is recorded.  The row at time 0 is
arbitrary (surjectivity plus a free left half-plane), so the recorded set is the
exact language of column-1 words starting at phase j, and its prefixes are the
exact languages of every shorter length.  A factor at offset k of a phase-j word
is a prefix of some phase-(j+k) word, so the phase-free factor language of
length L is the union over phases of the length-L prefixes.

Output: trace_exclusions.json (N = 2p+4, rules 30/210/90) or, with --extend,
sample_extension.json (N = 24, rules 30/210, zero-set sample words).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from itertools import product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "alt-trace-frontier"))
from sample_filter import minimal_forbidden as relaxed_minimal_forbidden  # noqa: E402


def step(row: np.ndarray, c: int, rule: int, width: int) -> np.ndarray:
    """One step on all rows; bit i-1 of a row is cell i.  The centre value c is
    the left input of cell 1; the returned rows are valid on width-1 cells."""
    left = (row << np.uint32(1)) | np.uint32(c)
    right = row >> np.uint32(1)
    if rule == 30:
        new = left ^ (row | right)
    elif rule == 210:
        new = left ^ (~row & right)
    elif rule == 90:
        new = left ^ right
    else:
        raise ValueError(rule)
    return new & np.uint32((1 << (width - 1)) - 1)


def trace_words(word: str, phase: int, N: int, rule: int) -> np.ndarray:
    """Sorted distinct column-1 words (bit N-1-t = x(t,1)) over all 2^N rows."""
    p = len(word)
    row = np.arange(1 << N, dtype=np.uint32)
    acc = np.zeros(1 << N, dtype=np.uint32)
    width = N
    for t in range(N):
        acc = (acc << np.uint32(1)) | (row & np.uint32(1))
        if t < N - 1:
            row = step(row, int(word[(phase + t) % p]), rule, width)
            width -= 1
    return np.unique(acc)


def gather_bits(acc: np.ndarray, N: int, idx: list[int]) -> np.ndarray:
    """Word formed by the bits of acc at times idx (time t is bit N-1-t)."""
    out = np.zeros(acc.shape, dtype=np.uint32)
    for t in idx:
        out = (out << np.uint32(1)) | ((acc >> np.uint32(N - 1 - t)) & np.uint32(1))
    return np.unique(out)


def language_tables(words_by_phase: dict[int, np.ndarray], N: int) -> list[np.ndarray]:
    """tables[L] is a bool array of size 2^L: realizable words of length L."""
    tables: list[np.ndarray] = [np.ones(1, dtype=bool)]
    for L in range(1, N + 1):
        tab = np.zeros(1 << L, dtype=bool)
        for arr in words_by_phase.values():
            tab[np.unique(arr >> np.uint32(N - L))] = True
        tables.append(tab)
    return tables


def minimal_forbidden(tables: list[np.ndarray]) -> list[str]:
    out: list[str] = []
    for L in range(1, len(tables)):
        tab = tables[L]
        prev = tables[L - 1]
        u = np.arange(1 << L, dtype=np.int64)
        mask = (1 << (L - 1)) - 1
        minimal = (~tab) & prev[u >> 1] & prev[u & mask]
        out.extend(format(int(v), f"0{L}b") for v in np.nonzero(minimal)[0])
    return out


def necklaces(p: int) -> list[str]:
    seen = set()
    out = []
    for bits in product("01", repeat=p):
        w = "".join(bits)
        canon = min(w[i:] + w[:i] for i in range(p))
        if canon in seen:
            continue
        seen.add(canon)
        out.append(canon)
    return out


def primitive_period(w: str) -> int:
    p = len(w)
    for d in range(1, p + 1):
        if p % d == 0 and w == (w[:d] * (p // d)):
            return d
    return p


def analyse(word: str, N: int, rule: int, full: bool = True) -> dict:
    p = len(word)
    by_phase = {j: trace_words(word, j, N, rule) for j in range(p)}
    res = {"word": word, "period": p, "primitive_period": primitive_period(word),
           "rule": rule, "N": N}
    if full:
        tables = language_tables(by_phase, N)
        mff = minimal_forbidden(tables)
        res.update({
            "realizable_counts_by_length": {str(L): int(tables[L].sum()) for L in range(1, N + 1)},
            "minimal_forbidden": mff,
            "minimal_forbidden_count": len(mff),
            "min_excluded_length": min((len(u) for u in mff), default=None),
            "phase_realizable_full_words": {str(j): int(a.size) for j, a in by_phase.items()},
        })
    if "0" in word:
        samples = {}
        for j in range(p):
            if word[j] != "0":
                continue
            idx = [t for t in range(N) if word[(j + t) % p] == "0"]
            samples[j] = (len(idx), gather_bits(by_phase[j], N, idx))
        m = min(n for n, _ in samples.values())
        stables = language_tables({j: a >> np.uint32(n - m) for j, (n, a) in samples.items()}, m)
        smff = minimal_forbidden(stables)
        res["sample"] = {
            "exact_sample_length": m,
            "minimal_forbidden": smff,
            "minimal_forbidden_count": len(smff),
            "min_excluded_length": min((len(u) for u in smff), default=None),
            "realizable_counts_by_length": {str(L): int(stables[L].sum()) for L in range(1, m + 1)},
        }
        if rule == 30:
            rel = ["".join(map(str, u)) for u in relaxed_minimal_forbidden(word, maxlen=m)]
            res["sample"]["relaxed_minimal_forbidden"] = rel
            res["sample"]["relaxed_all_exact_forbidden"] = all(
                not stables[len(u)][int(u, 2)] for u in rel)
            latch_only = [u for u in smff if any(r in u for r in rel)]
            res["sample"]["latch_only"] = latch_only
            res["sample"]["cone_only"] = [u for u in smff if u not in latch_only]
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--extend", action="store_true", help="N=24 sample extension, rules 30/210")
    ap.add_argument("--pmax", type=int, default=8)
    ap.add_argument("--N", type=int, default=24)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    t0 = time.time()
    results = []
    if args.extend:
        for p in range(2, args.pmax + 1):
            for w in necklaces(p):
                if "0" not in w or "1" not in w:
                    continue
                for rule in (30, 210):
                    r = analyse(w, args.N, rule, full=False)
                    results.append(r)
                    print(f"[{time.time()-t0:8.1f}s] extend p={p} w={w} rule={rule} "
                          f"m={r['sample']['exact_sample_length']} "
                          f"smff={r['sample']['minimal_forbidden_count']}", flush=True)
        out = Path(args.out or HERE / "sample_extension.json")
    else:
        for p in range(2, args.pmax + 1):
            for w in necklaces(p):
                for rule in (30, 210, 90):
                    r = analyse(w, 2 * p + 4, rule)
                    results.append(r)
                    print(f"[{time.time()-t0:8.1f}s] p={p} w={w} rule={rule} "
                          f"mff={r['minimal_forbidden_count']} minlen={r['min_excluded_length']} "
                          f"smff={r.get('sample', {}).get('minimal_forbidden_count')}", flush=True)
        out = Path(args.out or HERE / "trace_exclusions.json")
    out.write_text(json.dumps({"date": "2026-09-29", "wall_seconds": time.time() - t0,
                               "results": results}, indent=1))
    print("wrote", out, f"{time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
