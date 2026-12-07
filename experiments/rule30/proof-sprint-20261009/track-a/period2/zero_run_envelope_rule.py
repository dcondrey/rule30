"""Certified lower bounds on the period-two overhang at every width from small seeds, any left-permutive rule with a
pin (addendum 5, section 7); the rule-general form of zero_run_envelope.py.

For a seed on positions 1..w (zeros beyond) and phase f, the right half-line is simulated exactly under the drive
c(t) = (t + f) mod 2, its response h(s) = x_1(2s + R) read at the coupling parity R of the rule, and the left
completion L(k) = x_(-k)(0) built from (c, h) by x_(i-1)(t) = x_i(t+1) XOR g(x_i(t), x_(i+1)(t)), g(c, r) = f(0, c, r).
A zero run of L of length Z starting at position W + 1 (W >= w) is a row supported in [-W, W] whose centre column is
(t + f) mod 2 through time W + Z and not at W + Z + 1, so K(W, f) >= Z. Prints every new record of the running
maximum M(X) = max_(W <= X) LB(W) with its width, after replaying the explicit row by sustain_sat.simulate_centre.
Readings fixed before the Rule 120 run: (A) M stays at or below the SAT record 10 to the depth computed, the overhang
plateaus (Rule 30's envelope from seeds of width <= 12 reaches 14, 15, 18, 19, 25 at W = 20, 123, 314, 378, 1238);
(B) new records appear: slow drift. Usage: zero_run_envelope_rule.py rule w0 D [phase] (w0 = 0: the empty seed only)"""
import sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "finite-row-sustain")))
from sustain_sat import truth_table, simulate_centre
rule, w0, D = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
phases = [int(sys.argv[4])] if len(sys.argv) > 4 else [0, 1]
tt = truth_table(rule)
g = {(c, r): tt[(0, c, r)] for c in (0, 1) for r in (0, 1)}
cstar = [c for c in (0, 1) if g[(c, 0)] != g[(c, 1)]][0]

def gbits(A, B, mask):
    out = 0
    for (c, r), v in g.items():
        if v: out |= (A if c else ~A) & (B if r else ~B)
    return out & mask

def response(seed, w, F, R, S):
    """h(0..S-1) of the half-line from the seed (bit i = cell i, i >= 1) under the drive; bit 0 carries the drive."""
    T = 2 * S + R; row = seed << 1; h = []
    for t in range(T):
        row = (row & ~1) | ((t + F) % 2)
        if t % 2 == R: h.append((row >> 1) & 1)
        span = w + t + 3; mask = (1 << span) - 1
        L, Rr = (row << 1) & mask, (row >> 1) & mask
        new = 0
        for (a, b, d), v in tt.items():
            if v: new |= (L if a else ~L) & (row if b else ~row) & (Rr if d else ~Rr)
        row = (new & mask) & ~1          # cell 0 is rewritten by the drive at the next step
    return h[:S]

def completion(h, F, R, kmax):
    T = 2 * len(h) + 2 + R; mask = (1 << T) - 1
    C0 = sum((((t + F) % 2) << t) for t in range(T)); X1 = sum((h[s] << (2 * s + R)) for s in range(len(h)))
    Bv, A = C0, ((C0 >> 1) ^ gbits(C0, X1, mask)) & mask; out = 0
    for k in range(1, kmax + 1):
        out |= (A & 1) << k; A, Bv = ((A >> 1) ^ gbits(A, Bv, mask)) & mask, A
    return out

t0 = time.time()
for F in phases:
    R = (cstar + F) % 2
    best = {}                       # W -> best Z over seeds
    seeds = [(0, 0)] if w0 == 0 else [(s, w0) for s in range(1 << w0)]
    for seed, w in seeds:
        h = response(seed, w, F, R, D + 2)
        Lb = completion(h, F, R, 2 * D + 1)
        W = max(w, 1); 
        while W <= D:
            if (Lb >> (W + 1)) & 1:
                W += 1; continue
            Z = 0
            while W + 1 + Z <= 2 * D and not (Lb >> (W + 1 + Z)) & 1: Z += 1
            if Z > best.get(W, (-1, None))[0]: best[W] = (Z, (seed, w, Lb))
            W += 1
    M = -1; records = []
    for W in sorted(best):
        Z, (seed, w, Lb) = best[W]
        if Z > M:
            bits = 0
            for k in range(1, W + 1): bits |= ((Lb >> k) & 1) << (W - k)
            bits |= F << W; bits |= seed << (W + 1)
            col = simulate_centre(rule, bits, W, W + Z + 1)
            target = [(t + F) % 2 for t in range(W + Z + 2)]
            assert col[:W + Z + 1] == target[:W + Z + 1] and col[W + Z + 1] != target[W + Z + 1], (W, Z, seed)
            M = Z; records.append((W, Z, seed))
    print(f"rule {rule} phase {F} seeds width <= {w0} depth {D}: records (W, K >=, seed) " +
          " ".join(f"({W}, {Z}, {seed})" for W, Z, seed in records) + f"  [{time.time()-t0:.0f}s]", flush=True)
