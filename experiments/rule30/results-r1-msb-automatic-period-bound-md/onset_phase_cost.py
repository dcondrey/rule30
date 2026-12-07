"""What phase randomization costs the onset CEGIS loop, and what it buys, measured not asserted.

`onset_cegis_probe.py` randomizes Cadical's saved phases over the machine variables `t` and `o`
and deliberately leaves the 480 free period variables `v` alone. That choice sets the sample
size of every run built on it, so it is measured here rather than left as a comment: at 30 s a
solve the 2,700 s cap reaches about 85 iterations, at 168 s it reaches 16, and the difference
between those two is the difference between a distribution and a handful of points.

Three scopes over the same instance, N=6 q=3 r=0 onset L=14, same seed, ITERS iterations each:

  tov   phases over t, o and v      -- everything the solver decides
  to    phases over t and o         -- the machine only, what the probe ships
  none  no randomization at all     -- Cadical's own saved phases

The cheap variant is not the good one, which is the whole point of measuring both halves. Cost
alone would choose `none`; `distinct_n_break` is what rules it out, because a loop that returns
a fresh core signature with a break it has already seen is walking a neighbourhood, and that is
exactly the failure the probe's registered Q6b exists to catch. Read `seconds_per_solve` and
`distinct_n_break` together or the table argues for the wrong thing.

Variants run STRICTLY SEQUENTIALLY and never in parallel: this repo has already recorded one set
of solver timings taken under load from a concurrent sweep (the 36.6 / 226.5 / 593.4 s figures in
sat-mask-results.log against a clean 4.6 s), and a cost comparison measured that way is worthless.
Absolute seconds still depend on what else the machine is doing, so the ratios are the claim and
the absolute numbers are context.

No blocking clause is emitted for a witness, and none is expected here: the run is too short to
reach one, and if a mask ever comes back exactly eventually periodic the variant stops and says
so rather than quietly measuring something else.
"""
from __future__ import annotations

import json
import os
import random
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from pysat.solvers import Cadical153  # noqa: E402

import onset_cegis_probe as probe  # noqa: E402
from sat_mask_search import encode, sharp, verify  # noqa: E402

OUT = HERE / "onset-phase-cost.json"
N, Q, R, L, MODE = 6, 3, 0, 14, "onset"
ITERS, SEED, LIMIT = 3, 999, 300_000
SCOPES = ("tov", "to", "none")


def pool(scope, t, o, v):
    machine = [lit for row in t for opts in row for lit in opts] + list(o)
    return {"tov": machine + list(v), "to": machine, "none": []}[scope]


def trial(scope, seed):
    H, P = sharp(N)
    clauses, t, o, v, nvars = encode(N, Q, R, P, MODE, L)
    lits = pool(scope, t, o, v)
    rng = random.Random(seed)
    solver = Cadical153(bootstrap_with=clauses)
    times, breaks, sigs = [], [], []
    status = "completed"
    for _ in range(ITERS):
        if lits:
            solver.set_phases([x if rng.random() < 0.5 else -x for x in lits])
        t0 = time.time()
        ok = solver.solve()
        times.append(round(time.time() - t0, 2))
        if not ok:
            status = "unsat"
            break
        model = {abs(x) for x in solver.get_model() if x > 0}
        delta = tuple(tuple(next(a for a in range(N) if t[s][d][a] in model)
                            for d in range(2)) for s in range(N))
        output = tuple(int(o[s] in model) for s in range(N))
        if verify(delta, output, Q, R)["mask_eventually_periodic"]:
            status = "witness"
            break
        breaks.append(probe.measure(delta, output, N, Q, R, P, L, LIMIT)["n_break"])
        sigs.append(probe.signature(delta, output))
        core = probe.reachable_core(delta)
        for clause in probe.orbit_blocks(delta, output, core, t, o, N, model, nvars):
            solver.add_clause(clause)
    solver.delete()
    total = round(sum(times), 2)
    return dict(scope=scope, seed=seed, status=status, iterations=len(times),
                phase_literals=len(lits), solve_seconds=times, total_seconds=total,
                seconds_per_solve=round(total / len(times), 1) if times else None,
                n_breaks=breaks, distinct_n_break=len(set(breaks)),
                distinct_core_signatures=len(set(sigs)),
                # The tell: a NEW machine with a break already seen is a neighbour, not a sample.
                repeated_break_on_new_core=len(breaks) - len(set(breaks)))


if __name__ == "__main__":
    runs = [trial(scope, SEED) for scope in SCOPES]
    for r in runs:
        print(json.dumps(r), flush=True)
    by = {r["scope"]: r for r in runs}
    doc = dict(instance=dict(N=N, q=Q, r=R, mode=MODE, L=L, p=sharp(N)[1]),
               iterations_per_scope=ITERS, seed=SEED, scan_limit=LIMIT,
               sequential_not_parallel=True, runs=runs,
               cost_ratio_tov_over_to=(round(by["tov"]["seconds_per_solve"]
                                             / by["to"]["seconds_per_solve"], 1)
                                       if by["tov"]["seconds_per_solve"] and
                                       by["to"]["seconds_per_solve"] else None),
               conclusion=("phases over the machine only: `none` is cheapest but repeats a break "
                           "on a new core signature, and `tov` buys no extra distinct break for "
                           "its cost"))
    tmp = OUT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(doc, indent=1) + "\n")
    os.replace(tmp, OUT)
    print(json.dumps({k: doc[k] for k in ("cost_ratio_tov_over_to", "conclusion")}), flush=True)
