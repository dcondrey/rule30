"""Analysis of the exact prefix language written by response_language_sat.py (task 1 of addendum 4).

Reads logs/response_language_sat_n{N}.json and prints: the counts |P_n| with log2 |P_n| / n and the per-step growth
log2 (|P_n| / |P_{n-1}|); the number of right-special words s(n) = |P_{n+1}| - |P_n| (words with both extensions
realisable); least-squares fits of log |P_n| against log n (polynomial model, exponent beta) and against n
(exponential model, rate) over the upper half of the range, with the residual of each; the number of minimal
forbidden words per length; follower-set counts |{ F_k(w) : w in P_n }| with F_k(w) = { u in {0,1}^k : w u in
P_{n+k} }, for k = 1..kmax (a sofic shift with a right-resolving presentation on Q states has at most 2^Q distinct
follower sets, so the counts are bounded in n and k for a sofic shift); and the entropy bounds h_l = log2 of the
spectral radius of the edge graph on P_{l-1} with edges P_l (the shift of finite type X_l of allowed l-blocks,
containing X_H), by power iteration, decreasing in l. Usage: response_language_analysis.py N kmax [lang=<language json>]"""
import sys, os, json, math, collections
import numpy as np, scipy.sparse as sp
HERE = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if not a.startswith("lang=")]
lang = [a[5:] for a in sys.argv[1:] if a.startswith("lang=")]        # lang=<file> overrides the language path (other rules, phases)
N = int(args[0]); kmax = int(args[1]) if len(args) > 1 else 12

def load_language(path):
    """The language file, or its gzip twin when only that is present (the .json.gz is what the repository keeps)."""
    import gzip
    if os.path.exists(path): return json.load(open(path))
    return json.load(gzip.open(path + ".gz", "rt"))
J = load_language(lang[0] if lang else os.path.join(HERE, "logs", f"response_language_sat_n{N}.json"))
P = {n: J["P"][str(n)] for n in range(1, N + 1)}
cnt = {n: len(P[n]) for n in P}
print("n |P_n| log2|P_n|/n log2ratio s(n)=|P_{n+1}|-|P_n| minimal-forbidden(n)")
mf = collections.Counter(n for n, w in J["minimal_forbidden"])
for n in range(1, N + 1):
    r = math.log2(cnt[n] / cnt[n - 1]) if n > 1 else float("nan")
    s = cnt[n + 1] - cnt[n] if n < N else None
    print(f"{n:3d} {cnt[n]:7d} {math.log2(cnt[n])/n:.4f} {r:.4f} {s if s is not None else '-':>6} {mf.get(n, 0):4d}")
ns = np.array([n for n in range(N // 2, N + 1)], dtype=float); ys = np.log(np.array([cnt[int(n)] for n in ns], dtype=float))
A = np.vstack([np.log(ns), np.ones_like(ns)]).T; beta, c1 = np.linalg.lstsq(A, ys, rcond=None)[0]
res_poly = float(np.sqrt(np.mean((A @ np.array([beta, c1]) - ys) ** 2)))
A2 = np.vstack([ns, np.ones_like(ns)]).T; rate, c2 = np.linalg.lstsq(A2, ys, rcond=None)[0]
res_exp = float(np.sqrt(np.mean((A2 @ np.array([rate, c2]) - ys) ** 2)))
print(f"fits over n in [{N//2}, {N}]: polynomial |P_n| ~ n^beta with beta = {beta:.3f} (rms residual of log {res_poly:.4f}); "
      f"exponential |P_n| ~ 2^(h n) with h = {rate/math.log(2):.4f} bits (rms residual {res_exp:.4f})")
# follower sets, linear time: group P_{n+k} by its n-prefix
print(f"follower-set counts |{{F_k(w) : w in P_n}}| for k = 1..{kmax} (rows n):")
for n in range(1, N):
    row = []
    for k in range(1, min(kmax, N - n) + 1):
        groups = collections.defaultdict(set)
        for u in P[n + k]: groups[u[:n]].add(u[n:])
        row.append(len(set(frozenset(v) for v in groups.values())))
    print(f"  n={n:3d}: " + " ".join(f"{c:6d}" for c in row), flush=True)
print("SFT entropy bounds h_l (log2 spectral radius of the P_l block graph on P_{l-1}):")
out = []
for l in range(2, N + 1):
    index = {v: i for i, v in enumerate(P[l - 1])}; m = len(index)
    rows = [index[w[:-1]] for w in P[l]]; cols = [index[w[1:]] for w in P[l]]
    A = sp.csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(m, m))
    x = np.ones(m) / math.sqrt(m); lam = 0.0
    for it in range(5000):
        y = A @ x; nrm = np.linalg.norm(y)
        if nrm == 0: break
        y /= nrm
        if np.linalg.norm(y - x) < 1e-12: x = y; break
        x = y
    y = A @ x; lam = float(y @ x)
    out.append((l, math.log2(lam) if lam > 0 else float("-inf")))
print("  " + " ".join(f"l={l}:{h:.4f}" for l, h in out))
