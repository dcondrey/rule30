"""Fiber census of the cell-0 trace map of f(x)_i = x_i XOR (x_(i+1) OR x_(i+2)),
the mirror of G. See refute_knot-theory_trace_fiber.prereg.md.

trace_T(x) depends only on cells [0, 2T-2], so enumerating all 2^(2T-1) words on
those cells is exact and complete. The census is the OR-word distribution:
fiber(u) = 4^(T-1) * P[OR word = Delta u] under the uniform Bernoulli measure.

Reports T1 (argmax), T2/T3 (full multiplicativity grids for the Renyi order-inf and
order-2 rates), T4 (the gluing gap m*(a,b)), and controls 1-5.
"""

import math
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np

TMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 18
NTHREAD = int(sys.argv[2]) if len(sys.argv) > 2 else 10

W_REF = [2, 4, 8, 16, 30, 54, 96, 170, 302, 536, 924, 1576, 2670, 4518,
         7626, 12840, 21542, 36048, 60258, 100592]

KERNEL = r"""
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <pthread.h>
static int T; static size_t NTR; static uint64_t NCFG; static int NTHREAD;
typedef struct { int id; uint64_t *cnt; } arg_t;
static void *worker(void *p) {
    arg_t *a = (arg_t *)p; uint64_t *cnt = a->cnt;
    uint64_t lo = (NCFG / NTHREAD) * (uint64_t)a->id;
    uint64_t hi = (a->id == NTHREAD - 1) ? NCFG : (NCFG / NTHREAD) * (uint64_t)(a->id + 1);
    for (uint64_t c = lo; c < hi; c++) {
        uint64_t x = c; uint32_t tr = 0;
        for (int t = 0; t < T; t++) { tr |= (uint32_t)(x & 1u) << t; x ^= (x >> 1) | (x >> 2); }
        cnt[tr]++;
    }
    return NULL;
}
int main(int argc, char **argv) {
    T = atoi(argv[1]); NTHREAD = atoi(argv[2]);
    NCFG = 1ULL << (2 * T - 1); NTR = (size_t)1 << T;
    pthread_t *th = malloc(sizeof(pthread_t) * NTHREAD);
    arg_t *args = malloc(sizeof(arg_t) * NTHREAD);
    uint64_t **cs = malloc(sizeof(uint64_t *) * NTHREAD);
    for (int i = 0; i < NTHREAD; i++) {
        cs[i] = calloc(NTR, 8); args[i].id = i; args[i].cnt = cs[i];
        pthread_create(&th[i], NULL, worker, &args[i]);
    }
    for (int i = 0; i < NTHREAD; i++) pthread_join(th[i], NULL);
    for (int i = 1; i < NTHREAD; i++)
        for (size_t w = 0; w < NTR; w++) cs[0][w] += cs[i][w];
    fwrite(cs[0], 8, NTR, stdout);
    return 0;
}
"""


def build(tmp):
    src = os.path.join(tmp, "k.c")
    exe = os.path.join(tmp, "k")
    with open(src, "w") as fh:
        fh.write(KERNEL)
    subprocess.run(["cc", "-O3", "-o", exe, src, "-lpthread"], check=True)
    return exe


def census(exe, T):
    out = subprocess.run([exe, str(T), str(NTHREAD)], check=True, capture_output=True)
    return np.frombuffer(out.stdout, dtype=np.uint64)


def delta(u, T):
    """Delta of a trace value, as a (T-1)-bit OR word."""
    return (u ^ (u >> 1)) & ((1 << (T - 1)) - 1)


