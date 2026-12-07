"""N(y << s) for s = 0..S: does moving a seed away from the wall remove, keep or add bad events?

y << s sets x_1..x_s = 0 and puts the seed at cells s+1... Seeds: the per-width argmax seeds of
adv_budget_W22.json plus a fixed random sample of widths 6..22. For each: N, entry block and the
bad-event times at every shift; the lock shift (smallest s0 with N(y << s) = 0 for all s0 <= s <= S)
and the certificate shift (smallest s with (y << s) certified at block 0).
Also, from adv_budget_W22.npz: max N over all seeds of width <= 22 whose s lowest cells are zero,
and the fraction of 20-prefixes with s leading zero cells that lie in S20.
Writes adv_shift.json.
"""
import json
import random
import sys
import time
from multiprocessing import Pool

import numpy as np

from adv_lib import HERE, S20, certified, run

S = 40


def one(y):
    rows = []
    for s in range(S + 1):
        bad, e, why = run(y << s)
        if e is None:
            raise RuntimeError("uncertified %d << %d" % (y, s))
        rows.append(dict(s=s, N=len(bad), entry=e, cert=why, bad=bad))
    lock = S + 1
    while lock > 0 and rows[lock - 1]["N"] == 0:
        lock -= 1
    cert0 = next((s for s in range(S + 1) if certified(y << s)), None)
    Ns = [r["N"] for r in rows]
    return dict(seed=y, width=y.bit_length(), N=Ns, entry=[r["entry"] for r in rows],
                bad_by_shift={r["s"]: r["bad"] for r in rows if r["bad"]},
                lock_shift=lock, cert_at_block0_shift=cert0,
                increases=[s for s in range(1, S + 1) if Ns[s] > Ns[s - 1]],
                max_over_shifts=max(Ns), argmax_shift=Ns.index(max(Ns)))


def main():
    t0 = time.time()
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    bud = json.loads((HERE / "adv_budget_W22.json").read_text())
    seeds = []
    for w, p in bud["per_width"].items():
        seeds += p["argmax"][:4]
    rng = random.Random(20261002)
    for _ in range(300):
        w = rng.randint(6, 22)
        seeds.append((1 << (w - 1)) | rng.getrandbits(w - 1))
    seeds = sorted(set(s for s in seeds if s))
    with Pool(workers) as pool:
        res = pool.map(one, seeds)
    out = dict(S=S, seeds=len(seeds))
    out["lock_shift_hist"] = {}
    for r in res:
        out["lock_shift_hist"][r["lock_shift"]] = out["lock_shift_hist"].get(r["lock_shift"], 0) + 1
    out["lock_shift_hist"] = dict(sorted(out["lock_shift_hist"].items()))
    out["max_lock_shift"] = max(r["lock_shift"] for r in res)
    out["max_cert0_shift"] = max(r["cert_at_block0_shift"] for r in res)
    out["seeds_where_some_shift_beats_s0"] = [dict(seed=r["seed"], N0=r["N"][0], max=r["max_over_shifts"],
                                                   at=r["argmax_shift"]) for r in res
                                              if r["max_over_shifts"] > r["N"][0]]
    out["count_some_shift_beats_s0"] = len(out["seeds_where_some_shift_beats_s0"])
    out["max_N_at_shift"] = {s: max(r["N"][s] for r in res) for s in range(S + 1)}
    out["mean_N_at_shift"] = {s: round(sum(r["N"][s] for r in res) / len(res), 3) for s in range(S + 1)}
    out["per_seed"] = res

    N = np.load(HERE / "adv_budget_W22.npz")["N"]
    ys = np.arange(N.size)
    out["exhaustive_max_N_with_s_low_zero_cells_W22"] = {
        s: int(N[(ys & ((1 << s) - 1)) == 0].max()) for s in range(0, 21)}
    s20 = np.frombuffer(S20, np.uint8)
    out["S20_fraction_with_s_leading_zero_cells"] = {
        s: round(float(s20[::1 << s].mean()), 6) for s in range(0, 21)}
    out["seconds"] = round(time.time() - t0, 1)
    (HERE / "adv_shift.json").write_text(json.dumps(out, indent=1) + "\n")
    for k in ("lock_shift_hist", "max_lock_shift", "max_cert0_shift", "count_some_shift_beats_s0",
              "max_N_at_shift", "exhaustive_max_N_with_s_low_zero_cells_W22",
              "S20_fraction_with_s_leading_zero_cells", "seconds"):
        print(k, out[k])
    print(out["seeds_where_some_shift_beats_s0"][:20])


if __name__ == "__main__":
    main()
