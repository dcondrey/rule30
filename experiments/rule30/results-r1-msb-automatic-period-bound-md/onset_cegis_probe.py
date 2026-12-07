"""How far past its window the whole N=6 onset family breaks, not just the three witnesses.

PRE-REGISTERED before running. `onset_witness_break.py` measured `n_break` for the three
N=6 q=3 L=14 onset SAT records and found 168,457 / 5,345 / 19,908, which retired the
"rerun at L=15" lever through its P2. Three points are a sample of size three drawn by one
solver run, and the question that matters for the window approach is what the DISTRIBUTION
looks like over the family those three came from. This walks that family: solve, read the
machine, classify the mask, measure `n_break`, block the machine's whole relabelling orbit,
re-solve.

The deliverable is the distribution, not a verdict on the N=6 onset case. A capped run here
is NOT an exclusion and is not written as one: `r30-loc-class-search-unknown` already ran
this architecture in this repo to 188,474 candidates, 730,820 path cuts and 914,165 clauses
across three caps and reached UNKNOWN every time, and its scope line reads "no conclusion
follows from a resource cap". A blocking clause adds no window, so every model returned
inside L=14 still breaks outside L=14; the only thing that changes is which machine.

WHAT IS BLOCKED, AND WHY THAT IS SOUND. The mask u(m) is o[state reached from 0 on the bits
of m], so it reads t[s][.] and o[s] only for s in the set R reachable from state 0, and R is
closed under transitions. Two assignments agreeing on R therefore have the same mask. The
blocking clause is the negation of that certified implication cube -- the selected transition
literals of states in R plus the signed output literals of those states, at most 3N literals
-- and NOT of the full assignment, so one clause kills every completion of the states nobody
can reach. A relabelling pi of the states fixing 0 carries R to the reachable core of the
relabelled machine and preserves the mask exactly, so the permuted cube is blocked too: all
(N-1)!=120 of them, deduplicated. Without the orbit the loop enumerates the 120 names of one
machine and the distribution is a distribution over names. All three claims are asserted at
run time, not argued here only: core closure, mask invariance under re-deciding every state
outside R, and mask invariance under a random relabelling.

REGISTERED PREDICTIONS. Each names its threshold and what it does to a lever.

  Q1  WITNESS. No iteration returns mask_eventually_periodic=true. If one does, the loop
      stops there, the machine is the headline, and the N=6 onset case stops being
      "inconclusive by artifact" -- that is a genuine in-window witness and every
      distribution claim below is withdrawn as beside the point.

  Q2  FLOOR. Every spurious core has n_break > last_fully_constrained_n, which is
      top-P-1 = 4,981 at r=0 and 4,980 at r=1,2. This is the amended P1 of
      onset_witness_break.py, restated as a check on THIS probe: periodicity binds only
      where both n and n+480 carry a constraint, so a single n_break at or below that
      threshold is a defect in this file's own re-derivation of the mask, not a witness,
      and the run is void rather than reported.

  Q3  TERMINATION. The loop reaches its cap (100 iterations or 2,700 s) without UNSAT.
      FIRES if UNSAT is reached. UNSAT at r=0 would be a real window-wise exclusion of the
      N=6 onset case, the first thing here that would be, and the cap is then raised inside
      the session's solver budget rather than the result reported at the cap.

  Q4  THE LEVER, decided on the median L_needed over the spurious cores at r=0.
      L_needed = bitlength(3(n_break+480)+r), the smallest L whose window reaches the break.
        KILL, windowed onset exclusion is retired permanently: median L_needed >= 17,
          equivalently median n_break >= 21,366 at r=0. Each unit of L doubles the 2^L*N
          state variables, so 17 is >= 8x the state variables of an L=14 run that already
          cost 12.3 h in period mode at this N, the family is not a fixed finite set since
          blocking one member returns another, and no reachable L excludes the half of it
          above the median.
        REVIVE, the bounded L-bump lever is worth its compute: median L_needed <= 15 AND
          max L_needed over the whole run <= 16, equivalently median n_break <= 10,442 and
          max n_break <= 21,365 at r=0. One bump to L=16 then excludes the whole sample.
        NEITHER: median 16, or median <= 15 with max >= 17. Reported as a measurement with
          no verdict on the lever. Registering the indeterminate band in advance is the
          point; it is what stops the run narrating whichever way the numbers fall.

  Q5  TREADMILL. At least 25% of spurious cores at r=0 have gap = n_break - top <= 2P = 960,
      equivalently n_break <= 6,422. This extends P3 of onset_witness_break.py, which split
      2-1 on three points, to the family. If it holds the solver is placing the break just
      past the window wherever it is allowed to, and any L bump buys one window and meets the
      next break, independently of Q4.

  Q6  DIVERSITY, and it can void the run. Two internal checks on whether this is a sample of
      the family or a walk around one machine.
      (a) No spurious core repeats: every iteration's BFS-canonical core signature is new.
          A repeat means the orbit emission is broken and the run is void.
      (b) Median pairwise core distance >= 4 of 18, where the distance between two cores is
          the number of the 12 transition targets and 6 outputs on which they differ,
          minimized over all 120 relabellings. Cadical keeps learned clauses and saved
          phases across an incremental solve, so it can return neighbours of the last model
          forever; phases are randomized per iteration from the logged seed to fight that.
          If (b) fires LOW the sample is a neighbourhood, and the n_break distribution is
          WITHDRAWN as unrepresentative rather than reported as a kill. Q4 and Q5 are then
          void whichever way they fell.

  Q7  UNRESOLVED BREAKS, registered before the data so the headline number is not a post hoc
      choice. A spurious core whose mask does not break 480-periodicity below the scan limit
      of 2^21 has n_break None. min/median/max are taken over the RESOLVED breaks only and
      the unresolved count is reported in the same line. Registered expectation: zero
      unresolved. If unresolved exceeds 10% of spurious cores, Q4 and Q5 are reported as
      lower bounds on L_needed and upper bounds on the treadmill share, not as verdicts.

WHAT IS CHECKED AGAINST SOMETHING THIS FILE DID NOT WRITE.
  * The encoder split. `sat_mask_search.encode` was lifted out of `solve` for this probe;
    its variable allocation is positional, so a reordered `new()` would be silent. The
    committed (vars, clauses) of two logged runs are asserted before anything else:
    sat-mask-results.log line 1 (N=3 p=6 period L=11, 6183/22527) and sat-controls.log
    line 8 (N=6 p=32 period L=14, 98446/654828).
  * The mask evaluator. `mask_array` walks the binary tree level by level in numpy because a
    census.value scan to 2^21 costs a minute per iteration. It is replayed against the three
    committed breaks of onset-witness-break.json, which no code here wrote, and must
    reproduce n_break, window_top, last_fully_constrained_n, gap and L_needed exactly.
  * The first iteration additionally re-derives its own break through
    `onset_witness_break.row`, the census.value path, and asserts field-for-field agreement.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import os
import random
import statistics
import sys
import time
from pathlib import Path

import numpy as np
from pysat.solvers import Cadical153

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from census import value as msb_value  # noqa: E402
from onset_witness_break import row as witness_row  # noqa: E402
from sat_mask_search import encode, sharp, verify  # noqa: E402

JSONL = HERE / "onset-cegis-probe.jsonl"
SUMMARY = HERE / "onset-cegis-probe.json"
FIXTURE = HERE / "onset-witness-break.json"
RESULTS_LOG = HERE / "sat-mask-results.log"
SCAN = 1 << 21

ENCODER_FIXTURES = ((("sat-mask-results.log", 1), (3, 3, 0, 6, "period", 11), (6183, 22527)),
                    (("sat-controls.log", 8), (6, 3, 0, 32, "period", 14), (98446, 654828)))


def check_encoder():
    """The split must not have moved a single variable or clause."""
    for (log, line), args, want in ENCODER_FIXTURES:
        clauses, _, _, _, nvars = encode(*args)
        if (nvars, len(clauses)) != want:
            raise SystemExit(f"encode{args} gives {(nvars, len(clauses))}, but {log} line {line} "
                             f"recorded {want}. The encoder split moved the allocation.")
    return [f"{log}:{line}" for (log, line), _, _ in ENCODER_FIXTURES]


def mask_array(delta, output, size):
    """u(m) for every m < size, one numpy level of the binary tree per step.

    state(0)=0 and state(m)=delta[state(m>>1)][m&1], which is the recurrence the encoder
    pins on its `x` variables inside the window, evaluated here past it.
    """
    d = np.asarray(delta, dtype=np.int32)
    states = np.zeros(size, dtype=np.int32)
    lo = 1
    while lo < size:
        hi = min(size, lo * 2)
        m = np.arange(lo, hi, dtype=np.int64)
        states[lo:hi] = d[states[m >> 1], m & 1]
        lo = hi
    return np.asarray(output, dtype=np.int8)[states]


def measure(delta, output, N, q, r, P, L, limit):
    """Window geometry and the first break of P-periodicity at or above n0, numpy path.

    Field names and definitions are onset_witness_break.row's, so the two are comparable
    term by term; `top` and `last_fully_constrained_n` repeat its expressions exactly.
    """
    n0 = 2 ** N
    top = max(n for n in range(n0, ((1 << L) - r + q - 1) // q) if q * n + r < (1 << L)) + 1
    size = q * (limit - 1 + P) + r + 1
    u = mask_array(delta, output, size)
    a = u[q * n0 + r: q * limit + r: q]
    b = u[q * (n0 + P) + r: q * (limit + P) + r: q]
    assert len(a) == len(b) == limit - n0, "stride slices disagree on length"
    hit = np.nonzero(a != b)[0]
    n_break = int(hit[0]) + n0 if hit.size else None
    out = dict(N=N, q=q, r=r, L=L, P=P, n0=n0, window_top=top,
               last_fully_constrained_n=top - P - 1, scan_limit=limit, n_break=n_break)
    if n_break is None:
        out.update(gap=None, L_needed=None, break_inside_constrained_pairs=None,
                   note="no break below scan limit")
        return out
    out.update(break_inside_constrained_pairs=n_break <= top - P - 1,
               gap=n_break - top, L_needed=(q * (n_break + P) + r).bit_length())
    out["kills_at_L15"] = out["L_needed"] <= 15
    return out


def replay_fixture():
    """Ground truth this file did not write: the three committed N=6 onset breaks."""
    want_all = json.loads(FIXTURE.read_text())
    logged = {}
    for line in RESULTS_LOG.read_text().splitlines():
        rec = json.loads(line)
        if rec.get("sat") and rec.get("mode") == "onset":
            logged[(rec["N"], rec["q"], rec["r"], rec["L"])] = rec
    checked = []
    for want in want_all:
        rec = logged[(want["N"], want["q"], want["r"], want["L"])]
        got = measure(tuple(tuple(x) for x in rec["delta"]), tuple(rec["output"]),
                      want["N"], want["q"], want["r"], want["P"], want["L"],
                      limit=want["n_break"] + 1)
        for field in ("window_top", "last_fully_constrained_n", "n_break", "gap", "L_needed"):
            if got[field] != want[field]:
                raise SystemExit(f"mask_array disagrees with onset-witness-break.json on "
                                 f"{field} at r={want['r']}: {got[field]} vs {want[field]}")
        checked.append(dict(r=want["r"], n_break=want["n_break"]))
    return checked


def reachable_core(delta):
    seen, stack = {0}, [0]
    while stack:
        s = stack.pop()
        for d in (0, 1):
            if delta[s][d] not in seen:
                seen.add(delta[s][d])
                stack.append(delta[s][d])
    return frozenset(seen)


def relabel(delta, output, perm):
    """The machine with state s renamed perm[s]; perm must fix 0."""
    n = len(perm)
    d2, o2 = [None] * n, [0] * n
    for s in range(n):
        d2[perm[s]] = (perm[delta[s][0]], perm[delta[s][1]])
        o2[perm[s]] = output[s]
    return tuple(d2), tuple(o2)


def signature(delta, output):
    """BFS-canonical form of the reachable core: equal iff equal up to a relabelling."""
    order, seen = [0], {0: 0}
    for s in order:
        for d in (0, 1):
            nxt = delta[s][d]
            if nxt not in seen:
                seen[nxt] = len(order)
                order.append(nxt)
    return (tuple((seen[delta[s][0]], seen[delta[s][1]]) for s in order),
            tuple(output[s] for s in order))


def core_distance(a, b, perms):
    """Transition targets and outputs differing, minimized over relabellings fixing 0."""
    da, oa = a
    best = None
    for perm in perms:
        db, ob = relabel(*b, perm)
        d = sum(da[s][x] != db[s][x] for s in range(len(da)) for x in (0, 1))
        d += sum(oa[s] != ob[s] for s in range(len(oa)))
        best = d if best is None else min(best, d)
    return best


def assert_soundness(delta, output, R, N, rng, samples):
    """The three claims the blocking scheme rests on, checked rather than argued."""
    for s in R:
        for d in (0, 1):
            assert delta[s][d] in R, "reachable core is not closed under transitions"
    d2, o2 = [list(row) for row in delta], list(output)
    for s in range(N):
        if s in R:
            continue
        d2[s] = [rng.randrange(N), rng.randrange(N)]
        o2[s] = rng.randrange(2)
    d2, o2 = tuple(tuple(row) for row in d2), tuple(o2)
    pi = (0,) + tuple(rng.sample(range(1, N), N - 1))
    d3, o3 = relabel(delta, output, pi)
    for m in samples:
        base = msb_value(delta, output, m)
        assert msb_value(d2, o2, m) == base, "mask moved when a state outside the core was re-decided"
        assert msb_value(d3, o3, m) == base, "mask moved under a relabelling fixing state 0"


def orbit_blocks(delta, output, R, t, o, N, model, nvars):
    """One blocking clause per distinct relabelling of the certified reachable core."""
    cube = [t[s][d][delta[s][d]] for s in sorted(R) for d in (0, 1)]
    cube += [o[s] if output[s] else -o[s] for s in sorted(R)]
    assert all((lit > 0) == (abs(lit) in model) for lit in cube), \
        "the cube being blocked is not satisfied by the model it was read from"
    seen, clauses = set(), []
    for perm in itertools.permutations(range(1, N)):
        pi = (0,) + perm
        d2, o2 = relabel(delta, output, pi)
        core2 = sorted(pi[s] for s in R)
        cube2 = [t[s][d][d2[s][d]] for s in core2 for d in (0, 1)]
        cube2 += [o[s] if o2[s] else -o[s] for s in core2]
        clause = tuple(sorted(-lit for lit in cube2))
        if clause not in seen:
            seen.add(clause)
            clauses.append(list(clause))
    assert all(abs(lit) <= nvars for clause in clauses for lit in clause), \
        "a blocking clause introduced a variable the encoding does not have"
    return clauses


def write_atomic(path, text):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text)
    os.replace(tmp, path)


def run(N, q, r, mode, L, max_iters, max_seconds, limit, seed, budget):
    H, P = sharp(N)
    n0 = 2 ** N
    fixtures = check_encoder()
    replayed = replay_fixture()
    # The clock starts after setup, which builds the 654,828-clause N=6 L=14 fixture twice.
    started = time.time()
    clauses, t, o, v, nvars = encode(N, q, r, P, mode, L)
    # PERF: phases over the machine only, never the 480 free period variables. The comparison is
    # measured by onset_phase_cost.py and lives in onset-phase-cost.json; no figure is quoted here,
    # because a number copied into a comment is a number nobody re-measures. Cost is not what
    # decides it: the cheapest scope is no randomization at all, and that one returns a fresh core
    # signature carrying a break it has already produced, which is the neighbourhood Q6b exists to
    # catch.
    phase_pool = [lit for row in t for opts in row for lit in opts] + list(o)
    rng = random.Random(seed)
    perms = [(0,) + p for p in itertools.permutations(range(1, N))]
    samples = [1] + [rng.randrange(1, 1 << (L + 4)) for _ in range(200)]
    solver = Cadical153(bootstrap_with=clauses)
    tag = f"N{N}-q{q}-r{r}-{mode}-L{L}"
    rows, signatures, cores, added, status, witness = [], {}, [], 0, None, None
    solve_seconds, prior_conflicts = 0.0, 0
    with JSONL.open("a") as stream:
        for it in range(1, max_iters + 1):
            if time.time() - started >= max_seconds:
                status = "cap_seconds"
                break
            solver.set_phases([lit if rng.random() < 0.5 else -lit for lit in phase_pool])
            # IMPORTANT: a conflict budget, not a timer. Cadical153 raises NotImplementedError from
            # interrupt() and clear_interrupt() in this pysat build, so the wall-clock cap above can
            # only be read between iterations and one unbounded solve could outlast the whole run;
            # the logged N=6 L=14 period-mode solves reached 44,429 s. solve_limited returns None on
            # exhaustion, which `if not ok` would read as UNSAT and report as a real exclusion, so
            # the three outcomes are separated before anything else looks at the result.
            solver.conf_budget(budget)
            t0 = time.time()
            ok = solver.solve_limited()
            dt = time.time() - t0
            solve_seconds += dt
            conflicts = solver.accum_stats()["conflicts"]
            iter_conflicts, prior_conflicts = conflicts - prior_conflicts, conflicts
            if ok is None:
                status = "cap_solver_budget"
                break
            if not ok:
                status = "unsat"
                break
            model = {abs(l) for l in solver.get_model() if l > 0}
            delta = tuple(tuple(next(a for a in range(N) if t[s][d][a] in model)
                                for d in range(2)) for s in range(N))
            output = tuple(int(o[s] in model) for s in range(N))
            ver = verify(delta, output, q, r)
            R = reachable_core(delta)
            assert_soundness(delta, output, R, N, rng, samples)
            row = dict(run=tag, iteration=it, seed=seed, N=N, q=q, r=r, p=P, mode=mode, L=L,
                       solve_seconds=round(dt, 2), conflicts=iter_conflicts,
                       delta=delta, output=output, core=sorted(R), core_size=len(R), **ver)
            if ver["mask_eventually_periodic"]:
                status = "witness"
                witness = row
                row["headline"] = "IN-WINDOW WITNESS: mask is exactly eventually periodic"
                stream.write(json.dumps(row) + "\n")
                stream.flush()
                rows.append(row)
                break
            row.update(measure(delta, output, N, q, r, P, L, limit))
            if it == 1:
                row["crosscheck"] = crosscheck(row, limit)
            sig = signature(delta, output)
            row["signature_repeat_of"] = signatures.get(sig)
            signatures.setdefault(sig, it)
            cores.append((delta, output))
            blocks = orbit_blocks(delta, output, R, t, o, N, model, nvars)
            for clause in blocks:
                solver.add_clause(clause)
            added += len(blocks)
            row.update(blocking_clauses=len(blocks), cumulative_blocking_clauses=added,
                       cumulative_clauses=len(clauses) + added)
            stream.write(json.dumps(row) + "\n")
            stream.flush()
            rows.append(row)
        else:
            status = "cap_iterations"
    solver.delete()
    summary = summarize(tag, rows, status, witness, dict(
        N=N, q=q, r=r, p=P, mode=mode, L=L, seed=seed, scan_limit=limit,
        max_iterations=max_iters, max_seconds=max_seconds, conflict_budget=budget,
        conflicts=prior_conflicts, H=H, n0=n0,
        base_vars=nvars, base_clauses=len(clauses), blocking_clauses=added,
        final_clauses=len(clauses) + added,
        encoder_fixtures_checked=fixtures, fixture_breaks_replayed=replayed,
        wall_seconds=round(time.time() - started, 1), solve_seconds=round(solve_seconds, 1)),
        perms)
    merge_summary(summary)
    return summary


def crosscheck(row, limit):
    """Re-derive iteration 1's break through census.value, the path mask_array replaces."""
    rec = dict(N=row["N"], q=row["q"], r=row["r"], L=row["L"], p=row["p"],
               delta=row["delta"], output=row["output"])
    bound = min(limit, row["n_break"] + 1 if row["n_break"] is not None else row["n0"] + 5000)
    got = witness_row(rec, bound)
    fields = ("window_top", "last_fully_constrained_n", "n_break", "gap", "L_needed")
    for field in fields:
        if field in got and got[field] != row.get(field):
            raise SystemExit(f"iteration 1: onset_witness_break.row disagrees on {field}: "
                             f"{got[field]} vs {row.get(field)}")
    return dict(via="onset_witness_break.row", scanned_to=bound,
                agreed_on=[f for f in fields if f in got])


