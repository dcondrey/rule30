"""How far back does the left completion look into the right response?

Under the alternating centre (phase 0) the left cell L(k) = x_(-k)(0) is a Boolean function of h(0..(k-1)/2),
h(s) = x_1(2s) (odd-time values of x_1 are masked by c = 1). If the dependence were on a bounded window of h, the
finiteness condition "L(k) = 0 for all k > W" would be a finite-automaton condition on h alone. Estimate: for
random h (optionally with no two consecutive 1s, the constraint every realisable response obeys), the influence of
h(j) on L(k) is the fraction of samples where flipping h(j) flips L(k). Reports, at checkpoints k, the influential
j's, the span and the mean influence by distance (k-1)/2 - j. Usage: completion_dependency.py K samples seed"""
import sys, random
K, N, seed = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rng = random.Random(seed)
T = K + 3
C = sum(((t % 2) << t) for t in range(T))          # c(t) = t mod 2
mask = (1 << T) - 1
def completion(h):                                  # h: list of bits, h[s] = x_1(2s); L[k-1] = x_(-k)(0)
    x1 = sum((h[s] << (2 * s)) for s in range(len(h)) if 2 * s < T)
    prev2, prev1 = x1, C; L = []
    for k in range(1, K + 1):
        new = ((prev1 >> 1) ^ (prev1 | prev2)) & mask
        L.append(new & 1); prev2, prev1 = prev1, new
    return L
S = (K + 1) // 2 + 1
for no11 in (False, True):
    infl = [[0] * S for _ in range(K + 1)]
    cnt = [0] * S
    for _ in range(N):
        if no11:
            h = []
            for s in range(S):
                h.append(0 if (h and h[-1] == 1) else rng.randint(0, 1))
        else:
            h = [rng.randint(0, 1) for _ in range(S)]
        base = completion(h)
        for j in range(S):
            h2 = h[:]; h2[j] ^= 1
            if no11 and ((j > 0 and h2[j] and h2[j - 1]) or (j + 1 < S and h2[j] and h2[j + 1])): continue
            cnt[j] += 1
            L2 = completion(h2)
            for k in range(1, K + 1):
                if L2[k - 1] != base[k - 1]: infl[k][j] += 1
    print(f"{'no-11 responses' if no11 else 'unconstrained h'}, {N} samples, K = {K}:")
    for k in (6, 12, 24, 48, 96, 144, K):
        prof = [(j, infl[k][j] / cnt[j]) for j in range(S) if cnt[j] and infl[k][j]]
        jmax = (k - 1) // 2
        far = [(j, round(p, 3)) for j, p in prof if j <= jmax - 8]
        print(f"  L({k}): depends on {len(prof)} of the {jmax + 1} available h-bits (j <= {jmax}); "
              f"influence of the newest bit h({jmax}) = {infl[k][jmax] / max(cnt[jmax], 1):.3f}; "
              f"bits at distance >= 8 with influence: {len(far)}, mean influence there {sum(p for _, p in far) / max(len(far), 1):.3f}; "
              f"smallest influential j = {prof[0][0] if prof else None}", flush=True)
    # mean influence as a function of distance d = jmax - j, averaged over k in [40, K]
    acc = {}
    for k in range(40, K + 1):
        jmax = (k - 1) // 2
        for j in range(jmax + 1):
            if cnt[j]:
                d = jmax - j; acc.setdefault(d, []).append(infl[k][j] / cnt[j])
    print("  mean influence by distance d = (k-1)/2 - j, k in [40, K]:",
          {d: round(sum(v) / len(v), 3) for d, v in sorted(acc.items()) if d <= 40 and (d <= 12 or d % 4 == 0)}, flush=True)
