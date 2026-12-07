"""Exact overhang K(W, f) from the response language for any left-permutive rule with a pin (addendum 5), the
rule-general form of prefix_overhang.py. The language file is logs/response_language_sat_r{rule}_n{N}_f{F}.json
(response_language_rule.py); the response parity R and the pinned column follow from the rule as there, the left
completion is x_(i-1)(t) = x_i(t+1) XOR g(x_i(t), x_(i+1)(t)) with g(c, r) = f(0, c, r), and L(k) = x_(-k)(0) depends
on the first floor((k + 1 - R)/2) response bits (permutive in the newest one when k - R is odd). Survivors, witnesses,
replay and the SAT-sweep comparison (period2_sustain_state*.json for rule 30, rule{rule}_sustain_f*.json otherwise)
are as in prefix_overhang.py. Usage: prefix_overhang_rule.py rule N phase Wmin Wmax [Wstep]"""
import sys, os, json, glob, time
from pysat.solvers import Cadical153
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "finite-row-sustain")))
from sustain_sat import truth_table, simulate_centre
rule, N, F = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); Wmin, Wmax = int(sys.argv[4]), int(sys.argv[5])
Wstep = int(sys.argv[6]) if len(sys.argv) > 6 else 1
tt = truth_table(rule)
g = {(c, r): tt[(0, c, r)] for c in (0, 1) for r in (0, 1)}
nonconst = [c for c in (0, 1) if g[(c, 0)] != g[(c, 1)]]; assert len(nonconst) == 1
cstar = nonconst[0]; R = (cstar + F) % 2
tag = f"r{rule}_n{N}_f{F}"
def load_language(path):
    import gzip
    if os.path.exists(path): return json.load(open(path))
    return json.load(gzip.open(path + ".gz", "rt"))
J = load_language(os.path.join(HERE, "logs", f"response_language_sat_{tag}.json"))
assert J.get("rule", 30) == rule and J.get("response_parity", F) == R
P = {n: [tuple(int(c) for c in w) for w in J["P"][str(n)]] for n in range(1, N + 1)}
sat = {}
for p in glob.glob(os.path.join(HERE, "logs", "period2_sustain_state*.json")) + glob.glob(os.path.join(HERE, "logs", f"rule{rule}_sustain_f*.json")):
    for r in json.load(open(p))["results"]:
        if r.get("rule", 30) == rule and r["phase"] == F and r.get("word", "01") == "01" and r["status"] == "exact": sat[r["W"]] = r["T"] - r["W"]

def gbits(A, B, mask):
    out = 0
    for (c, r), v in g.items():
        if v: out |= (A if c else ~A) & (B if r else ~B)
    return out & mask

def completion_bits(h, kmax):
    T = 2 * len(h) + 2 + R; mask = (1 << T) - 1
    C0 = sum((((t + F) % 2) << t) for t in range(T)); X1 = sum((h[s] << (2 * s + R)) for s in range(len(h)))
    Bv, A = C0, ((C0 >> 1) ^ gbits(C0, X1, mask)) & mask; out = 0
    for k in range(1, kmax + 1):
        out |= (A & 1) << k; A, Bv = ((A >> 1) ^ gbits(A, Bv, mask)) & mask, A
    return out

class Cone:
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
        a = [self.var[(2 * q + R, 1)] if b else -self.var[(2 * q + R, 1)] for q, b in enumerate(u)]
        if not self.s.solve(assumptions=a): return None
        m = set(v for v in self.s.get_model() if v > 0)
        return sum((1 << (i - 1)) for i in range(1, self.W + 1) if self.var[(0, i)] in m)

Lfull = {u: completion_bits(u, 2 * N + 1) for u in P[N]}
t0 = time.time()
for W in range(Wmin, Wmax + 1, Wstep):
    surv = {}
    for j in range(1, 2 * N + 3):
        nj = (W + j + 1 - R) // 2
        if nj > N: break
        S = set(u[:nj] for u, Lv in Lfull.items() if (Lv >> (W + 1)) & ((1 << j) - 1) == 0)
        if not S: break
        surv[j] = S
    jtop = max(surv) if surv else 0
    jcap = max(j for j in range(1, 2 * N + 3) if (W + j + 1 - R) // 2 <= N)
    truncated = jtop >= jcap
    cone = None; K = None; row = None
    for j in sorted(surv, reverse=True):
        nj = (W + j + 1 - R) // 2
        if cone is None: cone = Cone(W, 2 * nj + R)
        for u in sorted(surv[j]):
            Rseed = cone.realise(u)
            if Rseed is None: continue
            Lv = completion_bits(u, W + j + 1)
            bits = 0
            for k in range(1, W + 1): bits |= ((Lv >> k) & 1) << (W - k)
            bits |= F << W
            bits |= Rseed << (W + 1)
            col = simulate_centre(rule, bits, W, W + j + 1)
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
