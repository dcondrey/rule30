"""Independent re-derivation of the step 8 / step 9 census of attempt-density-rigidity.md.

Own enumeration of the HC5 language (no 11, no 00000) by a state automaton, own reconstruction
laid out as a full (time, depth) array per word, rule-consistency check of that array, then:
  (a) frame realizability per (parity, e, c, d) with the longest zero run beyond the edge,
  (b) widths killed by the per-time phase test (Z zeros beyond, t in [14, M-w]),
  (c) missing 6-bit patterns per position, both parities,
  (d) aligned-pair maxima P_j.
Usage: uv run --no-project --with numpy python refute_density-rigidity_frames.py [L] [Z]
"""
import sys
import numpy as np

L = int(sys.argv[1]) if len(sys.argv) > 1 else 30
Z = int(sys.argv[2]) if len(sys.argv) > 2 else 3
T = 2 * L
M = 2 * L - 1
FRAME = lambda c, d: (1, 1, 0, c, 1, c, c, 0, d, 1, c ^ d)


def hc5_words(n):
    """Automaton state = trailing zero count (0..4); bit 1 allowed unless previous bit was 1."""
    words = []

    def rec(prefix, trailing_zeros, last):
        if len(prefix) == n:
            words.append(prefix)
            return
        if trailing_zeros < 4:
            rec(prefix + (0,), trailing_zeros + 1, 0)
        if last == 0:
            rec(prefix + (1,), 0, 1)

    rec((), 0, 0)
    return np.array(words, np.uint8)


rho = hc5_words(L)
N = len(rho)
print(f"HC5 words of length {L}: {N}  (doc: 527333)")
# transfer-matrix cross-count
cnt = {0: 1}  # state: trailing zeros after a leading 1 is 0; start state 'last=0, tz=0' also allows 1
# states (last, tz): start = (0, 0)
states = {(0, 0): 1}
for _ in range(L):
    nxt = {}
    for (last, tz), v in states.items():
        if tz < 4:
            nxt[(0, tz + 1)] = nxt.get((0, tz + 1), 0) + v
        if last == 0:
            nxt[(1, 0)] = nxt.get((1, 0), 0) + v
    states = nxt
print(f"transfer-matrix count: {sum(states.values())}")

# reconstruction: A[t, m, word] on a subsample (rule-consistency check), rolling columns on all words
sub = np.random.default_rng(1).choice(N, size=min(N, 4000), replace=False)
A = np.zeros((T + 1, M + 1, len(sub)), np.uint8)
A[0:T:2, 1, :] = 1 - rho[sub].T
A[1:T:2, 1, :] = 1
for m in range(2, M + 1):
    for t in range(T - m + 1):
        A[t, m] = A[t + 1, m - 1] ^ (A[t, m - 1] | A[t, m - 2])
bad = 0
for m in range(1, M):
    for t in range(T - m):
        bad += int(np.count_nonzero(A[t + 1, m] != (A[t, m + 1] ^ (A[t, m] | A[t, m - 1]))))
print(f"rule-consistency violations in {len(sub)} reconstructed arrays: {bad}")
E_sub, O_sub = A[0].copy(), A[1].copy()
del A

E = np.zeros((M + 1, N), np.uint8)
O = np.zeros((M + 1, N), np.uint8)
cols = [np.zeros((T + 1, N), np.uint8), np.zeros((T + 1, N), np.uint8)]   # columns 0 and -1 by time
cols[1][0:T:2] = 1 - rho.T
cols[1][1:T:2] = 1
E[1], O[1] = cols[1][0], cols[1][1]
for m in range(2, M + 1):
    new = np.zeros((T + 1, N), np.uint8)
    for t in range(T - m + 1):
        new[t] = cols[1][t + 1] ^ (cols[1][t] | cols[0][t])
    E[m], O[m] = new[0], new[1]
    cols = [cols[1], new]
del cols, new
print(f"subsample agreement of rolling vs full-array reconstruction: {bool(np.array_equal(E[:, sub], E_sub) and np.array_equal(O[:, sub], O_sub))}")

