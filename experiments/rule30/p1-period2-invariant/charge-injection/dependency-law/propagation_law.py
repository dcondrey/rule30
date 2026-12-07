"""(P1) and (P2) of PREREGISTRATION-DEPENDENCY-LAW.md: single-flip propagation through the column
transducer, exhaustive over every binary endpoint sequence S = W Q_c(W), all binary W with n <= NMAX, both c.

Triangle read off psi_kernel.Endpoint: after appending e_0..e_u, column[k] = T[u][-k] (k = 0..u+1) and
diagonal[k] = T[u][k] (k = 0..u), so column u lives on depths [-u-1, u].  (H, Lo) = (x >> 1, x & 1),
E = 1 + H + Lo, quotient (a, b) = ([x == 0], [Lo(x) == 0]) = ((1-H) E, H XOR E).
beta_i(d) = #{d' in [-i, d) : Lo(T[i-1][d']) = 0}, beta_i(-i-1) := 0.  Flipping e_i (1 <-> 2) gives:
  (P0)   columns u < i unchanged
  (P1.H) dH_i(d) = 1 for every d in [-i-1, i]
  (P1.E) dE_i(d) = beta_i(d) mod 2
  (P1.b) db_i(d) = 1 + beta_i(d) mod 2
  (P1.a) a_i'(d) = H_i(d) (E_i(d) + beta_i(d)),  i.e. da_i(d) = E_i(d) + H_i(d) beta_i(d)
  (P2.H) dH_{i+1}(d) = #{d' in [-(i+1), d) : da_i(d') = 1} mod 2, dH_{i+1}(-(i+2)) = 0
  (P2.Hc) dH_{i+1}(d) = sum_{d' in [-i, d)} (E_i(d') + H_i(d') beta_i(d')) mod 2   (closed form of P2.H)
  (P2.E) dE_{i+1}(d+1) = dE_{i+1}(d) + H_{i+1}(d) db_i(d) + dH_{i+1}(d) b_i(d) + dH_{i+1}(d) db_i(d)
  (P2.prod) for every column u > i and depth d: the pair (unperturbed, perturbed) evolves by the fixed
         16-state product transducer  dh' = dh + da_{u-1},  dF' = dF + h db + dh b + dh db,
         emitting  da = (1+h) dF + dh (F + dF),  db = dh + dF,   with (h, F) the unperturbed state.
  (P2.Hu) for every column u > i: dH_u(d) = #{d' in [-u, d) : da_{u-1}(d') = 1} mod 2  (the H channel is
         F2-linear in the previous column's a-perturbation at every column, not only at u = i+1)
  (P2.cone) for every column u > i: (dh, dF)(u, d) = 0 for d < u - 2i - 1  (light cone of the source cell)
  (P2.ext) for every column u > i and depth d in [-u, u-1]: the status of (dh, dF)(u, .) (zero / nonzero)
         changes between d and d+1 only if (da, db)(u-1, d) != 0  (each input letter acts as a bijection)
A disconfirming run prints the first (S, i, d, check) where an identity fails, with both columns."""
import sys
from collections import defaultdict
from itertools import product
P1 = "experiments/rule30/p1-period2-invariant"
sys.path.insert(0, P1)
import seam_history_inheritance as shi
from psi_kernel import Endpoint, CONE, BOUNDARY

def H(x): return x >> 1
def Lo(x): return x & 1
def E(x): return (1 + H(x) + Lo(x)) & 1
def qa(x): return int(x == 0)
def qb(x): return int(Lo(x) == 0)

def triangle(seq):
    e = Endpoint(); cols = []
    for u, x in enumerate(seq):
        e.append(x)
        col = {}
        for k, v in enumerate(e.column): col[-k] = v
        for k, v in enumerate(e.diagonal):
            assert k != 0 or col[0] == v
            col[k] = v
        assert col[-u - 1] == x and col[-u] == BOUNDARY[x] and col[-u] == x ^ 3
        if u:
            for d in range(-u, u):
                assert col[d + 1] == CONE[cols[u - 1][d]][col[d]], (seq, u, d)
        cols.append(col)
    return cols

def beta(cols, i, d):
    if i == 0 or d == -i - 1: return 0
    return sum(1 for dp in range(-i, d) if Lo(cols[i - 1][dp]) == 0)

def endpoint(seq):
    e = Endpoint()
    for x in seq: e.append(x)
    return e

