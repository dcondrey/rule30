"""Exact two-sided sustain time T_c(W) of a periodic centre column over finite rows.

Question (pre-registered 2026-10-01, before any run). For a periodic word c of period p,
a phase f, and a half-width W, let T_c(W, f) be the largest T such that some row supported
in [-W, W] (zero outside, so a finite row) has centre column x_0(t) = c[(t + f) mod p]
for every t in [0, T]. T_c(W) = max over phases. The per-word exclusion of
driven-halfline-settling/RESULTS.md section 2 ("no nonzero finite Rule 30 row has c as its
eventual centre column") is equivalent to T_c(W) < infinity for every W, because an
eventual centre column c from time t0 on a seed of half-width W0 is a row of half-width
W0 + t0 holding c from time 0. So T_c(W) is the exact finite-W truth of the exclusion,
and its growth in W is the object a finiteness-based proof has to control. Nothing in the
catalog measures it: r30-family-period-census-w13 records existence of eventual
periodicity (none through width 13), not how long a finite row can sustain c, and the
half-line onsets of sections 10 and 14 measure the right half alone, with the left part
free, which is exactly the half that the proved left-half-plane theorem says cannot stay
periodic.

Method. CNF, generated from the rule's eight-row truth table (never hand-written). One
variable per cell (t, x) with |x| <= W + t; cells outside that support are the constant 0
and are folded into the clauses. The centre constraints are assumptions, so one
incremental solver per (word, phase, W) answers every T by adding layers lazily: SAT at T
means a witness row exists, UNSAT at T means T_c(W, f) < T, and the answer is monotone in
T because a row sustaining c to T sustains it to every smaller T. The model at the last
SAT depth is the extremal witness row and is saved.

Outcomes that are pre-registered as readings, not results:
  * T_c(W) - W bounded across W: the zero exterior kills c within a fixed delay once it
    reaches the centre; a finite argument around that delay is the proof shape.
  * T_c(W) linear with slope above one: a structure near the centre outlives the
    exterior; the witnesses say what it is.
  * witnesses nested across W: an infinite row sustains c and the proof must be about the
    truncation error reaching the centre.
  * T_c(W) hits the solver's time budget at some W without an UNSAT: no reading; the row
    is recorded as "budget", never as unbounded.

Gates, run before any word (the run aborts if one fails):
  * brute force: for W <= 3 every row supported in [-W, W] is simulated exactly on
    integers and the true T_c(W, f) compared with the solver's, for Rule 30 and Rule 90,
    for every phase of 0001, 0011, 0111 and the period-two word 01;
  * mutation: the Rule 90 clauses against the Rule 30 brute force must disagree somewhere
    in the same table, so agreement is not vacuous;
  * unboundedness control: Rule 60 with word 01 (the row 11 has a period-two centre
    forever under Rule 60, r30-family-period-census-w13) must stay SAT through the
    largest T asked at W = 1;
  * wrong-phase control: at 0111, W = 2, the SAT answer with the phase shifted by one must
    differ from the brute force for that phase only if the brute force differs too (the
    encoder follows the phase it is given).

Search. Per width the run first searched upward by doubling and then bisected; from
2026-10-01 15:47 (widths above about 93) it ascends by one step from the previous width's
T, which costs one UNSAT proof per width instead of several. Both searches are exact.

Outputs: generated/sustain_state.json after every (word, phase, W) result and
generated/sustain.log live. No prose here; RESULTS.md is written after the run.
"""
from __future__ import annotations
import argparse, json, os, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed

from pysat.solvers import Cadical153

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.join(HERE, "generated")
WORDS = {"0001": 4, "0011": 4, "0111": 4}


def truth_table(rule: int):
    """(l, c, r) -> next bit, from the Wolfram number: bit index l<<2 | c<<1 | r."""
    return {(l, c, r): (rule >> ((l << 2) | (c << 1) | r)) & 1
            for l in (0, 1) for c in (0, 1) for r in (0, 1)}


# ----------------------------------------------------------------------------- brute force
def simulate_centre(rule: int, row_bits: int, W: int, T: int):
    """Centre column of the finite row whose bit i (0 <= i <= 2W) is cell x = i - W,
    simulated exactly on Python integers with the rule applied as bit masks per
    neighbourhood; the support grows one cell per side per step."""
    tt = truth_table(rule)
    s = row_bits << 1          # cell x sits at bit x + off
    off = W + 1
    span = 2 * W + 3           # bits 0..span-1 cover the support plus one zero per side
    out = []
    for t in range(T + 1):
        out.append((s >> off) & 1)
        mask = (1 << span) - 1
        L, R = (s << 1) & mask, (s >> 1) & mask
        n = 0
        for (a, b, d), v in tt.items():
            if not v:
                continue
            term = (L if a else ~L) & (s if b else ~s) & (R if d else ~R) & mask
            n |= term
        s = n << 1
        off += 1
        span += 2
    return out