def verdicts(spurious, resolved, distances, repeats, status):
    """Q1 to Q7, each as the registered threshold plus what the run did to it."""
    n = len(spurious)
    med_l = statistics.median(x["L_needed"] for x in resolved) if resolved else None
    max_l = max((x["L_needed"] for x in resolved), default=None)
    treadmill = [x for x in resolved if x["gap"] <= 960]
    share = len(treadmill) / len(resolved) if resolved else None
    med_d = statistics.median(distances) if distances else None
    unresolved = n - len(resolved)
    # Q6b's distance is registered over the whole machine, the 12 transition targets and 6 outputs.
    # States outside the reachable core are unconstrained by the blocking clause and vary freely, so
    # on a model with core_size < N part of that distance is noise and the floor is easier to clear.
    # It can only fail to fire, never fire falsely, so the threshold stands as registered and the
    # verdict discloses how much of the sample it applies to rather than being rewritten.
    partial = sum(1 for x in spurious if x["core_size"] < x["N"])
    partial = (f"; NOTE {partial} of {n} models have core_size < N, where part of this distance is "
               "unconstrained states rather than core difference") if partial else ""
    if med_l is None:
        q4 = "VOID: no resolved break"
    elif med_l >= 17:
        # Unresolved cores can only raise the true median, so KILL survives them.
        q4 = f"KILL: median L_needed {med_l} >= 17, windowed onset exclusion is retired"
    elif unresolved:
        # REVIVE is registered on the max over the WHOLE run. A core with no break below the scan
        # limit has L_needed at least 23, so max_l over the resolved ones is not that maximum.
        q4 = (f"NEITHER: median L_needed {med_l} over resolved breaks, but {unresolved} core(s) "
              f"have no break below the scan limit, so the registered max over the whole run is "
              f"unbounded and REVIVE cannot be declared")
    elif med_l <= 15 and max_l is not None and max_l <= 16:
        q4 = f"REVIVE: median L_needed {med_l} <= 15 and max {max_l} <= 16"
    else:
        q4 = f"NEITHER: median L_needed {med_l}, max {max_l}, inside the registered band"
    return {
        "Q1_witness": "FIRED: in-window witness found" if status == "witness"
                      else "held: no mask was exactly eventually periodic",
        "Q2_floor": ("FIRED, RUN VOID: a break at or below last_fully_constrained_n"
                     if any(x["break_inside_constrained_pairs"] for x in resolved)
                     else f"held: all {len(resolved)} resolved breaks sit above the last "
                          "fully constrained index"),
        "Q3_termination": ("FIRED: UNSAT reached, a real window-wise exclusion"
                           if status == "unsat" else
                           f"held: stopped at {status}, no UNSAT, so nothing here excludes anything"),
        "Q4_lever": q4,
        "Q5_treadmill": (None if share is None else
                         (f"held: {len(treadmill)}/{len(resolved)} = {share:.2f} of resolved "
                          f"breaks have gap <= 960" if share >= 0.25 else
                          f"FIRED: only {len(treadmill)}/{len(resolved)} = {share:.2f} have "
                          "gap <= 960, the family does not cluster at the window edge")),
        "Q6a_no_repeat": ("FIRED, RUN VOID: a core signature repeated" if repeats
                          else f"held: {n} cores, no signature repeated under relabelling"),
        "Q6b_diversity": (None if med_d is None else
                          (f"held: median pairwise core distance {med_d} >= 4 of 18" if med_d >= 4
                           else f"FIRED, DISTRIBUTION WITHDRAWN: median pairwise core distance "
                                f"{med_d} < 4 of 18, the sample is a neighbourhood") + partial),
        "Q7_unresolved": (f"held: {unresolved} of {n} spurious cores have no break below the "
                          "scan limit" if unresolved == 0 else
                          f"{unresolved} of {n} unresolved"
                          + (", Q4 and Q5 are bounds not verdicts" if n and unresolved > 0.1 * n
                             else ", under the 10% band")),
    }