def check_sequence(S, counts, fails):
    L = len(S); cols = triangle(S)
    for i in range(L):
        Sp = S[:i] + (3 - S[i],) + S[i + 1:]
        colsp = triangle(Sp)
        for u in range(i):
            counts["P0"] += 1
            if cols[u] != colsp[u]: fails.append(("P0", S, i, u))
        ci, cpi = cols[i], colsp[i]
        for d in range(-i - 1, i + 1):
            x, y = ci[d], cpi[d]; bt = beta(cols, i, d) & 1
            counts["P1.H"] += 1
            if (H(x) ^ H(y)) != 1: fails.append(("P1.H", S, i, d))
            counts["P1.E"] += 1
            if (E(x) ^ E(y)) != bt: fails.append(("P1.E", S, i, d))
            counts["P1.b"] += 1
            if (qb(x) ^ qb(y)) != (1 ^ bt): fails.append(("P1.b", S, i, d))
            counts["P1.a"] += 1
            if qa(y) != (H(x) & (E(x) ^ bt)): fails.append(("P1.a", S, i, d))
        if i + 1 < L:
            cj, cpj = cols[i + 1], colsp[i + 1]
            dh = {d: H(cj[d]) ^ H(cpj[d]) for d in cj}
            dF = {d: E(cj[d]) ^ E(cpj[d]) for d in cj}
            da = {d: qa(ci[d]) ^ qa(cpi[d]) for d in ci}
            db = {d: qb(ci[d]) ^ qb(cpi[d]) for d in ci}
            counts["P2.H"] += 1
            if dh[-i - 2] != 0: fails.append(("P2.H", S, i, -i - 2))
            for d in range(-i - 1, i + 2):
                counts["P2.H"] += 1
                if dh[d] != (sum(da[dp] for dp in range(-i - 1, d)) & 1): fails.append(("P2.H", S, i, d))
                counts["P2.Hc"] += 1
                closed = sum(E(ci[dp]) ^ (H(ci[dp]) & (beta(cols, i, dp) & 1)) for dp in range(-i, d)) & 1
                if dh[d] != closed: fails.append(("P2.Hc", S, i, d))
            counts["P2.E"] += 2
            if dF[-i - 2] != 0 or dF[-i - 1] != 0: fails.append(("P2.E", S, i, -i - 2))
            for d in range(-i - 1, i + 1):
                counts["P2.E"] += 1
                h = H(cj[d]); b = qb(ci[d])
                pred = dF[d] ^ (h & db[d]) ^ (dh[d] & b) ^ (dh[d] & db[d])
                if dF[d + 1] != pred: fails.append(("P2.E", S, i, d))
        for u in range(i + 1, L):
            cu, cpu = cols[u], colsp[u]; cv, cpv = cols[u - 1], colsp[u - 1]
            acc = 0
            for d in range(-u - 1, u + 1):
                counts["P2.cone"] += 1
                if d < u - 2 * i - 1 and cu[d] != cpu[d]: fails.append(("P2.cone", S, i, u, d))
                counts["P2.Hu"] += 1
                if (H(cu[d]) ^ H(cpu[d])) != acc: fails.append(("P2.Hu", S, i, u, d))
                if d >= -u and d < u: acc ^= qa(cv[d]) ^ qa(cpv[d])
            for d in range(-u, u):
                counts["P2.ext"] += 1
                z0 = cu[d] == cpu[d]; z1 = cu[d + 1] == cpu[d + 1]; fed = cv[d] != cpv[d]
                if z0 != z1 and not fed: fails.append(("P2.ext", S, i, u, d))
                counts["P2.prod"] += 1
                h, F = H(cu[d]), E(cu[d]); dh, dF = h ^ H(cpu[d]), F ^ E(cpu[d])
                a, b = qa(cv[d]), qb(cv[d]); da, db = a ^ qa(cpv[d]), b ^ qb(cpv[d])
                ea = ((1 ^ h) & dF) ^ (dh & (F ^ dF)); eb = dh ^ dF
                if (qa(cu[d]) ^ qa(cpu[d])) != ea or (qb(cu[d]) ^ qb(cpu[d])) != eb:
                    fails.append(("P2.prod.emit", S, i, u, d))
                dh1 = H(cu[d + 1]) ^ H(cpu[d + 1]); dF1 = E(cu[d + 1]) ^ E(cpu[d + 1])
                if dh1 != (dh ^ da) or dF1 != (dF ^ (h & db) ^ (dh & b) ^ (dh & db)):
                    fails.append(("P2.prod.step", S, i, u, d))

def main():
    NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    total_counts = {}; total_fails = []; nseq = 0
    for n in range(1, NMAX + 1):
        counts = defaultdict(int); fails = []; seqs = set()
        for W in product((1, 2), repeat=n):
            seqs.add(W)
            e = endpoint(W)
            for c in (2, 3):
                r, Q = shi.run(e, W, n, c, "wide", n + 4)
                seqs.add(W + Q)
        for S in sorted(seqs):
            check_sequence(S, counts, fails)
        nseq += len(seqs)
        for k, v in counts.items(): total_counts[k] = total_counts.get(k, 0) + v
        total_fails += fails
        print(f"n={n}: {len(seqs)} endpoint sequences (W and W Q_c(W), c=2,3), max length {max(map(len, seqs))}; "
              + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())) + f"; failures {len(fails)}")
        if fails: print("   first failure:", fails[0])
    print(f"TOTAL sequences {nseq}; checks " + ", ".join(f"{k} {v}" for k, v in sorted(total_counts.items())))
    print("ALL PASS" if not total_fails else f"FAILURES {len(total_fails)}: first {total_fails[0]}")

if __name__ == "__main__":
    main()