def main():
    tmp = tempfile.mkdtemp(prefix="tracefiber-")
    try:
        exe = build(tmp)
        fib, Lset, p, C, W = {}, {}, {}, {}, {}
        fails = []

        print(f"Fiber census, T = 2..{TMAX}, {NTHREAD} threads.")
        print("Exact: the 2^(2T-1) cell words on [0, 2T-2] are the whole domain.\n")
        print("== controls 1-4, and the census ==")
        print(f"{'T':>3} {'W(T)':>8} {'E1 ref':>8} {'sum=4^T/2':>10} {'u~u^1':>7} "
              f"{'maxfiber':>13} {'argmax alt':>11} {'nargmax':>8}")
        for T in range(1, TMAX + 1):
            c = census(exe, T)
            fib[T] = c
            W[T] = int((c > 0).sum())
            Lset[T] = np.flatnonzero(c).astype(np.int64)

            ref = W_REF[T - 1] if T <= len(W_REF) else None
            ok_w = "OK" if ref == W[T] else ("--" if ref is None else "MISMATCH")
            if ref is not None and ref != W[T]:
                fails.append(f"control 1: W({T}) = {W[T]} != {ref}")

            tot = int(c.sum())
            ok_sum = tot == 1 << (2 * T - 1)
            if not ok_sum:
                fails.append(f"control 2: sum fiber at T={T} = {tot} != 2^{2*T-1}")

            mask = (1 << T) - 1
            ok_cpl = bool((c == c[np.arange(1 << T) ^ mask]).all())
            if not ok_cpl:
                fails.append(f"control 3: fiber(u) != fiber(u XOR 1^T) at T={T}")

            mx = int(c.max())
            args = np.flatnonzero(c == c.max())
            alt = {int(sum(((t + par) & 1) << t for t in range(T))) for par in (0, 1)}
            ok_alt = set(int(a) for a in args) == alt
            # T1 is pre-registered for T = 17, 18 only; T <= 16 is exploratory.
            if T >= 17 and not ok_alt:
                fails.append(f"T1: argmax at T={T} is not the two alternating traces")

            if T >= 2:                                   # OR words have length T-1 >= 1
                P = c.astype(float) / tot
                p[T - 1] = float(P.max()) * 2.0          # max over OR words
                C[T - 1] = float((P * P).sum()) * 2.0    # collision over OR words

            print(f"{T:>3} {W[T]:>8} {str(ref):>8} {str(ok_sum):>10} {str(ok_cpl):>7} "
                  f"{mx:>13} {str(ok_alt):>11} {len(args):>8}")

        # control 4
        exact_p1 = abs(p[1] - 0.75) < 1e-12
        if not exact_p1:
            fails.append(f"control 4: p_1 = {p[1]} != 3/4")
        print(f"\ncontrol 4: p_1 = {p[1]:.6f}, expected 0.750000 -> {exact_p1}")

        # ---- Renyi rates, and control 5 ----
        print("\n== Renyi rates of the OR-word distribution (bits per step) ==")
        print(f"{'n':>3} {'p_n':>12} {'-lg p_n / n':>12} {'local':>8} "
              f"{'C_n':>12} {'-lg C_n / n':>12} {'local':>8} {'lg W / T':>9}")
        ns = sorted(p)
        for i, n in enumerate(ns):
            lp, lc = -math.log2(p[n]), -math.log2(C[n])
            locp = f"{lp + math.log2(p[ns[i-1]]):8.4f}" if i else " " * 8
            locc = f"{lc + math.log2(C[ns[i-1]]):8.4f}" if i else " " * 8
            print(f"{n:>3} {p[n]:>12.3e} {lp/n:>12.4f} {locp} "
                  f"{C[n]:>12.3e} {lc/n:>12.4f} {locc} {math.log2(W[n+1])/(n+1):>9.4f}")

        nmax = ns[-1]
        r_inf, r_2 = -math.log2(p[nmax]) / nmax, -math.log2(C[nmax]) / nmax
        r_top = math.log2(W[nmax + 1]) / (nmax + 1)
        F6_SHANNON = 0.642   # F6, sampled h_n at n = 25
        order_ok = r_inf <= r_2 <= F6_SHANNON <= r_top
        print(f"\ncontrol 5, Renyi ordering at n = {nmax}: "
              f"inf {r_inf:.4f} <= 2 {r_2:.4f} <= Shannon (F6) {F6_SHANNON:.4f} "
              f"<= W ratio {r_top:.4f} -> {order_ok}")
        if not order_ok:
            fails.append("control 5: Renyi ordering violated")

        # ---- T2 / T3: full multiplicativity grids ----
        print("\n== T2, T3: full grids, every (n, m) with n, m >= 1, n + m <= %d ==" % nmax)
        for name, q in (("p (order inf)", p), ("C (order 2)", C)):
            viol, tested, worst = [], 0, None
            for n in ns:
                for m in ns:
                    if n + m > nmax:
                        continue
                    tested += 1
                    slack = math.log2(q[n + m]) - math.log2(q[n]) - math.log2(q[m])
                    if worst is None or slack < worst[0]:
                        worst = (slack, n, m)
                    if slack < 0:
                        viol.append((n, m, slack))
            verdict = "SUPERMULTIPLICATIVE on the whole grid" if not viol else \
                      f"VIOLATED at {len(viol)} pairs -> FINITE CERTIFICATE"
            print(f"  {name:<14} pairs tested {tested:>4}   min slack "
                  f"{worst[0]:+.4f} bits at (n,m) = ({worst[1]},{worst[2]})   {verdict}")
            if viol:
                for n, m, s in viol[:10]:
                    print(f"      violation: n={n} m={m} slack={s:+.4f}")
                cert = max(-math.log2(q[n]) / n for n in ns)
                print(f"      => h_top(G) >= {cert:.4f} bits")
                fails.append(f"T2/T3 {name}: submultiplicative somewhere (strong outcome)")
        print("  Scope: measured on this grid only. IF superadditivity of -log p and")
        print("  -log C holds for all (n, m), then every finite value of either rate is")
        print("  an upper bound on its limit and no finite computation of either")
        print("  certifies positivity. That antecedent is unproved: positive association")
        print("  was not established, and one violating pair at any larger n + m would")
        print("  instead hand over the certificate. The unconditional companion is that")
        print("  L_(n+m) is inside L_n x L_m, so (1/T) log2 W(T) bounds h above for all T.")

        # ---- T4: gluing gap ----
        print("\n== T4: minimal uniform gluing gap m*(a,b), from L_%d ==" % TMAX)
        print("'.' = undecided, no m with a + m + b <= %d; not a failure." % TMAX)
        LT = Lset[TMAX]
        pref = {S: np.unique(LT & ((1 << S) - 1)) for S in range(1, TMAX + 1)}
        for S in range(1, TMAX + 1):
            if len(pref[S]) != W[S]:
                fails.append(f"T4 precondition: prefix set at S={S} is not L_S")
        amax = min(10, TMAX - 2)
        print("a\\b " + "".join(f"{b:>4}" for b in range(1, amax + 1)))
        mstar = {}
        for a in range(1, amax + 1):
            row = f"{a:<4}"
            for b in range(1, amax + 1):
                need = W[a] * W[b]
                best = "."
                for m in range(0, TMAX - a - b + 1):
                    tr = pref[a + m + b]
                    u = tr & ((1 << a) - 1)
                    v = (tr >> (a + m)) & ((1 << b) - 1)
                    if len(np.unique(u * (1 << b) + v)) == need:
                        best = str(m)
                        mstar[(a, b)] = m
                        break
                row += f"{best:>4}"
            print(row)
        # The diagnostic is growth in a+b, not the spread over the whole table:
        # cells with larger a+b are also the ones truncation removes first, so the
        # max over decided cells at each a+b is a lower bound on the true m*.
        by_sum = {}
        for (a, b), m in mstar.items():
            by_sum.setdefault(a + b, []).append(m)
        print("\n  max decided m* by a+b (a lower bound; truncation removes the "
              "hardest cells first)")
        print("    a+b " + "".join(f"{s:>4}" for s in sorted(by_sum)))
        print("     m* " + "".join(f"{max(by_sum[s]):>4}" for s in sorted(by_sum)))
        run = [max(by_sum[s]) for s in sorted(by_sum)]
        grew = max(run) > run[0]
        print(f"  T4 kill (m* not bounded by a constant on the tested range): "
              f"{'FIRED' if grew else 'did NOT fire'}")

        # ---- T5: follower rigidity. Post-hoc, added after T4 fired; a measurement
        # with no kill attached, recorded because it is what makes T4 structural. ----
        print("\n== T5 (post-hoc, not pre-registered): follower rigidity ==")
        print("R(u) = 1 + the LAST offset m at which the trace symbol at time a+m is")
        print("forced over all extensions of u. Forcing recurs after a gap (it does at")
        print("a = 8), so the initial forced run undercounts and is not the right")
        print("quantity. R*(a) = max_u R(u) is exactly m*(a,1): the smallest offset past")
        print("which no length-a word forces the next symbol. Unbounded R* therefore")
        print("denies any uniform gluing gap outright, rather than bounding one below.")
        print(f"  fiber(0^T) = {int(fib[TMAX][0])}, "
              f"fiber(1^T) = {int(fib[TMAX][(1 << TMAX) - 1])} at T = {TMAX}: both rigid.")
        print("  But 1^a is NOT the gluing obstruction -- its forced zero triangle has")
        print("  expired by time a. The extremal words below are the obstruction, and")
        print("  no characterisation of them was found.")
        print(f"  {'a':>3} {'R*(a)':>6} {'m*(a,1)':>8} {'#argmax':>8}  "
              f"{'extremal u (t=0..a-1)':<22} Delta u")
        LT = Lset[TMAX]
        for a in range(2, min(13, TMAX - 5)):
            ua = LT & ((1 << a) - 1)
            best, arg = -1, []
            for u in np.unique(ua):
                sel = LT[ua == u]
                forced = [m for m in range(0, TMAX - a)
                          if len(np.unique((sel >> (a + m)) & 1)) == 1]
                r = max(forced) + 1 if forced else 0
                if r > best:
                    best, arg = r, [u]
                elif r == best:
                    arg.append(u)
            ident = mstar.get((a, 1))
            u0 = int(arg[0])
            d = (u0 ^ (u0 >> 1)) & ((1 << (a - 1)) - 1)
            bu = "".join(str((u0 >> t) & 1) for t in range(a))
            bd = "".join(str((d >> t) & 1) for t in range(a - 1))
            flag = "" if ident is None or ident == best else "   R* != m*(a,1)"
            print(f"  {a:>3} {best:>6} {str(ident):>8} {len(arg):>8}  "
                  f"{bu:<22} {bd}{flag}")
            if ident is not None and ident != best:
                fails.append(f"T5: R*({a}) = {best} but m*({a},1) = {ident}")

        print("\n== verdict ==")
        if fails:
            for f in fails:
                print("  FAIL:", f)
        else:
            print("  all controls passed; no pre-registered kill inverted the conclusion")
        return 1 if any(f.startswith("control") for f in fails) else 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