# (a) frame realizability
def realize(R, e, c, d):
    ok = np.ones(N, bool)
    for off, v in enumerate(FRAME(c, d)):
        ok &= R[e - off] == v
    return ok


def longest_zero_run(R, e, ok):
    z = 0
    alive = ok.copy()
    for zz in range(1, M - e + 1):
        alive &= R[e + zz] == 0
        if not alive.any():
            break
        z = zz
    return z


never_even, never_odd, missing_combos, all_present_from = [], [], {}, None
table = {}
for e in range(11, M + 1):
    present = 0
    for par, R in (("E", E), ("O", O)):
        anyc = False
        for c in (0, 1):
            for d in (0, 1):
                ok = realize(R, e, c, d)
                n = int(ok.sum())
                z = longest_zero_run(R, e, ok) if n else -1
                table[(par, e, c, d)] = (n, z)
                if n:
                    anyc = True
                    present += 1
        if not anyc:
            (never_even if par == "E" else never_odd).append(e)
    missing_combos[e] = 8 - present
print(f"even rows: no frame at e = {never_even}")
print(f"odd rows:  no frame at e = {never_odd}")
print(f"missing (parity,c,d) combos per e, 24..59: {[missing_combos[e] for e in range(24, M + 1)]}")
print(f"e=24 even (c,d)=(0,1): windows={table[('E', 24, 0, 1)][0]}, longest zero run beyond={table[('E', 24, 0, 1)][1]}  (doc: 5634, 0)")
print(f"e=37 even (c,d)=(1,0): windows={table[('E', 37, 1, 0)][0]}, longest zero run beyond={table[('E', 37, 1, 0)][1]}  (doc: 376, 17)")
first_all = min(e for e in range(11, M + 1) if all(missing_combos[x] == 0 for x in range(e, M + 1)))
print(f"every (parity,c,d) combination realizable for all e >= {first_all}  (doc: 45)")

# (b) killed widths by the per-time phase test
def frame_ok(R, e, c, d, zneed):
    ok = realize(R, e, c, d)
    for zz in range(1, zneed + 1):
        ok &= R[e + zz] == 0
    return bool(ok.any())


killed, survived, killers = [], [], {}
for w in range(1, M - 14 + 1):
    alive = False
    reasons = []
    for c0 in (0, 1):
        for d0 in (0, 1):
            c, d = c0, d0        # values at t = 14
            good = True
            for t in range(14, M - w + 1):
                e = w + t
                R = E if t % 2 == 0 else O
                if not frame_ok(R, e, c, d, min(Z, M - e)):
                    good = False
                    reasons.append((c0, d0, t, e))
                    break
                c, d = 1 - c, c ^ d      # c alternates; D_8(t+1) = D_3(t) XOR D_8(t)
            if good:
                alive = True
    (survived if alive else killed).append(w)
    if not alive:
        killers[w] = reasons
print(f"killed widths (Z={Z}): {killed}")
print(f"surviving widths: {survived}")
print(f"width 33 kill reasons (c0,d0,t,e): {killers.get(33)}")

# (c) missing 6-bit patterns
for par, R in (("even", E), ("odd", O)):
    miss = []
    for m in range(1, M - 5 + 1):
        code = np.zeros(N, np.int64)
        for off in range(6):
            code = code * 2 + R[m + off]
        miss.append(64 - len(np.unique(code)))
    zero_from = next(m for m in range(1, M - 5 + 1) if all(x == 0 for x in miss[m - 1:]))
    print(f"{par} rows missing 6-bit patterns m=1..{M-5}: {miss}")
    print(f"  all 64 patterns present for every m >= {zero_from}  (doc: even 26, odd 25)")

# (d) aligned pairs
P = [int((E[2 * j - 1].astype(int) + E[2 * j]).max()) for j in range(1, M // 2 + 1)]
print(f"P_j, j=1..{M // 2}: {P}")
print("DONE")
