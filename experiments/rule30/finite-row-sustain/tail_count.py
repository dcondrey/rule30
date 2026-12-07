"""How many distinct left-completion tails do the 2^W right halves produce?

By extremal_rows.py, K(W) is the longest zero run of L_R at positions W+1, W+2, ...,
maximised over the 2^W right halves R. If those tails behaved like 2^W independent fair
coin sequences, K(W) would be about W. Measured K(W) is a few units at W = 22. This script
measures the cause directly: N_J(W), the number of distinct words (L_R(W+1), ..., L_R(W+J))
over all R, for J = 1..Jmax, and Kd(W), the longest leading zero run over the distinct
words (which equals K(W)). log2 N_J(W) against J says how many bits of freedom the tail
has at each depth past the support; its saturation level is the effective number of
independent right halves.

The tail is a function of column 0, which is fixed, and column 1 alone, so N(W) is at most
the number of distinct column-1 traces x_1(0..T) over the same right halves. The script
records that count too (N_col1), and the count of distinct traces from time W on
(N_col1_late), to separate how much of the collapse is the driven half-line's own column-1
language and how much is added by left completion.

Outputs --out (default generated/tail_count.json).
"""
from __future__ import annotations
import argparse, json, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from extremal_rows import column1, left_completion, drive_bits, TMAX  # noqa: E402

U = np.uint64


def tails(word, phase, W, J, chunk=1 << 22):
    T = min(TMAX, W + J)
    J = T - W
    c = drive_bits(word, phase, T)
    seen = col1 = late = None
    for lo in range(0, 1 << W, chunk):
        Rs = np.arange(lo, min(lo + chunk, 1 << W), dtype=np.uint64)
        X1 = column1(Rs, c, T)
        L = left_completion(X1, c, T, T)[:, W:W + J].astype(np.uint64)
        packed = np.zeros(len(Rs), dtype=np.uint64)
        for j in range(J):
            packed |= L[:, j] << U(j)
        u, x, y = np.unique(packed), np.unique(X1), np.unique(X1 >> U(W))
        seen = u if seen is None else np.union1d(seen, u)
        col1 = x if col1 is None else np.union1d(col1, x)
        late = y if late is None else np.union1d(late, y)
    return seen, J, len(col1), len(late)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--Wmax", type=int, default=24)
    ap.add_argument("--J", type=int, default=40)
    ap.add_argument("--words", default="0001,0011,0111")
    ap.add_argument("--out", default=os.path.join(HERE, "generated", "tail_count.json"))
    args = ap.parse_args()
    out = []
    t0 = time.time()
    for W in range(2, args.Wmax + 1, 2):
        for word in args.words.split(","):
            for phase in range(4):
                seen, J, n_col1, n_late = tails(word, phase, W, args.J)
                # N_j for each prefix length j: distinct values of the low j bits
                Nj = [int(len(np.unique(seen & U((1 << j) - 1)))) for j in range(1, J + 1)]
                # leading zero run of each distinct tail = number of trailing zero bits
                z = np.zeros(len(seen), dtype=np.int64)
                rem = seen.copy()
                alive = np.ones(len(seen), dtype=bool)
                for j in range(J):
                    bit = (rem >> U(j)) & U(1)
                    alive &= bit == 0
                    z += alive
                Kd = int(z.max())
                out.append(dict(word=word, phase=phase, W=W, J=J, N_total=int(len(seen)),
                                log2_N_total=round(float(np.log2(len(seen))), 3),
                                N_by_depth=Nj, Kd=Kd, N_col1=n_col1, N_col1_late=n_late))
                print(f"{word} f{phase} W={W} distinct tails {len(seen)} "
                      f"(log2 {np.log2(len(seen)):.2f} of {W}) Kd={Kd} "
                      f"col1 traces {n_col1} late {n_late} N_1..6={Nj[:6]} "
                      f"{time.time() - t0:.0f}s", flush=True)
        json.dump(out, open(args.out, "w"), indent=1)


if __name__ == "__main__":
    main()
