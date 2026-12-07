"""Control-rule replay of the p1-sep coordinates (2026-09-29).

For a radius-one rule x_i(t+1) = x_(i-1)(t) XOR g(x_i(t), x_(i+1)(t)) the pair symbol
D(t,i) = 2 x_i(t) + x_(i-1)(t) satisfies the backward recurrence

    phi_g(D(t,i), D(t+1,i-1)) = D(t,i-2),

which is the generic content of Rule30WedgeBridge.lean:pair_inverse_table. This script
builds phi_g for g in {OR (30), r (90), q XOR r (150), NOT q AND r (210)}, checks that the
Rule 30 instance reproduces the Lean table and the published identities of
RESULTS-rw-defect-cocycle.md / RESULTS-ENDPOINT-SECTION-MACHINE.md, and then reruns the
same computations on the three control tables. It also searches finite rows for a
nonconstant period-two centre under each rule (the PT2 target) and brute-forces the RW
witness predicate at small n on every table.

Usage: uv run --no-project python sep_control_replay.py [max_n_rw] [pt2_width]
"""
import itertools, json, sys, time

G = {30: lambda q, r: q | r, 90: lambda q, r: r, 150: lambda q, r: q ^ r, 210: lambda q, r: (1 - q) & r}

def enc(hi, lo): return 2 * hi + lo
def dec(s): return s >> 1, s & 1

def phi_table(rule):
    g = G[rule]
    t = {}
    for a, b, c, d in itertools.product((0, 1), repeat=4):
        key = (enc(a, b), enc(c ^ g(b, a), d ^ g(c, b)))
        assert key not in t
        t[key] = enc(c, d)
    return t

LEAN_PHI = {}
for a in range(4):
    for b in range(4):
        if a == 0: LEAN_PHI[(a, b)] = {0: 0, 1: 1, 2: 3, 3: 2}[b]
        elif a == 2: LEAN_PHI[(a, b)] = {0: 3, 1: 2, 2: 0, 3: 1}[b]
        else: LEAN_PHI[(a, b)] = {0: 3, 1: 2, 2: 1, 3: 0}[b]

BOUNDARY30 = {q: 3 - q for q in range(4)}      # both bits complemented (pin + absorption)
BOUNDARY210 = {q: q ^ 2 for q in range(4)}     # derived the same way under g = NOT q AND r

class Coords:
    def __init__(self, phi, boundary):
        self.phi, self.B = phi, boundary
        self.Binv = {v: k for k, v in boundary.items()}
        self.rowinv = {a: {phi[(a, b)]: b for b in range(4)} for a in range(4)}
        for a in range(4): assert len(self.rowinv[a]) == 4

    def cone(self, e):
        L = len(e); rows = [[self.B[x] for x in e]]
        if L > 1: rows.append([self.phi[(e[j], self.B[e[j + 1]])] for j in range(L - 1)])
        for t in range(2, L):
            rows.append([self.phi[(rows[t - 2][j + 1], rows[t - 1][j + 1])] for j in range(L - t)])
        return rows

    def I(self, e): return tuple(r[0] for r in self.cone(e))
    def P(self, x): return tuple(self.phi[(x[i], x[i + 1])] for i in range(len(x) - 1))
    def T(self, x):
        e = []
        for t in range(len(x)):
            for s in range(4):
                if self.I(tuple(e) + (s,))[t] == x[t]: e.append(s); break
            else: raise ValueError("no lift")
        return tuple(e)
    def F(self, e): return self.T(self.P(self.I(e))) if len(e) > 1 else ()
    def Fn(self, e, n):
        for _ in range(n): e = self.F(e)
        return e

def W(s): return tuple(int(c) for c in s)
def S(t): return "".join(map(str, t))

def all_words(L, alphabet=(0, 1, 2, 3)): return itertools.product(alphabet, repeat=L)

def identity_holds(C, left, right, depth, L, alphabet=(0, 1, 2, 3)):
    """F^depth(left v) == F^depth(right v) for every v of length <= L."""
    for l in range(L + 1):
        for v in all_words(l, alphabet):
            if C.Fn(left + v, depth) != C.Fn(right + v, depth): return False, S(v)
    return True, None

def correction_holds(C, L):
    """F^3(22122v) == 02 R_2^3(v) and F^3(22222v) == 22 R_2^3(v)."""
    for l in range(L + 1):
        for v in all_words(l):
            r = C.Fn((2, 2, 2) + v, 3)
            if C.Fn(W("22122") + v, 3) != (0, 2) + r or C.Fn(W("22222") + v, 3) != (2, 2) + r: return False, S(v)
    return True, None

def hardcore(f, start):
    return all(not (f[i - 1] == 1 and f[i] == 1) for i in range(max(start, 1), len(f)))

def rw_witnesses(C, n, r, c):
    L = 2 * n + r + 2; out = []
    for f in all_words(L, (1, 2)):
        if not hardcore(f, n) or f[-3] != 1 or f[-2] != 2: continue
        x = C.I(f)
        for _ in range(n): x = C.P(x)
        if all(s == c for s in x): out.append(S(f))
    return out

