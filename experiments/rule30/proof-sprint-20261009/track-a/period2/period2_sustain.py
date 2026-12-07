"""Exact two-sided sustain time of the alternating centre column, T_01(W, f), by SAT.

Question (fixed before the run, 2026-10-09). For the period-two word 01 at phase f (f = 0: x_0(0) = 0; f = 1:
x_0(0) = 1) and half-width W, T_01(W, f) is the largest T such that some Rule 30 row supported in [-W, W]
has x_0(t) = (t + f) mod 2 for every t in [0, T]. The overhang K(W, f) = T_01(W, f) - W is the number of steps
the alternating column survives after the zero exterior first reaches the centre (T_01 >= W always, by the
unique left completion). K(W) = max over the two phases. A bound K(W) <= D for every W would exclude the
alternating tail from every finite configuration at every onset; the computation can only measure K to a
width, so its readings are:
  * K flat across the whole range: evidence for a uniform D and for a finite proof shape around the delay;
  * K rising with W (the period-four words rise about one step per ten widths to width 130,
    ../../../finite-row-sustain/RESULTS.md section 3): evidence against a uniform D at this bridge.
Nothing here says anything about whether T_01(W) is finite at widths not computed.

Encoder: the gated `Sustain`/`solve_T` of ../../../finite-row-sustain/sustain_sat.py (CNF generated from the
rule's truth table, one variable per space-time cell, centre constraints as assumptions, CaDiCaL 1.5.3). The
word 01 was in that file's brute-force gate at W <= 3 for both phases (56 agreements, 2026-10-01). This driver
re-runs the brute force for 01 at W <= 4, both phases, before any width, and the enumeration of the right
halves (extremal_rows.py, word 01) is the independent check at W <= 30.

Search per width: T_lo = W is known SAT; ascend by one step; the first UNSAT is exact. Widths run in
parallel as independent jobs. State: logs/period2_sustain_state.json; log: logs/period2_sustain.log.
"""
from __future__ import annotations
import argparse, json, os, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
FRS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "finite-row-sustain"))
sys.path.insert(0, FRS)
from sustain_sat import solve_T, brute_T  # noqa: E402

LOGS = os.path.join(HERE, "logs")
WORD = "01"


def worker(job):
    phase, W, T_lo, T_cap, budget_s = job
    return solve_T(30, WORD, phase, W, T_lo, T_cap, time.time() + budget_s)


def gate(say):
    for phase in (0, 1):
        for W in range(0, 5):
            bt, brow = brute_T(30, WORD, phase, W, 80)
            st = solve_T(30, WORD, phase, W, W, W + 80, time.time() + 600)
            if st["T"] != bt or st["status"] != "exact":
                raise SystemExit(f"GATE FAIL 01 f{phase} W={W}: brute {bt} sat {st}")
            say(f"gate 01 f{phase} W={W}: brute T={bt} sat T={st['T']} ok")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--widths", default="130,100,80,60,40,20,18,16,14,12,10,8,6")
    ap.add_argument("--phases", default="0,1")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--per-run-hours", type=float, default=3.0)
    ap.add_argument("--Kcap", type=int, default=300, help="T_cap = W + Kcap")
    ap.add_argument("--skip-gates", action="store_true")
    ap.add_argument("--state", default=os.path.join(LOGS, "period2_sustain_state.json"))
    ap.add_argument("--log", default=os.path.join(LOGS, "period2_sustain.log"))
    args = ap.parse_args()
    os.makedirs(LOGS, exist_ok=True)
    log = open(args.log, "a")

    def say(msg):
        line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
        print(line, flush=True); log.write(line + "\n"); log.flush()

    state = dict(date=time.strftime("%Y-%m-%d"), args=vars(args), results=[])
    if os.path.exists(args.state):
        state = json.load(open(args.state))
        say(f"resuming from {args.state} with {len(state['results'])} results")
    if not args.skip_gates and not state.get("gates_ok"):
        gate(say)
        state["gates_ok"] = True
        json.dump(state, open(args.state, "w"), indent=1)
    done = {(r["phase"], r["W"]) for r in state["results"] if r["status"] == "exact"}
    jobs = []
    for W in [int(w) for w in args.widths.split(",")]:
        for phase in [int(f) for f in args.phases.split(",")]:
            if (phase, W) not in done:
                jobs.append((phase, W, W, W + args.Kcap, args.per_run_hours * 3600))
    say(f"{len(jobs)} jobs, {args.workers} workers")
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(worker, j): j for j in jobs}
        for fut in as_completed(futs):
            j = futs[fut]
            try:
                res = fut.result()
            except Exception as e:  # noqa: BLE001
                say(f"ERROR phase {j[0]} W={j[1]}: {e!r}")
                continue
            state["results"].append(res)
            json.dump(state, open(args.state, "w"), indent=1)
            say(f"01 f{res['phase']} W={res['W']} T={res['T']} K={res['T'] - res['W']} {res['status']} "
                f"{res['seconds']}s vars {res['vars']} clauses {res['clauses']} witness {res['witness']}")
    say("finished")


if __name__ == "__main__":
    main()
