"""The exact cone as a refutation problem, so the horizon stops costing memory.

Pre-registration, written and committed before the sweep (2026-10-01; post hoc with
respect to this directory's SCOPE.md, declared there).

WHY.  reach() in cone_certificate.py decides "is x_1(t) the same over every infinite
right row" by enumerating the reachable set of width-K prefixes, which costs 2^K.
run_night_sieve.py reached K = 34 at 13.6 GB and K = 38 would need 192 GB, leaving 58
of the residual words 1^a 0^b undecided only because their certified depth sits just
above horizon 32. The same question is a refutation: x_1(t) depends on the row only
through its cells 1..t+1, so a CNF over those cells and the driven updates, with
x_1(t) = v asserted, is UNSAT exactly when no infinite right row has x_1(t) = v. The
formula has O(t^2) variables, 1830 at t = 60, so the depths the 58 words need are
cheap in memory and the cost moves entirely into solving. This is the mechanism of
Lemma (U), d1b46183d52efcfe, an UNSAT free-initial-row cone giving an exclusion,
applied to zero-residue constancy on the driven half-line rather than to masks.

ENCODING, correct by construction.  Clauses are generated from the eight rows of the
local rule's truth table, not written by hand: for each neighbourhood (left, mid,
right) one clause blocks the wrong output. The left neighbour of cell 1 is the drive
bit c_s, a constant, so those clauses have three literals. Cells beyond t + 1 are left
free and cannot influence x_1(t), so one formula built to T_max answers every t <= T_max
by assuming the single literal x_1(t), which keeps each query exact.

WHAT COUNTS AS A CERTIFICATE.  For a rotation w of period p, closing period P = k p and
zero residue r, the residue is certified at the least t = r (mod P) for which some
value is impossible. Only one query per t is needed: the empty seed is itself a row, so
a certified value can only be the empty seed's eventual value v_r, and the query asked
is whether any row has x_1(t) = 1 - v_r. UNSAT certifies v_r. A word closes when every
zero residue mod P is certified, and then the shift lemma, the phase lemma and the
per-word exclusion at general period exclude it exactly as in section 15.

VALIDATION BEFORE ANY SWEEP, each a kill condition.
  1. Encoder against enumeration: for many words and rotations and every t <= K - 2 at
     small K, the set of x_1(t) values the solver finds reachable must equal reach()'s
     set exactly, both values included. Any mismatch stops the run.
  2. The twelve single-implementation closures of section 15, whose depths run 27 to 32,
     must be reproduced at exactly the cone's depth and value from
     generated/sieve_night_state.json. These are the encoder check and the timing probe
     for the 33-to-40 band at once, and if they agree those twelve gain a second
     independent exact computation.
  3. Controls: 01111111 certifies 0 at depth 12 on rotation 11110111; 1^2 0^9 certifies
     1 at depth 17; 0111 certifies nothing at any depth run, consistent with its
     recorded lower bound of 524.

INDEPENDENT CHECK OF AN UNSAT.  Past depth 26 no enumeration can confirm a certificate,
and simulation covers only the seeds tried, so an UNSAT is checked the way this tree
already checks one (r30-m2p-cycle-length-unsat): CaDiCaL emits a DRUP proof and
verify_drup.py in p1-period2-invariant replays it by reverse unit propagation. Where a
proof is unavailable the claim is recorded as solver-only rather than proved twice.

NOT A PREDICTION ABOUT THE HARD WORDS.  0111 has no certificate below depth 524 and
1^6 0^7 none below 12942; both are a different regime and nothing here is expected to
move them. A word still undecided after this sweep is undecided at the depths run, not
a survivor.
"""
from __future__ import annotations
import argparse, json, time

from pysat.formula import IDPool
from pysat.solvers import Cadical153

from halfline import step
from cone_certificate import reach

RULES = {30: lambda l, m, r: l ^ (m | r),
         90: lambda l, m, r: l ^ r,
         210: lambda l, m, r: l ^ ((1 - m) & r)}


