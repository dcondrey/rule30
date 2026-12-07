"""Window b+4 (one below the structural certificate) for synthetic k = 5, 6 at a 6M-state cap."""
import json, time
from cycle_closure import late_prefixes, closure
for k in (5, 6):
    R = json.load(open(f"block_synth_k{k}.json"))[0]; L = 7 * k + 12
    t0 = time.time(); st, n = closure(late_prefixes(R, L, burn=2400, T=2800), L, max_states=6_000_000)
    print("k", k, "L", L, st, n, round(time.time() - t0, 1), flush=True)
