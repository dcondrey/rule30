"""Semi-coupled 001 census: forced left pins plus the right half's phase-1 sample language.

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with numpy --with python-sat python -B joint.py [k0] [depth] [N]

Right side.  Under the drive (001) from phase 0, e_k = x_2(3k) = x_1(3k+1).  The set R(k0, m)
of words (e_k0, ..., e_(k0+m-1)) realised by some right row (cells free, finite or infinite)
is computed as a trie by incremental SAT, through length `depth`.  R(k0+1, m) is contained
in R(k0, m) (the row after one block is again a right row).

Left side.  The pin at phase 1 reads x_(-1)(3k+1) = 1 XOR e_k, i.e. low(x) at phase 1 of
macro k is 1 XOR e_(k0+k).  Starting the wall map at time T0 + 3 k0 (k0 >= 8, phase 0)
from an arbitrary finite x, the joint lifetime is the number of steps until either a
pin fails (phase 0 -> 0, phase 2 -> 1) or the phase-1 parity word leaves 1 XOR R.  An
orbit that reaches the trie depth is reported separately (no claim beyond the depth).
Any finite configuration with centre eventually (001)^infinity gives, at block k0 after
the onset, a finite x whose joint lifetime is infinite.  Writes joint-<k0>-<N>.json.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cascade import CNF  # noqa: E402

U = np.uint64
ONE = U(1)


def right_trie(k0, depth):
    T = 3 * (k0 + depth - 1)
    f = CNF()
    cur = {i: f.new() for i in range(1, T + 3)}
    samples = {}
    for t in range(T + 1):
        if t % 3 == 0 and t // 3 >= k0:
            samples[t // 3 - k0] = cur[2]
        if t == T:
            break
        cur[0] = f.const((0, 0, 1)[t % 3])
        nxt = {}
        for i in range(1, T + 2 - t):
            nxt[i] = f.XOR(cur[i - 1], f.OR(cur[i], cur[i + 1]))
        cur = nxt
    # trie: node 0 = empty word; child[node][bit] = node id or -1
    child = [[-1, -1]]
    level = [(0, [])]
    counts = [1]
    with Solver(name="cd19", bootstrap_with=f.clauses) as s:
        for m in range(depth):
            nxt_level = []
            for node, word in level:
                for b in (0, 1):
                    w = word + [b]
                    assum = [samples[i] if bit else -samples[i] for i, bit in enumerate(w)]
                    if s.solve(assumptions=assum):
                        child.append([-1, -1])
                        child[node][b] = len(child) - 1
                        nxt_level.append((len(child) - 1, w))
            level = nxt_level
            counts.append(len(level))
    return np.array(child, dtype=np.int64), counts


def h_np(x, c):
    out = (x >> ONE) ^ (x | (x << ONE))
    if c:
        out ^= (x & ONE) ^ ONE
    return out


def census(child, depth, n_bits):
    total = 1 << n_bits
    x = np.arange(total, dtype=U)
    idx = np.arange(total, dtype=np.int64)
    node = np.zeros(total, dtype=np.int64)
    death = np.full(total, -1, dtype=np.int32)
    reason = np.zeros(total, dtype=np.int8)  # 1 pin, 2 right language
    horizon = min(3 * depth, 62 - n_bits)
    for t in range(horizon):
        ph = t % 3
        if ph == 0:
            ok = (x & ONE) == U(0)
            r = 1
        elif ph == 2:
            ok = (x & ONE) == U(1)
            r = 1
        else:
            e = (1 - (x & ONE)).astype(np.int64)
            nxt = child[node, e]
            ok = nxt >= 0
            node = np.where(ok, nxt, node)
            r = 2
        death[idx[~ok]] = t
        reason[idx[~ok]] = r
        x, idx, node = x[ok], idx[ok], node[ok]
        if x.size == 0:
            break
        x = h_np(x, (0, 0, 1)[ph])
    survivors = int(x.size)
    death[idx] = horizon  # reached the horizon (trie depth or 64-bit limit); lower bound only
    per_n = []
    for n in range(n_bits + 1):
        seg = death[: 1 << n]
        j = int(seg.argmax())
        per_n.append({"n": n, "L": int(seg[j]), "argmax": j})
    return {"horizon": horizon, "survivors_at_horizon": survivors,
            "survivor_examples": idx[:10].tolist(),
            "deaths_by_reason": {"pin": int((reason == 1).sum()), "right_language": int((reason == 2).sum())},
            "L_of_n": per_n}


def main():
    k0 = int(sys.argv[1]) if len(sys.argv) > 1 else 16
    depth = int(sys.argv[2]) if len(sys.argv) > 2 else 24
    n_bits = int(sys.argv[3]) if len(sys.argv) > 3 else 20
    t0 = time.time()
    child, counts = right_trie(k0, depth)
    print("trie level counts", counts, f"{time.time() - t0:.0f}s", flush=True)
    res = census(child, depth, n_bits)
    out = {"date": "2026-10-07", "k0": k0, "depth": depth, "n_bits": n_bits,
           "right_word_counts_by_length": counts, **res}
    (HERE / f"joint-{k0}-{n_bits}.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "L_of_n"}))
    print("L(n):", [d["L"] for d in res["L_of_n"]])


if __name__ == "__main__":
    main()
