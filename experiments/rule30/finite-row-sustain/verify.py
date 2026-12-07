"""Independent check of the finite-row sustain artifacts, with corrupted-input controls.

Checks, none of which calls the SAT encoder:
  1. witness replay: every row recorded in generated/sustain_state.json is simulated on a
     plain list of cells and must hold the word through its recorded T; for an exact
     result the row must also be supported in [-W, W] (lower bound T_c(W) >= T proved);
  2. upper bounds: for every (word, phase, W) present in both the SAT state and the
     enumeration, the enumerated maximum must equal the SAT T (the enumeration
     quantifies over all 2^W right halves, so agreement certifies the SAT UNSAT side
     there); and the enumeration's own reported extremal rows are replayed;
  3. the distinct-tail counts of generated/tail_count_*.json are recomputed for two
     widths by plain-list left completion over all right halves;
  4. controls: Rule 90 and Rule 210 overhangs are re-derived by brute force at W = 4.
Each check runs again on a mutated copy of its input and must fail.
Writes verification.json; exits nonzero on any failure.
"""
from __future__ import annotations
import copy, glob, hashlib, json, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.join(HERE, "generated")


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def F(rule, l, c, r):
    return (rule >> ((l << 2) | (c << 1) | r)) & 1


def centre_column(rule, row, T):
    """row: string over cells -W..W. Plain-list simulation, support grows by one per side."""
    W = (len(row) - 1) // 2
    cells = {x - W: int(b) for x, b in enumerate(row)}
    out = []
    lo, hi = -W, W
    for t in range(T + 1):
        out.append(cells.get(0, 0))
        lo, hi = lo - 1, hi + 1
        cells = {x: F(rule, cells.get(x - 1, 0), cells.get(x, 0), cells.get(x + 1, 0))
                 for x in range(lo, hi + 1)}
    return out


def holds(word, phase, col, T):
    p = len(word)
    return all(col[t] == int(word[(t + phase) % p]) for t in range(T + 1))


def check_witnesses(state):
    bad = []
    for r in state["results"]:
        w = r["witness"]
        if w is None:
            continue
        if len(w) != 2 * r["W"] + 1:
            bad.append((r["word"], r["phase"], r["W"], "width"))
            continue
        col = centre_column(r["rule"], w, r["T"])
        if not holds(r["word"], r["phase"], col, r["T"]):
            bad.append((r["word"], r["phase"], r["W"], r["T"]))
    n = sum(1 for r in state["results"] if r["witness"])
    return not bad, f"{n} witnesses replayed, failures {bad[:3]}"


def check_upper(state, enum):
    sat = {(r["word"], r["phase"], r["W"]): r["T"] for r in state["results"]
           if r["rule"] == 30 and r["status"] == "exact"}
    agree, bad = 0, []
    for e in enum:
        k = (e["word"], e["phase"], e["W"])
        if e["capped"]:
            continue
        if k in sat:
            if sat[k] == e["T"]:
                agree += 1
            else:
                bad.append((k, sat[k], e["T"]))
        for row in e["extremal_rows"][:3]:
            col = centre_column(30, row, e["T"] + 1)
            if not holds(e["word"], e["phase"], col, e["T"]) or holds(e["word"], e["phase"], col, e["T"] + 1):
                bad.append((k, "extremal row", row))
    return (not bad and agree > 0), f"{agree} maxima agree, failures {bad[:3]}"


def left_tail(word, phase, W, R, J):
    """Plain-list left completion: x_{-k}(0) for k = W+1..W+J from the right half R."""
    T = W + J
    p = len(word)
    c = [int(word[(t + phase) % p]) for t in range(T + 1)]
    # column 1 of the driven right half-line, cells 1..T+1
    row = [(R >> j) & 1 for j in range(W)] + [0] * (T + 2 - W)
    x1 = []
    for t in range(T + 1):
        x1.append(row[0])
        row = [F(30, c[t] if i == 0 else row[i - 1], row[i], row[i + 1] if i + 1 < len(row) else 0)
               for i in range(len(row))]
    # columns 0, -1, -2, ... over time via x_{-1}(t) = x_0(t+1) ^ (x_0(t) | x_1(t))
    B, A = x1, c
    out = []
    for k in range(1, T + 1):
        A, B = [A[t + 1] ^ (A[t] | B[t]) for t in range(len(A) - 1)], A
        if k > W:
            out.append(A[0])
    return tuple(out)