class ConeFormula:
    """CNF for the driven half-line over a free initial row, exact for x_1(t), t<=T."""

    def __init__(self, word, T, rule=30):
        self.word, self.T, self.rule = tuple(word), T, rule
        self.p = len(word)
        self.pool = IDPool()
        self.clauses = []
        f = RULES[rule]
        width = T + 2
        for s in range(T):
            c = self.word[s % self.p]
            for i in range(1, width - s):
                nxt = self.v(i, s + 1)
                mid, right = self.v(i, s), self.v(i + 1, s)
                left = self.v(i - 1, s) if i >= 2 else None
                lvals = (c,) if left is None else (0, 1)
                for lv in lvals:
                    for mv in (0, 1):
                        for rv in (0, 1):
                            out = f(lv, mv, rv) & 1
                            cl = [self._lit(mid, 1 - mv), self._lit(right, 1 - rv),
                                  self._lit(nxt, out)]
                            if left is not None:
                                cl.append(self._lit(left, 1 - lv))
                            self.clauses.append(cl)

    def v(self, i, s):
        return self.pool.id(("x", i, s))

    @staticmethod
    def _lit(var, val):
        return var if val else -var

    def solver(self, with_proof=False):
        s = Cadical153(bootstrap_with=self.clauses, with_proof=with_proof)
        return s


def reachable_values(word, T, rule=30):
    """Per-time set of x_1 values over all infinite right rows, by refutation."""
    cf = ConeFormula(word, T, rule)
    out = {}
    with cf.solver() as s:
        for t in range(T + 1):
            vals = [v for v in (0, 1)
                    if s.solve(assumptions=[cf._lit(cf.v(1, t), v)])]
            out[t] = vals
    return out


def certify(word, P, T_max, empty_values, rule=30, proof=False):
    """Least certified time per zero residue mod P, by one query per time."""
    w = tuple(word)
    p = len(w)
    residues = sorted({t % P for t in range(P) if w[t % p] == 0})
    out = {r: None for r in residues}
    proofs = {}
    cf = ConeFormula(w, T_max, rule)
    with cf.solver() as s:
        for t in range(T_max + 1):
            r = t % P
            if r not in out or out[r] is not None or w[t % p] != 0:
                continue
            v = empty_values.get(r)
            if v is None:
                continue
            if not s.solve(assumptions=[cf._lit(cf.v(1, t), 1 - v)]):
                out[r] = (t, v)
    if proof:
        for r, got in out.items():
            if got is None:
                continue
            t, v = got
            cf2 = ConeFormula(w, t, rule)
            with cf2.solver(with_proof=True) as s2:
                ok = s2.solve(assumptions=[cf2._lit(cf2.v(1, t), 1 - v)])
                assert not ok, (w, t, v)
                pr = s2.get_proof()
            proofs[r] = {"t": t, "value": v, "proof_lines": len(pr) if pr else 0,
                         "variables": cf2.pool.top, "clauses": len(cf2.clauses)}
    return out, proofs


def gate_against_enumeration(cases, K, rule=30):
    """Kill condition 1: the solver's x_1 value sets must equal reach()'s exactly."""
    bad = []
    for w in cases:
        rows = reach(tuple(w), K, rule)
        sat = reachable_values(tuple(w), K - 2, rule)
        for row in rows:
            t = row["t"]
            if t > K - 2:
                continue
            if sorted(sat[t]) != sorted(row["x1"]):
                bad.append({"word": "".join(map(str, w)), "t": t,
                            "enumeration": row["x1"], "solver": sorted(sat[t])})
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gate-K", type=int, default=16)
    ap.add_argument("--json", default="cone-sat-gate.json")
    a = ap.parse_args()
    t0 = time.time()
    cases = [(1, 1, 1, 0), (1, 1, 1, 1, 0, 1, 1, 1), (1, 1, 0, 0, 0, 0, 0, 0),
             (1, 0, 0), (1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0),
             (0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0), (1, 1, 1, 1, 1, 1, 1, 0)]
    bad = gate_against_enumeration(cases, a.gate_K)
    bad90 = gate_against_enumeration([(1, 1, 1, 1, 0, 1, 1, 1)], a.gate_K, 90)
    res = {"gate_K": a.gate_K, "cases": ["".join(map(str, w)) for w in cases],
           "mismatches_rule30": bad, "mismatches_rule90": bad90,
           "pass": not bad and not bad90, "seconds": round(time.time() - t0, 1)}
    json.dump(res, open(a.json, "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "cases"}, indent=1))
    if not res["pass"]:
        raise SystemExit("ENCODER GATE FAILED")


if __name__ == "__main__":
    main()
