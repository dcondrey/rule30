"""Independent census and null model for the [C] and diagnostic claims of attempt-backward-tree.md.

A  Brute force over ALL 2^(w-1) seeds of width w (no level construction, no halving assumption),
   vectorised on uint64: after t forward steps the low 64-t bits are exact, and C_k, rho_k read bits
   0 and 1 at time 2k, so the counts are exact for k <= 30.  Reports free(w), free_hc(w), free_hc5(w)
   (max consecutive conditions kept minus ceil(w/2), floored at 0) and the number of seeds past the
   controllable phase under each filter, w = 8..W_MAX, to compare with the author's level census
   (backward-tree_hc5_census.log) and RESULTS-FORWARD-SURVIVOR-W40.md Tables 1 and 2.
B  Null model for the free phase: N seeds past the controllable phase (N from the census), each free
   step passes (L1) with probability 1/2 and appends a fair-coin rho symbol that must keep the trace
   inside the filter (hc: no 11; hc5: no 11, no 00000; R: the full trace language, modelled by its
   entropy 0.124 as N = 2^(0.062 w) seeds and admissible-extension fraction 2^0.124 / 2).  Reports
   the Monte Carlo expected maximum free phase per width and the slope per unit w, against the
   attempt's "0.03 w under either filter".
C  Growth rate (entropy) of the hc and hc5 languages by transfer matrix.
Usage: uv run --no-project --with numpy python refute_backward-tree_census.py [W_MAX=22]
"""
import sys
import numpy as np

W_MAX = int(sys.argv[1]) if len(sys.argv) > 1 else 22
KCAP = 30
rng = np.random.default_rng(7)


def F(X):
    return (X >> np.uint64(1)) ^ (X | (X << np.uint64(1)))


print("=== A. brute-force census over all seeds, three filters")
print("w | past controllable (L1 / hc / hc5) | free(w) / free_hc(w) / free_hc5(w) | hc free profile")
census_N = {}
for w in range(8, W_MAX + 1):
    X = np.arange(1 << (w - 1), 1 << w, dtype=np.uint64)
    n = X.size
    alive = {name: np.ones(n, dtype=bool) for name in ("L1", "hc", "hc5")}
    surv = {name: np.zeros(n, dtype=np.int64) for name in alive}
    prev = np.zeros(n, dtype=np.int64)          # rho_(k-1)
    zrun = np.zeros(n, dtype=np.int64)          # current run of rho = 0
    for k in range(KCAP):
        c = ((X & np.uint64(1)) ^ ((X >> np.uint64(1)) & np.uint64(1))).astype(np.int64)
        rho = 1 - (X & np.uint64(1)).astype(np.int64)
        ok_l1 = c == 1
        ok_hc = ok_l1 & ~((rho == 1) & (prev == 1) & (k > 0))
        zrun = np.where(rho == 0, zrun + 1, 0)
        ok_hc5 = ok_hc & ~(zrun >= 5)
        for name, ok in (("L1", ok_l1), ("hc", ok_hc), ("hc5", ok_hc5)):
            alive[name] &= ok
            surv[name] += alive[name]
        prev = rho
        X = F(F(X))
    k0 = (w + 1) // 2
    out = []
    Ns = []
    for name in ("L1", "hc", "hc5"):
        s = surv[name]
        N = int((s >= k0).sum())
        Ns.append(N)
        out.append(max(0, int(s.max()) - k0))
    prof = [int((surv["hc"] >= k0 + e).sum()) for e in range(1, out[1] + 1)]
    census_N[w] = Ns
    print(f"{w:2d} | {Ns[0]:6d} / {Ns[1]:5d} / {Ns[2]:5d} | {out[0]:2d} / {out[1]:2d} / {out[2]:2d} | {' '.join(map(str, prof))}")

# ---------------------------------------------------------------- C (needed by B)
print()
print("=== C. entropies by transfer matrix (bits per rho symbol)")


def entropy(forbidden, memory):
    states = list(range(1 << memory))
    T = np.zeros((len(states), len(states)))
    for s in states:
        for a in (0, 1):
            word = [(s >> i) & 1 for i in range(memory)][::-1] + [a]
            bad = any(word[len(word) - len(f):] == f for f in forbidden if len(f) <= len(word))
            if not bad:
                t = ((s << 1) | a) & ((1 << memory) - 1)
                T[s, t] += 1
    return np.log2(max(abs(np.linalg.eigvals(T))))


h_hc = entropy([[1, 1]], 4)
h_hc5 = entropy([[1, 1], [0, 0, 0, 0, 0]], 4)
print(f"hc: {h_hc:.4f} (log2 phi = {np.log2((1 + 5 ** 0.5) / 2):.4f}); hc5: {h_hc5:.4f}; R (RESULTS-R-STRUCTURE.md): 0.124")

# ---------------------------------------------------------------- B
print()
print("=== B. null model: expected maximum free phase over N seeds, Monte Carlo (400 replicates)")


def null_max(N, filt, p_l1=0.5, reps=400):
    """Each seed: repeat {pass (L1) w.p. 1/2; append fair-coin rho symbol; filter}; free = steps kept."""
    res = []
    for _ in range(reps):
        best = 0
        alive = N
        prev = rng.integers(0, 2, N)
        zrun = np.where(prev == 0, 1, 0)
        cur = np.ones(N, dtype=bool)
        e = 0
        while cur.any() and e < 200:
            e += 1
            coin = rng.random(N) < p_l1
            rho = rng.integers(0, 2, N)
            ok = coin
            if filt in ("hc", "hc5"):
                ok = ok & ~((rho == 1) & (prev == 1))
            zrun = np.where(rho == 0, zrun + 1, 0)
            if filt == "hc5":
                ok = ok & ~(zrun >= 5)
            if filt == "R":
                ok = coin & (rng.random(N) < 2 ** 0.124 / 2)
            cur &= ok
            prev = rho
            if cur.any():
                best = e
        res.append(best)
    return float(np.mean(res))


author_N = {"hc": {30: 775, 32: 1255, 34: 2150, 36: 3482, 38: 5625, 40: 8808},
            "hc5": {30: 424, 32: 655, 34: 1020, 36: 1606, 38: 2428, 40: 3622}}
measured = {"hc": {30: 5, 32: 6, 34: 6, 36: 5, 38: 6, 40: 7}, "hc5": {30: 5, 32: 4, 34: 6, 36: 5, 38: 6, 40: 6}}
for filt in ("hc", "hc5"):
    ws = sorted(author_N[filt])
    pred = [null_max(author_N[filt][w], filt) for w in ws]
    slope = np.polyfit(ws, pred, 1)[0]
    print(f"{filt}: N from the census {[author_N[filt][w] for w in ws]}; null E[max free] "
          f"{[round(p, 1) for p in pred]} at w={ws}; slope {slope:.3f} per unit w; measured {[measured[filt][w] for w in ws]}")
ws = [30, 40, 60, 80, 120, 160]
pred = [null_max(int(round(2 ** (0.124 * w / 2))), "R") for w in ws]
slope = np.polyfit(ws, pred, 1)[0]
print(f"R (entropy 0.124, N = 2^(0.062 w)): null E[max free] {[round(p, 1) for p in pred]} at w={ws}; slope {slope:.3f} per unit w")
print("analytic slope log_(1/p)(N) per unit w: hc "
      f"{h_hc / 2 / np.log2(1 / (0.5 * (1 - 0.5 / (1 + (1 + 5 ** 0.5) / 2)))):.3f}, R {0.124 / 2 / np.log2(2 / (0.5 * 2 ** 0.124)):.3f}")
