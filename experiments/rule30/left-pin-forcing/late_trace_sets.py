"""Do the late column-1 traces of the driven half-line form one finite set, independent of W?

Λ(W, J) = { (x_1(W), ..., x_1(W+J-1)) of RHP(R, c) : R in {0,1}^W }. If, beyond some W0, the
sets Λ(W) of infinite late traces coincide (Λ(W) = Λ(W+p)) and are finite, then since the
row at time p of a width-W seed is a width-(W+p) seed, shift by p maps Λ into itself, every
trace is eventually periodic, and every finite seed settles. Measured here: |Λ(W, J)| for
growing J at fixed W, and whether Λ(W, J) = Λ(W + p, J).

Pre-registered (2026-10-01): if |Λ(W, J)| keeps growing with J at fixed W without
saturating, or Λ(W, J) != Λ(W + 4, J) at the largest W run, the finite-stable-set route is
not supported at this word.
"""
import json, os, sys
from multiprocessing import Pool

WORD = PHASE = W = T = None


def init(word, phase, w, t):
    global WORD, PHASE, W, T
    WORD, PHASE, W, T = word, phase, w, t


def trace(R):
    p = len(WORD)
    row = R
    out = 0
    for t in range(T):
        if t >= W:
            out |= (row & 1) << (t - W)
        c = int(WORD[(t + PHASE) % p])
        row = (((row << 1) | c) ^ (row | (row >> 1))) & ((1 << (W + t + 2)) - 1)
    return out


def late_set(word, phase, w, J, workers=10):
    with Pool(workers, initializer=init, initargs=(word, phase, w, w + J)) as pool:
        return set(pool.map(trace, range(1 << w), chunksize=4096))


if __name__ == "__main__":
    word, Ws, J = sys.argv[1], [int(x) for x in sys.argv[2].split(",")], int(sys.argv[3])
    Js = [j for j in (20, 40, 80, 160, 320, 640, 1280) if j <= J]
    res = {}
    for w in Ws:
        S = late_set(word, 0, w, J)
        counts = {j: len({s & ((1 << j) - 1) for s in S}) for j in Js}
        res[w] = (S, counts)
        print(word, "W", w, "distinct late traces by window J:", counts, flush=True)
    for a, b in zip(Ws, Ws[1:]):
        if b - a == len(word):
            Sa, Sb = res[a][0], res[b][0]
            for j in Js:
                A = {s & ((1 << j) - 1) for s in Sa}; B = {s & ((1 << j) - 1) for s in Sb}
                print(f"  J={j}: |Λ({a})|={len(A)} |Λ({b})|={len(B)} common={len(A & B)} "
                      f"Λ({a}) subset of Λ({b}): {A <= B}", flush=True)
    json.dump({str(w): res[w][1] for w in Ws}, open(f"late_trace_counts_{word}.json", "w"), indent=1)
