"""Every extremal row of the two-sided sustain problem, by enumeration of the right half.

Reduction. Fix the centre column x_0(t) = c(t) for t in [0, T]. Rule 30 is left-permutive,
x_{-1}(t) = x_0(t+1) XOR (x_0(t) OR x_1(t)), so the left half of the initial row is
determined by the centre column and column 1, and column 1 is the driven right half-line
RHP(R, c) of the right half R = (x_1(0), ..., x_W(0)). Write L_R(k) = x_{-k}(0) for the
left completion. A row supported in [-W, W] holds c through time T exactly when
L_R(k) = 0 for every W < k <= T (the cells x_{-k}(0) with k <= W are inside the support
and free). Hence

    T_c(W, phase) = W + max over R in {0,1}^W of Z_R(W),

where Z_R(W) is the length of the run of zeros of L_R starting at position W + 1. So the
overhang K(W) of sustain_sat.py is the longest zero run of a left completion just past
the support, maximised over the 2^W right halves, and every extremal row is one R. The
left half x_{-k}(0), 1 <= k <= W, of the extremal row is read off L_R.

Computation, vectorised over all R at once on uint64 words:
  * column 1 to time T from RHP(R, c), window of cells 1..T+1 (bit i is cell i+1); a
    cell beyond the window is zero at time 0 and cannot reach column 1 before time T+1;
  * columns -1, -2, ... as bit vectors over time (bit t is time t):
    col_{-1} = (C >> 1) ^ (C | X1) and col_{-k} = (A >> 1) ^ (A | B) with A = col_{-(k-1)},
    B = col_{-(k-2)}, each valid on times 0..T-k; L_R(k) is bit 0 of col_{-k}.
T + 1 <= 64 bits bounds the run at T <= 63.

Gates: L_R and T are checked against direct two-sided simulation for random R, and the
maxima against generated/sustain_state.json (the SAT sweep) for every W both cover.
Outputs generated/extremal_rows.json.
"""
from __future__ import annotations
import argparse, json, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sustain_sat import simulate_centre  # noqa: E402

TMAX = 63
U = np.uint64


def drive_bits(word, phase, T):
    p = len(word)
    return [int(word[(t + phase) % p]) for t in range(T + 1)]


def column1(Rs, c, T):
    """x_1(t) for t = 0..T as uint64 bit vectors, one per right half in Rs."""
    width = T + 1
    mask = U((1 << width) - 1)
    s = Rs.astype(U)
    X1 = np.zeros_like(s)
    for t in range(T + 1):
        X1 |= (s & U(1)) << U(t)
        left = ((s << U(1)) | U(c[t])) & mask
        s = (left ^ (s | (s >> U(1)))) & mask
    return X1


def left_completion(X1, c, T, kmax):
    """L_R(k) for k = 1..kmax as a (len(X1), kmax) uint8 array."""
    C = U(sum(b << t for t, b in enumerate(c)))
    tmask = lambda k: U((1 << (T - k + 1)) - 1) if T - k + 1 > 0 else U(0)
    out = np.zeros((len(X1), kmax), dtype=np.uint8)
    B = np.full_like(X1, C)                       # column 0
    A = ((B >> U(1)) ^ (B | X1)) & tmask(1)       # column -1
    out[:, 0] = (A & U(1)).astype(np.uint8)
    for k in range(2, kmax + 1):
        A, B = ((A >> U(1)) ^ (A | B)) & tmask(k), A
        out[:, k - 1] = (A & U(1)).astype(np.uint8)
    return out


