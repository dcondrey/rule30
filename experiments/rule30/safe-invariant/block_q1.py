"""Smallest certifying window of each S20/T28 miss from its own late window states.

starts(R, L) = L-prefixes of RHP(R) at t = 0 mod 4 in [2400, 2800). L scanned upward one at a
time from L0; closure SAFE is monotone in L (the L-prefix after a block depends on cells
1..L+4 only), so the scan stops one window after the first SAFE. Seeds may be synthetic
(block_synth.py) and are passed as a JSON list in a file or as comma-separated integers.
Output: block_q1_<tag>.json with every (L, status, closure size, seconds).
"""
import json, sys, time
from multiprocessing import Pool
from cycle_closure import late_prefixes, closure
MAXS = int(sys.argv[4]) if len(sys.argv) > 4 else 1_500_000
def run(args):
    R, L0, Lmax = args
    out = []; first = None
    for L in range(L0, Lmax + 1):
        t0 = time.time()
        st, n = closure(late_prefixes(R, L, burn=2400, T=2800), L, max_states=MAXS)
        nst = len(late_prefixes(R, L, burn=2400, T=2800))
        out.append([L, st, n, nst, round(time.time() - t0, 1)])
        if st == "SAFE" and first is None: first = L
        elif first is not None: break
    return dict(R=R if R < (1 << 64) else f"synthetic:{R.bit_length()}bits", runs=out, L_min=first)
if __name__ == "__main__":
    tag, spec, L0 = sys.argv[1], sys.argv[2], int(sys.argv[3])
    seeds = json.load(open(spec)) if spec.endswith(".json") else [int(x) for x in spec.split(",")]
    Lmax = 64
    res = []
    with Pool(2) as p:
        for r in p.imap(run, [(R, L0[i] if isinstance(L0, list) else L0, Lmax) for i, R in enumerate(seeds)]):
            res.append(r); print(r["R"], "L_min", r["L_min"], [x[:3] for x in r["runs"]], flush=True)
    json.dump(res, open(f"block_q1_{tag}.json", "w"), indent=1)
