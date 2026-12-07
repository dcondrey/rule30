"""Drive 01 (w(t)=t%2), Rule 30 (and 210) left half-plane, rows of width <= W. For column -1 restricted to
odd times, even times, and all times, test every periodic target of period q in the decimated index
(q <= 3 for the half-phases, q <= 4 for all times): count rows matching the target for the first n samples,
n = 2W and 6W. Writes decimation_survey.json."""
import json, sys
from itertools import product
import numpy as np

def run(rule, W, nmax):
    c = [t % 2 for t in range(2 * nmax + 8 * W + 8)]; T = len(c)
    rows = np.arange(1 << W, dtype=np.int64); width = W + T + 4
    x = np.zeros((1 << W, width), dtype=np.uint8)
    for i in range(W): x[:, width - 1 - W + i] = (rows >> i) & 1
    l = []
    for t in range(T):
        x[:, width - 1] = c[t]; l.append(x[:, width - 2].copy())
        a = np.zeros_like(x); a[:, 1:] = x[:, :-1]; b = np.zeros_like(x); b[:, :-1] = x[:, 1:]
        x = a ^ (x | b) if rule == 30 else a ^ ((1 - x) & b); x[:, width - 1] = 0
    return np.array(l)             # l[t, row]

def main():
    W = int(sys.argv[1]) if len(sys.argv) > 1 else 14
    out = {}
    for rule in (30, 210):
        L = run(rule, W, 6 * W)
        for name, times in (("odd", range(1, len(L), 2)), ("even", range(0, len(L), 2)), ("all", range(len(L)))):
            times = list(times); res = {}
            qmax = 4 if name == "all" else 3
            for q in range(1, qmax + 1):
                for pat in product((0, 1), repeat=q):
                    if any(pat == pat[:d] * (q // d) for d in range(1, q) if q % d == 0): continue
                    alive = np.ones(1 << W, dtype=bool); rec = {}
                    for n, t in enumerate(times[: 6 * W], 1):
                        alive &= (L[t] == pat[(n - 1) % q])
                        if n in (2 * W, 6 * W): rec[n] = int(alive.sum())
                    res["".join(map(str, pat))] = rec
            out[f"{rule}:{name}"] = res
            surv = {k: v for k, v in res.items() if v[6 * W] > 0}
            print(f"rule {rule} column -1 at {name:4s} times, W={W}: targets tested {len(res)}, surviving to n={6*W}: {surv if surv else 'none'}; at n={2*W} nonzero: {[k for k,v in res.items() if v[2*W]>0]}", flush=True)
    json.dump(out, open("decimation_survey.json", "w"))

if __name__ == "__main__":
    main()