def summarize(tag, rows, status, witness, meta, perms):
    spurious = [r for r in rows if not r.get("mask_eventually_periodic")
                and r.get("n_break", "missing") != "missing"]
    resolved = [r for r in spurious if r["n_break"] is not None]
    breaks = sorted(r["n_break"] for r in resolved)
    cores = [(r["delta"], r["output"]) for r in spurious]
    distances = [core_distance(cores[i], cores[j], perms)
                 for i in range(len(cores)) for j in range(i + 1, len(cores))]
    repeats = [r["iteration"] for r in spurious if r.get("signature_repeat_of") is not None]
    distinct = len({signature(r["delta"], r["output"]) for r in spurious})
    stats = None
    if breaks:
        stats = dict(min=breaks[0], median=int(statistics.median(breaks)), max=breaks[-1],
                     mean=round(statistics.fmean(breaks), 1))
    return dict(run=tag, status=status, iterations=len(rows), spurious_cores=len(spurious),
                distinct_spurious_cores=distinct, unresolved_breaks=len(spurious) - len(resolved),
                n_break=stats,
                L_needed=(dict(median=statistics.median(r["L_needed"] for r in resolved),
                               max=max(r["L_needed"] for r in resolved),
                               min=min(r["L_needed"] for r in resolved)) if resolved else None),
                gap=(dict(median=statistics.median(r["gap"] for r in resolved),
                          max=max(r["gap"] for r in resolved),
                          min=min(r["gap"] for r in resolved)) if resolved else None),
                core_distance=(dict(median=statistics.median(distances), min=min(distances),
                                    max=max(distances)) if distances else None),
                signature_repeats=repeats, witness=witness,
                predictions=verdicts(spurious, resolved, distances, repeats, status), **meta)