def scan(word, phase, W, T=TMAX, chunk=1 << 22, keep=4096):
    """K(W), the number of extremal R, and up to `keep` of them with their left halves."""
    c = drive_bits(word, phase, T)
    best, count, rows = -1, 0, []
    hist = {}
    for lo in range(0, 1 << W, chunk):
        Rs = np.arange(lo, min(lo + chunk, 1 << W), dtype=np.uint64)
        L = left_completion(column1(Rs, c, T), c, T, T)
        tail = L[:, W:]                            # positions W+1 .. T
        nz = tail.any(axis=1)
        first = np.where(nz, tail.argmax(axis=1), tail.shape[1])  # zero-run length
        vals, cnts = np.unique(first, return_counts=True)
        for v, n in zip(vals.tolist(), cnts.tolist()):
            hist[v] = hist.get(v, 0) + n
        m = int(first.max())
        if m > best:
            best, count, rows = m, 0, []
        if m == best:
            idx = np.nonzero(first == best)[0]
            count += len(idx)
            for i in idx[: max(0, keep - len(rows))]:
                R = int(Rs[i])
                left = "".join(str(int(b)) for b in L[i, :W][::-1])  # x_{-W} .. x_{-1}
                right = "".join(str((R >> j) & 1) for j in range(W))  # x_1 .. x_W
                rows.append(left + str(c[0]) + right)
    capped = best >= T - W
    return dict(word=word, phase=phase, W=W, K=best, T=W + best, capped=capped,
                n_extremal=count, extremal_rows=rows, zero_run_hist=hist)


def gate_simulation(n=300, seed=7):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        word = ["0001", "0011", "0111"][rng.integers(3)]
        phase, W = int(rng.integers(4)), int(rng.integers(1, 9))
        T = 40
        c = drive_bits(word, phase, T)
        R = int(rng.integers(0, 1 << W))
        L = left_completion(column1(np.array([R], dtype=np.uint64), c, T), c, T, T)[0]
        # build the row: left half from L, centre c[0], right half R, zeros beyond
        bits = [int(L[k - 1]) for k in range(W, 0, -1)] + [c[0]] + [(R >> j) & 1 for j in range(W)]
        row = sum(b << i for i, b in enumerate(bits))
        col = simulate_centre(30, row, W, T)
        z = 0
        while W + z < T and L[W + z] == 0:
            z += 1
        Tz = W + z
        # the row holds c through Tz, and fails at Tz + 1 when L(W+z+1) = 1
        assert col[: Tz + 1] == c[: Tz + 1], (word, phase, W, R)
        if Tz < T:
            # left permutivity: the omitted cell x_{-(Tz+1)}(0) = 1 flips x_0(Tz+1)
            assert col[Tz + 1] != c[Tz + 1], (word, phase, W, R, Tz)
    return n


def gate_sat(results, state_path):
    if not os.path.exists(state_path):
        return 0
    sat = {(r["word"], r["phase"], r["W"]): r["T"]
           for r in json.load(open(state_path))["results"] if r["rule"] == 30 and r["status"] == "exact"}
    n = 0
    for r in results:
        k = (r["word"], r["phase"], r["W"])
        if k in sat and not r["capped"]:
            assert sat[k] == r["T"], (k, sat[k], r["T"])
            n += 1
    return n


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--Wmax", type=int, default=24)
    ap.add_argument("--words", default="0001,0011,0111")
    ap.add_argument("--phases", default="0,1,2,3")
    ap.add_argument("--Wmin", type=int, default=1)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    t0 = time.time()
    print("simulation gate:", gate_simulation(), "random rows agree", flush=True)
    results = []
    out = args.out or os.path.join(HERE, "generated", "extremal_rows.json")
    for W in range(args.Wmin, args.Wmax + 1):
        for word in args.words.split(","):
            for phase in [int(f) for f in args.phases.split(",")]:
                r = scan(word, phase, W)
                results.append(r)
                print(f"{word} f{phase} W={W} K={r['K']} T={r['T']} extremal={r['n_extremal']}"
                      f"{' CAPPED' if r['capped'] else ''} {time.time() - t0:.0f}s", flush=True)
        json.dump(dict(results=results), open(out, "w"))
    n = gate_sat(results, os.path.join(HERE, "generated", "sustain_state.json"))
    print("SAT-sweep agreement:", n, "(word, phase, W) maxima identical", flush=True)
    json.dump(dict(results=results, sat_agreements=n), open(out, "w"))


if __name__ == "__main__":
    main()