def brute_T(rule: int, word: str, phase: int, W: int, Tcap: int):
    """Exact T_c(W, phase) over every row supported in [-W, W], capped at Tcap."""
    p = len(word)
    target = [int(word[(t + phase) % p]) for t in range(Tcap + 1)]
    best, best_row = -1, None
    for row in range(1 << (2 * W + 1)):
        col = simulate_centre(rule, row, W, Tcap)
        k = 0
        while k <= Tcap and col[k] == target[k]:
            k += 1
        if k - 1 > best:
            best, best_row = k - 1, row
    return best, best_row


# ----------------------------------------------------------------------------- encoder
class Sustain:
    """Incremental CNF for rows supported in [-W, W] under `rule`, layers added lazily."""

    def __init__(self, rule: int, W: int, solver=Cadical153):
        self.rule, self.W = rule, W
        self.tt = truth_table(rule)
        self.var = {}  # (t, x) -> variable
        self.n = 0
        self.layers = 0  # number of time steps whose update clauses exist (rows 0..layers)
        self.s = solver()
        for x in range(-W, W + 1):
            self.var[(0, x)] = self._new()

    def _new(self):
        self.n += 1
        return self.n

    def lit(self, t, x):
        """Variable for cell (t, x), or 0 for the constant zero outside the support."""
        return self.var.get((t, x), 0)

    def ensure(self, T):
        """Add update clauses for rows 1..T."""
        while self.layers < T:
            t = self.layers
            for x in range(-(self.W + t + 1), self.W + t + 2):
                self.var[(t + 1, x)] = self._new()
            for x in range(-(self.W + t + 1), self.W + t + 2):
                self._update_clauses(t, x)
            self.layers += 1

    def _update_clauses(self, t, x):
        l, c, r, o = self.lit(t, x - 1), self.lit(t, x), self.lit(t, x + 1), self.lit(t + 1, x)
        for (a, b, d), v in self.tt.items():
            # clause: (l != a) or (c != b) or (r != d) or (o == v)
            clause, dead = [], False
            for lit_, val in ((l, a), (c, b), (r, d)):
                if lit_ == 0:
                    if val == 1:
                        dead = True  # neighbourhood impossible: constant 0 cannot be 1
                        break
                    continue  # constant 0 equals val 0: this literal is false, drop it
                clause.append(-lit_ if val else lit_)
            if dead:
                continue
            clause.append(o if v else -o)
            self.s.add_clause(clause)

    def assumptions(self, word, phase, T):
        p = len(word)
        a = []
        for t in range(T + 1):
            v = int(word[(t + phase) % p])
            lit_ = self.lit(t, 0)
            a.append(lit_ if v else -lit_)
        return a

    def sat(self, word, phase, T):
        self.ensure(T)
        return self.s.solve(assumptions=self.assumptions(word, phase, T))

    def witness_row(self):
        m = set(v for v in self.s.get_model() if v > 0)
        return "".join("1" if self.var[(0, x)] in m else "0" for x in range(-self.W, self.W + 1))

    def delete(self):
        self.s.delete()


def solve_T(rule, word, phase, W, T_lo, T_cap, deadline, log=None):
    """Largest T with a witness, searched upward from T_lo (known SAT or -1), capped."""
    enc = Sustain(rule, W)
    t0 = time.time()
    lo = T_lo if T_lo >= 0 and enc.sat(word, phase, max(T_lo, 0)) else -1
    if lo == -1 and T_lo >= 0:
        # the lower bound inherited from W-1 must hold (monotone in W); a failure is a bug
        raise RuntimeError(f"monotonicity violated at W={W}: T={T_lo} UNSAT")
    row = enc.witness_row() if lo >= 0 else None
    status = "exact"
    # Linear ascent: T_c(W) >= T_c(W-1), and the overhang moves by a few steps per width,
    # so stepping by one costs a few cheap SAT queries and exactly one UNSAT proof, the
    # expensive kind; a doubling-and-bisection search costs several UNSAT proofs.
    hi = None
    cur = lo + 1
    while True:
        if time.time() > deadline:
            status = "budget"
            break
        if cur > T_cap:
            status = "cap"
            break
        if enc.sat(word, phase, cur):
            lo, row = cur, enc.witness_row()
            cur += 1
        else:
            hi = cur
            break
    nvars, ncl = enc.n, enc.s.nof_clauses()
    enc.delete()
    return dict(rule=rule, word=word, phase=phase, W=W, T=lo, status=status,
                upper=hi, witness=row, seconds=round(time.time() - t0, 2),
                vars=nvars, clauses=ncl)


