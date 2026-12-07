"""Closure of the bare alternating-orbit L-prefix (single start, time phase 0) at L = 6..56, cap 3M."""
import json, time
from cycle_closure import closure
from block_synth import orbit_row
out = []
for L in range(6, 57):
    t0 = time.time(); st, n = closure({orbit_row(0, L)}, L, max_states=3_000_000)
    out.append([L, st, n, round(time.time() - t0, 1)]); print(out[-1], flush=True)
json.dump(out, open("block_orbit_bare.json", "w"))
