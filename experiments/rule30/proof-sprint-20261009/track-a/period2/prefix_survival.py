"""Check survival over the exact prefix language (task 2, prefix-weighted) and the overhang it implies.

L(k) depends on h(0..(k-1)/2) only, so "L(W+1..W+j) = 0" is a property of the prefix h(0..n_j-1) with
n_j = floor((W+j-1)/2) + 1. Over the exact language P_n (response_language_sat_n{N}.json) this script counts, for
each W and j, the surviving prefixes S_j(W) = { u in P_{n_j} : L_u(W+1..W+j) = 0 } and sigma_j = |S_j| / |P_{n_j}|,
the fraction of H's prefixes passing the first j checks, weighting every realisable response once rather than by
its number of seeds (checks_restricted.c). The largest j with S_j nonempty is an upper bound on K(W, 0): the
overhang of PERIOD2_DECISION.md addendum 2 is the maximum of the zero run over seeds of width <= W, and a
surviving prefix may need a wider seed. Where the SAT table (logs/period2_sustain_state*.json) has the exact value
the two are compared. Usage: prefix_survival.py N Wmin Wmax [Wstep]"""
import sys, os, json, glob
HERE = os.path.dirname(os.path.abspath(__file__))
N = int(sys.argv[1]); Wmin, Wmax = int(sys.argv[2]), int(sys.argv[3]); Wstep = int(sys.argv[4]) if len(sys.argv) > 4 else 1

def load_language(path):
    """The language file, or its gzip twin when only that is present (the .json.gz is what the repository keeps)."""
    import gzip
    if os.path.exists(path): return json.load(open(path))
    return json.load(gzip.open(path + ".gz", "rt"))
J = load_language(os.path.join(HERE, "logs", f"response_language_sat_n{N}.json"))
P = {n: [tuple(int(c) for c in w) for w in J["P"][str(n)]] for n in range(1, N + 1)}
sat = {}
for p in glob.glob(os.path.join(HERE, "logs", "period2_sustain_state*.json")):
    for r in json.load(open(p))["results"]:
        if r["phase"] == 0 and r["status"] == "exact": sat[r["W"]] = r["T"] - r["W"]

def completion_bits(h, kmax):
    T = 2 * len(h) + 2; mask = (1 << T) - 1
    C0 = sum(((t % 2) << t) for t in range(T)); X1 = sum((h[s] << (2 * s)) for s in range(len(h)))
    Bv, A = C0, ((C0 >> 1) ^ (C0 | X1)) & mask; out = 0
    for k in range(1, kmax + 1):
        out |= (A & 1) << k; A, Bv = ((A >> 1) ^ (A | Bv)) & mask, A
    return out            # bit k = L(k), valid for (k-1)/2 < len(h)

# L-vectors of every prefix of length N (each determines L(1..2N)); the prefix of length n is a projection
Lfull = {u: completion_bits(u, 2 * N) for u in P[N]}
for W in range(Wmin, Wmax + 1, Wstep):
    line = []; jbest = 0
    for j in range(1, 2 * N - W + 1):
        nj = (W + j - 1) // 2 + 1
        if nj > N: break
        surv = set()
        for u, Lv in Lfull.items():
            if (Lv >> (W + 1)) & ((1 << j) - 1) == 0: surv.add(u[:nj])
        # every u in P_{n_j} is a prefix of some element of P_N (prefix-closed, right-extendable), so this is S_j(W)
        line.append((j, W + j, len(surv), len(P[nj])))
        if surv: jbest = j
        else: break
    tag = f" SAT exact K(W,0)={sat[W]}" if W in sat else ""
    print(f"W={W:3d}: max j with survivors = {jbest} (upper bound on K(W,0)){tag}; "
          + " ".join(f"j{j}/k{k}:{s}/{tot}" for j, k, s, tot in line), flush=True)
