"""Greatest pattern-safe window sets for the drive 01.

A window is cells 1..D of the right row at a zero-phase time. After one block G2 = U_1 o U_0 the
cells 1..D read only cells 1..D+2, so each window has exactly four successors, one per value of
cells D+1, D+2, and every actual right row (finite or infinite) follows a path in this graph.

For a periodic sample pattern a = a_0..a_(q-1), S_a is the greatest set of (phase i mod q, window)
states with sample bit (cell 1) equal to a_i and every successor (i+1 mod q, w') in S_a. A row whose
window ever lies in S_a at phase i has visible response a_i, a_(i+1), ... forever, whatever its
tail. Patterns: every primitive necklace of length q <= QMAX avoiding the forbidden sample factors
11 and 00000 (both proved for every row by trigger_01.py).

usage: uv run --offline --no-project --with numpy python safe01.py D [QMAX=10] [NPYDIR=.]
       writes safe01_D{D}.json here and NPYDIR/safe01_D{D}_union.npy (uint16 per window: 0 = not
       safe, else 1 + index of the first pattern whose safe set contains the window at some phase;
       2^(D+1) bytes, so keep it out of the tree for large D)
"""
import json
import sys
import time

import numpy as np


def g2_vec(y):
    y = ((y << np.uint64(1)) | np.uint64(0)) ^ (y | (y >> np.uint64(1)))
    y = ((y << np.uint64(1)) | np.uint64(1)) ^ (y | (y >> np.uint64(1)))
    return y


def necklaces(qmax):
    out = []
    for q in range(1, qmax + 1):
        for v in range(1 << q):
            s = "".join(str((v >> i) & 1) for i in range(q))
            rots = [s[i:] + s[:i] for i in range(q)]
            if s != min(rots) or len(set(rots)) != q:
                continue
            ext = s * (12 // q + 3)
            if "11" in ext or "00000" in ext:
                continue
            out.append(s)
    return out


def successors(D):
    w = np.arange(1 << D, dtype=np.uint64)
    mask = np.uint64((1 << D) - 1)
    return [(g2_vec(w | (np.uint64(e) << np.uint64(D))) & mask).astype(np.uint32) for e in range(4)]


def greatest(succ, D, a):
    q = len(a)
    bit0 = (np.arange(1 << D, dtype=np.uint32) & 1).astype(bool)
    S = [bit0 == bool(int(a[i])) for i in range(q)]
    rounds = 0
    while True:
        rounds += 1
        changed = False
        new = []
        for i in range(q):
            nxt = S[(i + 1) % q]
            keep = S[i].copy()
            for e in range(4):
                keep &= nxt[succ[e]]
            changed |= bool((keep != S[i]).any())
            new.append(keep)
        S = new
        if not changed or not any(s.any() for s in S):
            return S, rounds


def main():
    D = int(sys.argv[1])
    qmax = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    t0 = time.time()
    succ = successors(D)
    pats = necklaces(qmax)
    union = np.zeros(1 << D, np.uint16)
    out = {"D": D, "QMAX": qmax, "patterns_tested": pats, "safe": {}}
    for pi, a in enumerate(pats):
        S, rounds = greatest(succ, D, a)
        sizes = [int(s.sum()) for s in S]
        out["safe"][a] = {"sizes_by_phase": sizes, "rounds": rounds}
        if sum(sizes):
            anyp = np.zeros(1 << D, bool)
            for s in S:
                anyp |= s
            union[(union == 0) & anyp] = pi + 1
        print(f"D={D} pattern {a}: sizes {sizes} after {rounds} rounds ({time.time() - t0:.0f}s)", flush=True)
    out["union_size"] = int((union > 0).sum())
    here = __file__.rsplit("/", 1)[0]
    json.dump(out, open(f"{here}/safe01_D{D}.json", "w"), indent=1)
    npydir = sys.argv[3] if len(sys.argv) > 3 else here
    np.save(f"{npydir}/safe01_D{D}_union.npy", union)
    print(f"union of safe windows at D={D}: {out['union_size']} of {1 << D}")


if __name__ == "__main__":
    main()
