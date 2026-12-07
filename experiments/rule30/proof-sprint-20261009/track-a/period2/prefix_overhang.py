"""Exact overhang K(W, f) from the response language plus one witness per width (addendum 4, task 2 corollary).

L(k) depends on h(0..floor((k-1)/2)) at phase 0 and on h(0..floor(k/2)-1) at phase 1 (the newest bit enters
permutively at odd k, resp. even k), so a zero run of the completion on positions W+1..W+j is a property of the
response prefix of length n_j = floor((W+j+1-f)/2); with this count the surviving sets are non-increasing in j
(addendum 5), which the earlier count floor((W+j-1)/2)+1 at phase 1 obscured by a free extra bit. Over the exact language P_n (response_language_sat.py; phase
f uses the drive (t+f) mod 2 and reads h(s) = x_1(2s+f)) the largest j with a surviving prefix is an upper bound
on K(W, f) = T_01(W, f) - W, since every seed of width <= W has its prefix in P_{n_j}. For the lower bound one
surviving prefix at that j is realised by a seed on positions 1..W by a dedicated SAT instance (half-line cone of
the width-W seed, constant zero beyond), the row (left half L_u(1..W), centre, seed) is replayed by exact integer
simulation (sustain_sat.simulate_centre) and must hold the column through W+j and fail at W+j+1. When the
surviving prefixes at j are not realisable in width W the search steps down. The language decides j only while
n_{j+1} <= N; when the survivors reach that cap the value is reported as a lower bound K >= j (witness replayed
through W+j, no failure asserted) and marked TRUNCATED. Output per W: K(W, f), the witness row, the number of
surviving prefixes at each j, and the SAT-sweep value where logs/period2_sustain_state*.json has it.
Usage: prefix_overhang.py N phase Wmin Wmax [Wstep]"""
import sys, os, json, glob, time
from pysat.solvers import Cadical153
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "finite-row-sustain")))
from sustain_sat import truth_table, simulate_centre
N, F = int(sys.argv[1]), int(sys.argv[2]); Wmin, Wmax = int(sys.argv[3]), int(sys.argv[4]); Wstep = int(sys.argv[5]) if len(sys.argv) > 5 else 1
tag = f"n{N}" if F == 0 else f"n{N}_f{F}"

def load_language(path):
    """The language file, or its gzip twin when only that is present (the .json.gz is what the repository keeps)."""
    import gzip
    if os.path.exists(path): return json.load(open(path))
    return json.load(gzip.open(path + ".gz", "rt"))
J = load_language(os.path.join(HERE, "logs", f"response_language_sat_{tag}.json"))
P = {n: [tuple(int(c) for c in w) for w in J["P"][str(n)]] for n in range(1, N + 1)}
sat = {}
for p in glob.glob(os.path.join(HERE, "logs", "period2_sustain_state*.json")):
    for r in json.load(open(p))["results"]:
        if r["phase"] == F and r["status"] == "exact": sat[r["W"]] = r["T"] - r["W"]
tt = truth_table(30)

def completion_bits(h, kmax):
    T = 2 * len(h) + 2 + F; mask = (1 << T) - 1
    C0 = sum((((t + F) % 2) << t) for t in range(T)); X1 = sum((h[s] << (2 * s + F)) for s in range(len(h)))
    Bv, A = C0, ((C0 >> 1) ^ (C0 | X1)) & mask; out = 0
    for k in range(1, kmax + 1):
        out |= (A & 1) << k; A, Bv = ((A >> 1) ^ (A | Bv)) & mask, A
    return out

class Cone:
    """Half-line from a seed on positions 1..W under the drive, cells (t, i) with 1 <= i <= W + t, t <= Tm."""
    def __init__(self, W, Tm):
        self.W, self.Tm = W, Tm; self.var = {}; self.n = 0; self.s = Cadical153()
        for t in range(Tm + 1):
            for i in range(1, W + t + 1): self.n += 1; self.var[(t, i)] = self.n
        for t in range(Tm):
            for i in range(1, W + t + 2):
                o = self.var[(t + 1, i)]
                trip = [self.lit(t, i - 1), self.lit(t, i), self.lit(t, i + 1)]
                for (a, b, d), v in tt.items():
                    clause, dead = [], False
                    for x, val in zip(trip, (a, b, d)):
                        if isinstance(x, tuple):
                            if x[1] != val: dead = True; break
                            continue
                        clause.append(-x if val else x)
                    if dead: continue
                    clause.append(o if v else -o); self.s.add_clause(clause)
    def lit(self, t, i):
        if i == 0: return ("const", (t + F) % 2)
        return self.var.get((t, i), ("const", 0))
    def realise(self, u):
        a = [self.var[(2 * q + F, 1)] if b else -self.var[(2 * q + F, 1)] for q, b in enumerate(u)]
        if not self.s.solve(assumptions=a): return None
        m = set(v for v in self.s.get_model() if v > 0)
        return sum((1 << (i - 1)) for i in range(1, self.W + 1) if self.var[(0, i)] in m)

Lfull = {u: completion_bits(u, 2 * N + 1) for u in P[N]}
t0 = time.time()
for W in range(Wmin, Wmax + 1, Wstep):
    surv = {}
    for j in range(1, 2 * N - W + 2):
        nj = (W + j + 1 - F) // 2          # bits L(W+j) depends on: floor((k+1)/2) at phase 0, floor(k/2) at phase 1
        if nj > N: break
        S = set(u[:nj] for u, Lv in Lfull.items() if (Lv >> (W + 1)) & ((1 << j) - 1) == 0)
        if not S: break
        surv[j] = S
    jtop = max(surv) if surv else 0
    jcap = max(j for j in range(1, 2 * N + 3) if (W + j + 1 - F) // 2 <= N)
    truncated = jtop >= jcap
    cone = None; K = None; row = None
    for j in sorted(surv, reverse=True):
        nj = (W + j + 1 - F) // 2
        if cone is None: cone = Cone(W, 2 * nj + F)
        for u in sorted(surv[j]):
            R = cone.realise(u)
            if R is None: continue
            Lv = completion_bits(u, W + j + 1)
            bits = 0
            for k in range(1, W + 1): bits |= ((Lv >> k) & 1) << (W - k)      # cell x = -k at bit W - k
            bits |= F << W                                                  # centre x_0(0) = F
            bits |= R << (W + 1)
            col = simulate_centre(30, bits, W, W + j + 1)
            target = [(t + F) % 2 for t in range(W + j + 2)]
            assert col[: W + j + 1] == target[: W + j + 1], (W, j, u)
            if not (truncated and j == jtop):
                assert col[W + j + 1] != target[W + j + 1], (W, j, u)
            K = j; row = "".join(str((bits >> i) & 1) for i in range(2 * W + 1)); break
        if K is not None: break
    if cone: cone.s.delete()
    tr = truncated and K == jtop
    tagS = f" SAT sweep K={sat[W]}{' AGREES' if sat[W] == K or (tr and sat[W] >= K) else ' DISAGREES'}" if W in sat else ""
    print(f"W={W:3d} f{F}: K(W,{F}) {'>=' if tr else '='} {K} ({'TRUNCATED at the language cap j=' + str(jcap) if tr else 'upper bound from the language ' + str(jtop) + '; certified witness replayed'}){tagS}; "
          f"survivors by j: " + " ".join(f"{j}:{len(surv[j])}" for j in sorted(surv)) + f"  row={row} {time.time()-t0:.0f}s", flush=True)
