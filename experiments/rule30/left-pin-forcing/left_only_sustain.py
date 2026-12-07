"""Left-only sustain time T_L(W): the two-sided sustain time with the right half dropped.

Two-sided (finite-row-sustain/extremal_rows.py): T_c(W, f) = W + max over right halves R of
the zero run of the left completion L past W, where column -1 is c(t+1) XOR (c(t) OR x_1(t))
and x_1 comes from RHP(R, c). At a one-time that is NOT c(t+1) whatever x_1 is (the pin), and
at a zero-time it is c(t+1) XOR x_1(t). Dropping the right half replaces x_1 on the zero set
by a free bit u, so

    T_L(W, f) = W + max over all u of the zero run of the left completion past W,

with every other convention identical. T_L >= T_c always; T_L(W) finite for every W is
(PIN-Pi) for this tail and, by section 5 (b3) of the driven-LHP proof, excludes the word as
an eventual centre column with no use of the right half.

All u sequences of the needed length are enumerated at once in 64-bit words.
"""
import json, os, sys
import numpy as np

U = np.uint64
TMAX = 63


def left_only(word, phase, W, T=TMAX):
    p = len(word)
    c = [int(word[(t + phase) % p]) for t in range(T + 1)]
    zt = [t for t in range(T + 1) if c[t] == 0]
    n = len(zt)
    us = np.arange(1 << n, dtype=U)
    C = U(sum(b << t for t, b in enumerate(c)))
    pinned = U(sum((1 ^ c[t + 1]) << t for t in range(T) if c[t] == 1))
    A = np.full(len(us), pinned, dtype=U)            # column -1, times 0..T-1
    for j, t in enumerate(zt):
        if t < T:
            A |= ((us >> U(j)) & U(1)) << U(t)
    A &= U((1 << T) - 1)
    B = np.full(len(us), C, dtype=U)                 # column 0
    L = np.zeros((len(us), T), dtype=np.uint8)
    L[:, 0] = (A & U(1)).astype(np.uint8)
    for k in range(2, T + 1):
        m = U((1 << (T - k + 1)) - 1)
        A, B = ((A >> U(1)) ^ (A | B)) & m, A
        L[:, k - 1] = (A & U(1)).astype(np.uint8)
    tail = L[:, W:]
    nz = tail.any(axis=1)
    run = np.where(nz, tail.argmax(axis=1), tail.shape[1])
    best = int(run.max())
    return dict(word=word, phase=phase, W=W, K=best, T=W + best, capped=best >= T - W,
                n_free=n, n_extremal=int((run == best).sum()))


if __name__ == "__main__":
    words = sys.argv[1].split(",")
    Wmax = int(sys.argv[2])
    sat = {}
    sp = os.path.join(os.path.dirname(__file__), "..", "finite-row-sustain", "generated", "sustain_state.json")
    for r in json.load(open(sp))["results"]:
        if r["rule"] == 30 and r["status"] == "exact":
            sat[(r["word"], r["phase"], r["W"])] = r["T"]
    out = []
    for word in words:
        for W in range(0, Wmax + 1):
            row = []
            for f in range(len(word)):
                r = left_only(word, f, W)
                r["T_two_sided"] = sat.get((word, f, W))
                out.append(r)
                row.append(f"{r['T']}{'+' if r['capped'] else ''}/{r['T_two_sided']}")
            print(word, "W", W, "T_L/T_c per phase:", " ".join(row), flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(__file__), "left_only_sustain.json"), "w"), indent=1)