def merge_summary(summary):
    """One object for the whole probe, this run's entry replacing any earlier one."""
    doc = json.loads(SUMMARY.read_text()) if SUMMARY.exists() else {"runs": []}
    doc["runs"] = [r for r in doc["runs"] if r["run"] != summary["run"]] + [summary]
    doc["runs"].sort(key=lambda r: r["run"])
    doc["jsonl_sha256"] = hashlib.sha256(JSONL.read_bytes()).hexdigest() if JSONL.exists() else None
    write_atomic(SUMMARY, json.dumps(doc, indent=1) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--N", type=int, default=6)
    ap.add_argument("--q", type=int, default=3)
    ap.add_argument("--r", type=int, required=True)
    ap.add_argument("--mode", default="onset")
    ap.add_argument("--L", type=int, default=14)
    ap.add_argument("--max-iters", type=int, default=100)
    ap.add_argument("--max-seconds", type=float, default=2700)
    ap.add_argument("--limit", type=int, default=SCAN)
    ap.add_argument("--seed", type=int, default=30)
    # About 930 s of one solve at the 2,150 conflicts/s measured on the N=6 r=0 onset instance
    # (a full first solve is 21,577 conflicts in 10.0 s), so a normal solve never reaches it and
    # one pathological solve cannot outlast the wall-clock cap it is invisible to.
    ap.add_argument("--conf-budget", type=int, default=2_000_000)
    a = ap.parse_args()
    out = run(a.N, a.q, a.r, a.mode, a.L, a.max_iters, a.max_seconds, a.limit, a.seed,
              a.conf_budget)
    print(json.dumps({k: out[k] for k in
                      ("run", "status", "iterations", "spurious_cores", "distinct_spurious_cores",
                       "unresolved_breaks", "n_break", "L_needed", "gap", "core_distance",
                       "predictions", "wall_seconds", "solve_seconds")}, indent=1), flush=True)