def check_tails(tc):
    bad = []
    for e in tc:
        if e["W"] not in (8, 10) or e["word"] != "0111":
            continue
        J = e["J"]
        seen = {left_tail(e["word"], e["phase"], e["W"], R, J) for R in range(1 << e["W"])}
        if len(seen) != e["N_total"]:
            bad.append((e["word"], e["phase"], e["W"], e["N_total"], len(seen)))
    return not bad, f"distinct tails recomputed at W = 8, 10 for 0111, failures {bad[:3]}"


def check_controls(ctrl):
    bad = []
    for r in ctrl:
        if r["W"] != 4:
            continue
        best = -1
        for R in range(1 << 9):
            row = format(R, "09b")
            col = centre_column(r["rule"], row, r["T"] + 3)
            k = 0
            while k <= r["T"] + 3 and col[k] == int(r["word"][(k + r["phase"]) % 4]):
                k += 1
            best = max(best, k - 1)
        if best != r["T"]:
            bad.append((r["rule"], r["word"], r["T"], best))
    return not bad, f"rule 90/210 W = 4 maxima by brute force, failures {bad[:3]}"


def main():
    random.seed(20261001)
    state_p = os.path.join(GEN, "sustain_state.json")
    state = json.load(open(state_p))
    enum, enum_files = [], sorted(glob.glob(os.path.join(GEN, "extremal", "*.json")))
    for f in enum_files:
        enum += json.load(open(f))["results"]
    tc, tc_files = [], sorted(glob.glob(os.path.join(GEN, "tail_count_*.json")))
    for f in tc_files:
        tc += json.load(open(f))
    ctrl_p = os.path.join(GEN, "controls_rules_90_210.json")
    ctrl = json.load(open(ctrl_p))

    results, failures = [], []

    def run(name, fn, *args):
        ok, detail = fn(*args)
        print(("ok   " if ok else "FAIL ") + name + " : " + detail, flush=True)
        results.append(dict(check=name, ok=ok, detail=detail))
        if not ok:
            failures.append(name)

    run("witness replay", check_witnesses, state)
    run("upper bounds against enumeration", check_upper, state, enum)
    run("distinct-tail counts", check_tails, tc)
    run("rule 90/210 controls", check_controls, ctrl)

    controls = []

    def control(name, fn, mutated):
        ok, detail = fn(*mutated)
        print(("ok   " if not ok else "FAIL ") + "control " + name + " : mutated input "
              + ("rejected" if not ok else "ACCEPTED"), flush=True)
        controls.append(dict(control=name, rejected=not ok, detail=detail))
        if ok:
            failures.append("control " + name)

    s2 = copy.deepcopy(state)
    r = next(r for r in s2["results"] if r["witness"] and r["W"] > 20)
    r["T"] += 1
    control("a witness credited one step more", check_witnesses, (s2,))
    s3 = copy.deepcopy(state)
    for r in s3["results"]:
        if r["W"] == 12 and r["word"] == "0111":
            r["T"] += 1
    control("SAT maxima raised at W = 12", check_upper, (s3, enum))
    tc2 = copy.deepcopy(tc)
    for e in tc2:
        if e["W"] == 10 and e["word"] == "0111":
            e["N_total"] -= 1
    control("a distinct-tail count lowered", check_tails, (tc2,))
    c2 = copy.deepcopy(ctrl)
    for r in c2:
        if r["W"] == 4:
            r["T"] += 3
    control("rule 90/210 overhang inflated", check_controls, (c2,))

    inputs = [state_p, ctrl_p] + enum_files + tc_files
    report = dict(date="2026-10-01", status="pass" if not failures else "fail",
                  ok=not failures, results_sha256=sha(os.path.join(HERE, "RESULTS.md"))
                  if os.path.exists(os.path.join(HERE, "RESULTS.md")) else None,
                  inputs={os.path.relpath(p, HERE): sha(p) for p in inputs},
                  checks=results, controls=controls, failures=failures)
    json.dump(report, open(os.path.join(HERE, "verification.json"), "w"), indent=1)
    print("status:", report["status"])
    sys.exit(0 if not failures else 1)


if __name__ == "__main__":
    main()
