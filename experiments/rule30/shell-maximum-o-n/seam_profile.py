# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy"]
# ///
"""Prefix area, half-seam cross term and aligned-block profile of the Rule 30 shells.

Registered in PREREGISTRATION-aligned-block-seam.md before this file existed.
Measures only what is recorded nowhere: A (prefix area), the decomposition of a
shell's integrated energy at its half boundary, and L(K, j), the sum of absolute
aligned-block sums at depth j. M, D and I come out of the same pass and are
asserted against shell-screen.json rather than re-reported.

Source is the same 10^9-bit centre column shell_screen.py reads, with the same
witness check.
"""
import argparse
import json
import math
import pathlib
import sys
from itertools import product

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
WDR = REPO / "experiments/attack-series/frontier_attack/a20_deep_simulation/ref/wdr_billion.bin"
WDR_OFFSET = 239
WDR_BITS = 10**9
WITNESS = "11011100110001011001001110101"
K_MIN, K_MAX = 10, 28
CONTROL_K_MAX = 24
CHUNK_LOG = 24
SEED = 20260920

S1_BAND = 0.10
S1_MIN_BLOCKS_LOG = 12


def m_exact(j):
    """Mean |S_n| for a simple random walk of n = 2^j steps, exactly."""
    n = 1 << j
    if n == 1:
        return 1.0
    lc = math.lgamma(n + 1) - 2 * math.lgamma(n // 2 + 1)
    return n * math.exp(lc - n * math.log(2))


def check_law():
    """Exhaustive check of the four-coordinate law before it is used."""
    def summ(w):
        S = D = A = I = 0
        for x in w:
            S += x
            A += S
            I += S * S
        return len(w), S, A, I

    pairs = 0
    for nu in range(6):
        for nv in range(6):
            for u in product((1, -1), repeat=nu):
                for v in product((1, -1), repeat=nv):
                    n_u, D_u, A_u, I_u = summ(u)
                    n_v, D_v, A_v, I_v = summ(v)
                    n, D, A, I = summ(u + v)
                    pairs += 1
                    if (n, D, A, I) != (n_u + n_v, D_u + D_v,
                                        A_u + n_v * D_u + A_v,
                                        I_u + n_v * D_u ** 2 + 2 * D_u * A_v + I_v):
                        raise SystemExit(f"four-coordinate law fails on {u} {v}")
    return pairs


def exact_dot(run):
    """sum(run^2) as a Python int, without int64 overflow.

    IMPORTANT: the all-ones and biased controls reach sum(S^2) ~ 1e21 at k = 24,
    past int64, so the partial sums are sized from the actual maximum rather
    than taken in one np.dot.
    """
    m = int(np.abs(run).max()) if run.size else 0
    if m == 0:
        return 0
    span = max(1, min(run.size, (1 << 62) // (m * m + 1)))
    total = 0
    for off in range(0, run.size, span):
        part = run[off:off + span]
        total += int(np.dot(part, part))
    return total


def combine(a, b):
    """(n, D, A, I) of the concatenation, by the exact law."""
    n_u, D_u, A_u, I_u = a
    n_v, D_v, A_v, I_v = b
    return (n_u + n_v, D_u + D_v,
            A_u + n_v * D_u + A_v,
            I_u + n_v * D_u * D_u + 2 * D_u * A_v + I_v)


def scan(signed_chunks, depth_max):
    """One pass over +-1 chunks.

    Returns the four-coordinate summary, the running maximum |prefix sum| with
    its argument, and the aligned-block profile L[j] for j = 0..depth_max.
    Every chunk must have length 2^CHUNK_LOG except possibly the last, and the
    block folding is aligned to the start of the sequence.
    """
    acc = (0, 0, 0, 0)
    best = best_u = 0
    L = [0] * (depth_max + 1)
    carries = []  # one folded block sum per whole chunk, for depths above CHUNK_LOG
    for chunk in signed_chunks:
        run = np.cumsum(chunk, dtype=np.int64)
        base = acc[1]
        absrun = np.abs(run + base)
        i = int(np.argmax(absrun))
        if int(absrun[i]) > best:
            best, best_u = int(absrun[i]), acc[0] + i + 1
        acc = combine(acc, (int(chunk.size), int(run[-1]),
                            int(run.sum()), exact_dot(run)))
        cur = chunk.astype(np.int64)
        j = 0
        while j <= depth_max and cur.size:
            L[j] += int(np.abs(cur).sum())
            if cur.size == 1:
                carries.append(int(cur[0]))
                break
            cur = cur[0::2] + cur[1::2]
            j += 1
    # depths above the chunk: fold the per-chunk totals
    if carries and len(carries) > 1:
        cur = np.array(carries, dtype=np.int64)
        j = CHUNK_LOG + 1
        while j <= depth_max and cur.size > 1:
            cur = cur[0::2] + cur[1::2]
            L[j] += int(np.abs(cur).sum())
            j += 1
    return acc, best, best_u, L


def chunks_from_bits(bits):
    step = 1 << CHUNK_LOG
    for off in range(0, bits.size, step):
        yield bits[off:off + step]


def packed():
    raw = np.memmap(WDR, dtype=np.uint8, mode="r")
    p = raw[WDR_OFFSET:WDR_OFFSET + WDR_BITS // 8]
    head = "".join(map(str, np.unpackbits(p[:4])[:29]))
    if head != WITNESS:
        raise SystemExit("WDR prefix does not match the witness; wrong offset")
    return p


def signed_slice(p, start, length):
    """Signed +-1 bits [start, start+length) as one int8 array."""
    if start % 8 or length % 8:
        raise SystemExit("shell boundaries must be byte aligned")
    bits = np.unpackbits(p[start // 8:(start + length) // 8])
    return bits.astype(np.int8) * 2 - 1


def control_word(kind, n, rng, k):
    if kind == "ones":
        return np.ones(n, dtype=np.int8)
    if kind == "iid":
        return (rng.integers(0, 2, n, dtype=np.int8) * 2 - 1)
    if kind == "biased":
        p = 0.5 + 1.0 / k
        return np.where(rng.random(n) < p, 1, -1).astype(np.int8)
    raise SystemExit(kind)


def measure(word_for_k, ks, depth_cap=None):
    out = []
    for k in ks:
        N = 1 << k
        x = word_for_k(k)
        dmax = k if depth_cap is None else min(k, depth_cap)
        whole, M, u_star, L = scan(chunks_from_bits(x), dmax)
        half = N // 2
        su, _, _, _ = scan(chunks_from_bits(x[:half]), 0)
        sv, _, _, _ = scan(chunks_from_bits(x[half:]), 0)
        if combine(su, sv) != whole:
            raise SystemExit(f"half summaries do not compose to the shell at k={k}")
        n_u, D_u, A_u, I_u = su
        n_v, D_v, A_v, I_v = sv
        X = half * D_u * D_u + 2 * D_u * A_v
        Y = 2 * D_u * A_v
        if I_u + X + I_v != whole[3]:
            raise SystemExit(f"cross term does not close at k={k}")
        out.append(dict(k=k, length=N, M=M, u_star=u_star,
                        D=whole[1], A=whole[2], I=whole[3],
                        D_u=D_u, A_u=A_u, I_u=I_u,
                        D_v=D_v, A_v=A_v, I_v=I_v,
                        X=X, Y=Y,
                        s=X / whole[3] if whole[3] else None,
                        a=whole[2] / 2.0 ** (1.5 * k),
                        L=L,
                        r=[L[j] / ((1 << (k - j)) * m_exact(j)) for j in range(dmax + 1)]))
        print(f"  k={k:2d} M={M} D={whole[1]} A={whole[2]} I={whole[3]} "
              f"Y={Y} sign={1 if Y > 0 else (-1 if Y < 0 else 0)}", flush=True)
    return out


def screens(rows, label):
    s1 = dict(id="S1", band=S1_BAND, min_blocks=1 << S1_MIN_BLOCKS_LOG,
              violations=[], max_dev=0.0, tested=0, structural_excluded=0)
    for row in rows:
        k = row["k"]
        # j = 0 is excluded, not counted: L(K, 0) = 2^K and m_0 = 1, so r(K, 0) = 1
        # identically and no data can move it. Counting it inflated the reported
        # pair count by one per shell while the document called it structural.
        s1["structural_excluded"] += 1
        for j in range(1, max(0, k - S1_MIN_BLOCKS_LOG) + 1):
            if j >= len(row["r"]):
                break
            dev = abs(row["r"][j] - 1.0)
            s1["tested"] += 1
            s1["max_dev"] = max(s1["max_dev"], dev)
            if dev > S1_BAND:
                s1["violations"].append(dict(k=k, j=j, r=row["r"][j]))
    s1["refuted"] = bool(s1["violations"])

    ys = [row["Y"] for row in rows if row["k"] >= 10]
    signs = sorted({1 if y > 0 else (-1 if y < 0 else 0) for y in ys})
    s2 = dict(id="S2", signs=signs, n=len(ys), refuted=(len(signs) == 1))
    print(f"[{label}] S1 tested={s1['tested']} max|r-1|={s1['max_dev']:.4f} "
          f"refuted={s1['refuted']}; S2 signs={signs} refuted={s2['refuted']}")
    return dict(S1=s1, S2=s2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE / "seam-profile.json"))
    ap.add_argument("--kmax", type=int, default=K_MAX)
    ap.add_argument("--controls", action="store_true", default=True)
    ap.add_argument("--no-controls", dest="controls", action="store_false")
    args = ap.parse_args()

    pairs = check_law()
    print(f"four-coordinate law checked on {pairs} word pairs, 0 violations")

    p = packed()
    ks = list(range(K_MIN, args.kmax + 1))
    print("centre column:")
    centre = measure(lambda k: signed_slice(p, 1 << k, 1 << k), ks)

    ref = json.load(open(HERE / "shell-screen.json"))["centre"]
    ref_by_k = {r["k"]: r for r in ref}
    for row in centre:
        r = ref_by_k.get(row["k"])
        if r and not r.get("partial"):
            for field in ("M", "u_star", "D", "I"):
                if r[field] != row[field]:
                    raise SystemExit(
                        f"k={row['k']} {field}: {row[field]} != recorded {r[field]}")
    print(f"  agrees with shell-screen.json on M, u_star, D, I for k={K_MIN}..{args.kmax}")

    res = dict(source=str(WDR.relative_to(REPO)), witness=WITNESS,
               k_range=[K_MIN, args.kmax], centre=centre,
               centre_screens=screens(centre, "centre"), controls={})

    if args.controls:
        cks = [k for k in ks if k <= CONTROL_K_MAX]
        for kind in ("iid", "ones", "biased"):
            rng = np.random.default_rng(SEED)
            print(f"control {kind}:")
            rows = measure(lambda k, _k=kind, _r=rng: control_word(_k, 1 << k, _r, k), cks)
            res["controls"][kind] = dict(rows=rows, screens=screens(rows, kind))

    out = pathlib.Path(args.out)
    out.write_text(json.dumps(res, indent=1) + "\n")
    print("wrote", out)


if __name__ == "__main__":
    main()