def evolve(rule, row, T):
    g = G[rule]; cur = dict(row); out = [cur.get(0, 0)]
    for _ in range(T):
        keys = set(cur); ks = [k for k in range(min(keys) - 1, max(keys) + 2)]
        cur = {i: cur.get(i - 1, 0) ^ g(cur.get(i, 0), cur.get(i + 1, 0)) for i in ks}
        out.append(cur.get(0, 0))
    return out

def pt2_search(rule, width, T):
    """Finite rows y (support within [-width+1, width-1] and containing the origin's window)
    whose centre is nonconstant period two for T steps. Returns survivors (as strings)."""
    survivors = []
    for w in range(1, width + 1):
        for bits in itertools.product((0, 1), repeat=w):
            if bits[0] == 0 or bits[-1] == 0: continue
            for off in range(-w + 1, 1):
                row = {off + k: b for k, b in enumerate(bits) if b}
                c = evolve(rule, row, T)
                if c[0] != c[1] and all(c[t] == c[t % 2] for t in range(T + 1)):
                    survivors.append((S(bits), off))
    return survivors

def main():
    max_n = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    pt2_w = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    res = {"tables": {}, "rule30_checks": {}, "identity_replays": {}, "rw_replays": {}, "pt2": {}}
    phis = {r: phi_table(r) for r in G}
    for r, t in phis.items():
        res["tables"][r] = {"phi": [[t[(a, b)] for b in range(4)] for a in range(4)],
                            "phi21": t[(2, 1)], "phi12": t[(1, 2)], "I_of_2^8": None}
    assert phis[30] == LEAN_PHI, "Rule 30 pair table differs from Rule30WedgeBridge.lean"
    res["rule30_checks"]["phi_matches_lean"] = True
    C30 = Coords(phis[30], BOUNDARY30)
    # published Rule 30 facts
    Q = W("1212121")
    res["rule30_checks"]["F4_22122Q"] = S(C30.Fn(W("22122") + Q, 4))
    res["rule30_checks"]["F4_22222Q"] = S(C30.Fn(W("22222") + Q, 4))
    res["rule30_checks"]["F5_222122Q"] = S(C30.Fn(W("222122") + Q, 5))
    res["rule30_checks"]["F5_222222Q"] = S(C30.Fn(W("222222") + Q, 5))
    res["rule30_checks"]["I_2^8"] = S(C30.I((2,) * 8))
    coords = {30: C30, 90: Coords(phis[90], BOUNDARY30), 150: Coords(phis[150], BOUNDARY30),
              210: Coords(phis[210], BOUNDARY30), "210d": Coords(phis[210], BOUNDARY210)}
    for k, C in coords.items():
        res["tables"].setdefault(k, {})["I_of_2^8"] = S(C.I((2,) * 8))
    L = 6
    tests = {
        "122~222@F3": (W("122"), W("222"), 3),
        "2122~2222@F3": (W("2122"), W("2222"), 3),
        "22122~22222@F3 (refuted for 30)": (W("22122"), W("22222"), 3),
        "2212222~2222222@F7": (W("2212222"), W("2222222"), 7),
        "22212222~22222222@F8": (W("22212222"), W("22222222"), 8),
        "1221~2221@F4 (k=2 absorption)": (W("1221"), W("2221"), 4),
        "12221~22221@F5 (k=3 absorption)": (W("12221"), W("22221"), 5),
    }
    for k, C in coords.items():
        d = {}
        for name, (a, b, depth) in tests.items():
            ok, wit = identity_holds(C, a, b, depth, L)
            d[name] = {"holds_to_L%d" % L: ok, "first_failure_v": wit}
        ok, wit = correction_holds(C, L)
        d["22122 correction 02R2^3"] = {"holds_to_L%d" % L: ok, "first_failure_v": wit}
        res["identity_replays"][k] = d
        print(k, json.dumps(d), flush=True)
    for k, C in coords.items():
        d = {}
        for n in range(1, max_n + 1):
            for r in (0, 1, 2):
                for c in (2, 3):
                    ws = rw_witnesses(C, n, r, c)
                    d["n%d r%d c%d" % (n, r, c)] = {"count": len(ws), "examples": ws[:3]}
        res["rw_replays"][k] = d
        tot = sum(v["count"] for v in d.values())
        print(k, "RW witnesses total to n=%d:" % max_n, tot, flush=True)
    for r in (90, 150, 210, 30):
        s = pt2_search(r, pt2_w, 64)
        res["pt2"][r] = {"width": pt2_w, "T": 64, "survivors": len(s), "examples": s[:5]}
        print(r, "PT2 survivors width<=%d T=64:" % pt2_w, len(s), s[:5], flush=True)
    json.dump(res, open(__file__.replace(".py", ".json"), "w"), indent=1)

if __name__ == "__main__":
    t0 = time.time(); main(); print("elapsed", round(time.time() - t0, 1), "s")
