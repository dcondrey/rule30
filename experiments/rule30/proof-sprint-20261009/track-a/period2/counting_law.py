"""The counting law K(W, f) = log2 |P_(n_K)| - c over the exact widths of a prefix_overhang.py log (addendum 4, task 2).

For each width whose line reports an exact value (K(W,f) = K, not a truncated bound) and W >= Wmin, n_K =
floor((W + K - 1)/2) + 1 is the prefix length the last surviving check depends on, and c = log2 |P_(n_K)| - K is the
number of bits by which the overhang falls short of the logarithm of the language. Prints every (W, K, n_K, c),
then the mean, standard deviation and range of c, and the prediction log2 |P_n| - mean c at the widths given (with
|P_n| from the language where n is in range, else from the polynomial fit |P_n| ~ A n^beta over the upper half of
the language, A and beta printed). Usage: counting_law.py N phase logfile [Wmin] [W_pred ...] [lang=<language json>]"""
import sys, os, re, json, gzip, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if not a.startswith("lang=")]
lang = [a[5:] for a in sys.argv[1:] if a.startswith("lang=")]        # lang=<file> overrides the language path (other rules)
N, F, logfile = int(args[0]), int(args[1]), args[2]
Wmin = int(args[3]) if len(args) > 3 else 30
preds = [int(x) for x in args[4:]]
tag = f"n{N}" if F == 0 else f"n{N}_f{F}"

def load_language(path):
    if os.path.exists(path): return json.load(open(path))
    return json.load(gzip.open(path + ".gz", "rt"))
J = load_language(lang[0] if lang else os.path.join(HERE, "logs", f"response_language_sat_{tag}.json"))
cnt = {n: len(J["P"][str(n)]) for n in range(1, N + 1)}
rows = []
for line in open(logfile):
    m = re.match(r"W=\s*(\d+) f(\d): K\(W,\d\) (=|>=) (\d+)", line)
    if not m: continue
    W, f, rel, K = int(m.group(1)), int(m.group(2)), m.group(3), int(m.group(4))
    assert f == F, line
    if rel != "=" or W < Wmin: continue
    nK = (W + K - 1) // 2 + 1
    assert nK <= N, (W, K, nK)
    c = math.log2(cnt[nK]) - K
    rows.append((W, K, nK, c))
    print(f"W={W:3d} K={K:2d} n_K={nK:2d} |P_n_K|={cnt[nK]:6d} log2={math.log2(cnt[nK]):6.2f} c={c:5.2f}")
cs = np.array([r[3] for r in rows])
print(f"phase {F}, language n <= {N}, {len(rows)} exact widths W >= {Wmin} ({rows[0][0]} .. {rows[-1][0]}): "
      f"c mean {cs.mean():.2f}, standard deviation {cs.std():.2f}, range {cs.min():.1f} to {cs.max():.1f}")
ns = np.arange(N // 2, N + 1, dtype=float); ys = np.log(np.array([cnt[int(n)] for n in ns]))
A = np.vstack([np.log(ns), np.ones_like(ns)]).T; beta, lnA = np.linalg.lstsq(A, ys, rcond=None)[0]
print(f"polynomial fit over n in [{N//2}, {N}]: |P_n| ~ {math.exp(lnA):.4g} n^{beta:.3f}")
for W in preds:
    # K solves K = log2 |P_((W+K-1)//2+1)| - c; iterate from the fit
    K = 10.0
    for _ in range(50):
        n = (W + int(round(K)) - 1) // 2 + 1
        lp = math.log2(cnt[n]) if n <= N else (lnA + beta * math.log(n)) / math.log(2)
        K = lp - cs.mean()
    n = (W + int(round(K)) - 1) // 2 + 1
    print(f"prediction at W={W}: n_K={n} ({'language' if n <= N else 'fit'}), log2|P_n|={lp:.2f}, K = {K:.1f}")