# ----------------------------------------------------------------------------- gates
def gates(Tcap=60):
    report = {}
    mism = 0
    for rule in (30, 90):
        for word in list(WORDS) + ["01"]:
            for phase in range(len(word)):
                for W in range(0, 4):
                    bt, brow = brute_T(rule, word, phase, W, Tcap)
                    st = solve_T(rule, word, phase, W, -1, Tcap, time.time() + 600)
                    key = f"r{rule}:{word}:f{phase}:W{W}"
                    ok = (st["T"] == bt) or (bt >= Tcap and st["status"] == "cap")
                    report[key] = dict(brute=bt, sat=st["T"], status=st["status"], ok=ok)
                    if not ok:
                        raise SystemExit(f"GATE FAIL {key}: brute {bt} sat {st}")
                    # mutation: rule-90 clauses against rule-30 brute force
                    if rule == 30:
                        st90 = solve_T(90, word, phase, W, -1, Tcap, time.time() + 600)
                        if st90["T"] != bt:
                            mism += 1
    if mism == 0:
        raise SystemExit("GATE FAIL: rule-90 encoder never disagrees with rule-30 brute force")
    report["mutation_disagreements"] = mism
    # unboundedness control: Rule 60, word 01, W = 1 must be SAT through a large T
    c60 = solve_T(60, "01", 0, 1, -1, 400, time.time() + 600)
    if c60["status"] != "cap":
        raise SystemExit(f"GATE FAIL: rule 60 control not unbounded: {c60}")
    report["rule60_01_W1"] = dict(T=c60["T"], status=c60["status"], witness=c60["witness"])
    # wrong-phase control at 0111, W = 2: solver follows the phase it is given
    a = solve_T(30, "0111", 0, 2, -1, Tcap, time.time() + 600)["T"]
    b = solve_T(30, "0111", 1, 2, -1, Tcap, time.time() + 600)["T"]
    ba, bb = brute_T(30, "0111", 0, 2, Tcap)[0], brute_T(30, "0111", 1, 2, Tcap)[0]
    if (a, b) != (ba, bb):
        raise SystemExit(f"GATE FAIL phase: sat {(a, b)} brute {(ba, bb)}")
    report["phase_control"] = dict(sat=[a, b], brute=[ba, bb])
    return report


# ----------------------------------------------------------------------------- sweep
def worker(job):
    rule, word, phase, W, T_lo, T_cap, budget_s = job
    return solve_T(rule, word, phase, W, T_lo, T_cap, time.time() + budget_s)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rules", default="30")
    ap.add_argument("--words", default="0001,0011,0111")
    ap.add_argument("--Wmax", type=int, default=60)
    ap.add_argument("--Tcap", type=int, default=4000)
    ap.add_argument("--hours", type=float, default=8.0)
    ap.add_argument("--per-run-hours", type=float, default=2.0)
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--skip-gates", action="store_true")
    ap.add_argument("--state", default=os.path.join(GEN, "sustain_state.json"))
    args = ap.parse_args()
    os.makedirs(GEN, exist_ok=True)
    log = open(os.path.join(GEN, "sustain.log"), "a")

    def say(msg):
        line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
        print(line); log.write(line + "\n"); log.flush()

    state = dict(date=time.strftime("%Y-%m-%d"), args=vars(args), gates=None, results=[])
    if os.path.exists(args.state):
        state = json.load(open(args.state))
        say(f"resuming from {args.state} with {len(state['results'])} results")
    if not args.skip_gates and state.get("gates") is None:
        say("running gates")
        state["gates"] = gates()
        json.dump(state, open(args.state, "w"), indent=1)
        say(f"gates pass: {len(state['gates']) - 3} brute-force agreements, "
            f"{state['gates']['mutation_disagreements']} mutation disagreements")
    deadline = time.time() + args.hours * 3600
    rules = [int(r) for r in args.rules.split(",")]
    words = args.words.split(",")
    done = {(r["rule"], r["word"], r["phase"], r["W"]): r for r in state["results"]}

    # frontier per (rule, word, phase): next W and the inherited lower bound
    frontier = {}
    for rule in rules:
        for word in words:
            for phase in range(len(word)):
                k = (rule, word, phase)
                Ws = [W for (r, w, f, W) in done if (r, w, f) == k]
                if Ws:
                    last = done[(rule, word, phase, max(Ws))]
                    if last["status"] != "exact":
                        continue  # stopped: budget or cap
                    frontier[k] = (max(Ws) + 1, last["T"])
                else:
                    frontier[k] = (0, -1)

    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        futs = {}

        def submit(k):
            W, T_lo = frontier[k]
            if W > args.Wmax or time.time() > deadline:
                return
            job = (k[0], k[1], k[2], W, T_lo, args.Tcap, args.per_run_hours * 3600)
            futs[ex.submit(worker, job)] = k

        for k in list(frontier):
            submit(k)
        while futs:
            for fut in as_completed(list(futs)):
                k = futs.pop(fut)
                try:
                    res = fut.result()
                except Exception as e:  # noqa: BLE001
                    say(f"ERROR {k}: {e!r}")
                    continue
                state["results"].append(res)
                json.dump(state, open(args.state, "w"), indent=1)
                say(f"rule {res['rule']} {res['word']} f{res['phase']} W={res['W']} "
                    f"T={res['T']} {res['status']} {res['seconds']}s vars {res['vars']} "
                    f"witness {res['witness']}")
                if res["status"] == "exact":
                    frontier[k] = (res["W"] + 1, res["T"])
                    submit(k)
                break
    say("finished")


if __name__ == "__main__":
    main()
