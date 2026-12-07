"""Per-constraint survival ratio of the one-time pin, across words and widths.

For each primitive necklace of period <= 5 (all phases) and each width W, impose the pin constraint by
constraint on all 2^(W-1) left rows with leftmost one at -W, and record for every constraint with
>= 2 survivors before it the ratio after/before. Reports the maximum ratio, how many constraints
have ratio exactly 1 (kill nobody), and the maximum of log2(survivors) - (free_bits - constraints).
A uniform bound ratio <= rho < 1 would prove the uniform pin statement by itself.
Writes pin_ratio.json.
"""
import json, sys
import numpy as np
from pin_halving import necklaces, run

def main():
    Wmax = int(sys.argv[1]) if len(sys.argv) > 1 else 18
    out = {}
    worst = []
    for p in range(2, 6):
        for w in necklaces(p):
            for ph in range(p):
                key = f"{w}@{ph}"; rec = {}
                for W in range(6, Wmax + 1):
                    hist = run(w, ph, W, 8 * W + 40)
                    n0 = 1 << (W - 1); prev = n0; ratios = []; dev = []
                    for i, (t, cnt) in enumerate(hist):
                        if prev >= 2: ratios.append(cnt / prev)
                        if cnt > 0: dev.append(np.log2(cnt) - ((W - 1) - (i + 1)))
                        prev = cnt
                    ones = sum(1 for r in ratios if r == 1.0)
                    rec[W] = dict(max_ratio=max(ratios), n_ratio_one=ones, n_constraints=len(ratios),
                                  max_dev=float(max(dev)) if dev else None, min_dev=float(min(dev)) if dev else None,
                                  killed=hist[-1][1] == 0)
                out[key] = rec
                mr = max(r["max_ratio"] for r in rec.values()); no = sum(r["n_ratio_one"] for r in rec.values())
                md = max(r["max_dev"] for r in rec.values() if r["max_dev"] is not None)
                worst.append((mr, key))
                print(f"{key}: max ratio {mr:.3f}, constraints killing nobody {no}, max log2-deviation {md:.2f}, all killed {all(r['killed'] for r in rec.values())}", flush=True)
    json.dump(out, open("pin_ratio.json", "w"))
    print("overall max ratio", max(worst))

if __name__ == "__main__":
    main()
