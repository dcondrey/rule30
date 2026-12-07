"""Where each N=6 onset SAT witness stops being P-periodic, against its own window.

PRE-REGISTERED before running. `sat_mask_search.py` in `onset` mode pins
`u(qn+r)=v[n mod P]` only for `n0 <= n < top`, `top=((1<<L)-r+q-1)//q`, and plants
one mismatch in `[H, n0)`. The three N=6 L=14 records came back SAT with masks the
exact classifier calls aperiodic, so each is periodic across its window and breaks
somewhere above it. This measures where.

n_break: smallest n >= n0 with u(qn+r) != u(q(n+P)+r). The planted mismatch lives
below n0 and is excluded by construction.

Primary output is `gap = n_break - top`, not `L_needed`:
  gap small  -> the solver plants the break immediately past the window, L=15 buys
                one more window and the next run plants it past that. Treadmill.
  gap large  -> the break is forced far out, and L=15 may genuinely bind.

Registered predictions, each able to fire on a plausible negative:
  P1  n_break >= top for all three. A smaller n_break means the encoding does not
      constrain what its window claims to, i.e. an encoding bug, not a witness.
  P2  KILL for the registered "rerun at L=15" lever: any L_needed > 15 means L=15
      cannot exclude even the witness already in hand.
  P3  gap <= 2P for all three reads as treadmill and the lever is not worth its
      compute; gap >> 2P leaves it live.

AMENDMENT, after the run, to a threshold that was registered wrong. P1 fired on
r=1 at n_break=5345 < top=5461, and that is not an encoding bug: periodicity binds
only where BOTH n and n+P carry a constraint, so the last fully constrained n is
top-P-1, not top-1. Under the correct threshold all three pass, and the field
`break_inside_constrained_pairs` is the one that actually discriminates. The
original P1 stays above as registered. Two independent evaluators, the MSB reader
and the composed LSD machine, agree on all n < 3000 and on both sides of each
break, so neither n_break nor the amendment rests on a single code path.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from census import value  # noqa: E402
from sat_mask_search import sharp  # noqa: E402

SCAN = 1 << 22


def break_point(delta, output, q, r, n0, P, limit):
    for n in range(n0, limit):
        if value(delta, output, q * n + r) != value(delta, output, q * (n + P) + r):
            return n
    return None


def row(rec, limit):
    N, q, r, L = rec["N"], rec["q"], rec["r"], rec["L"]
    delta = tuple(tuple(x) for x in rec["delta"])
    output = tuple(rec["output"])
    # IMPORTANT: P comes from the record, not from sharp(N), so the periodicity measured
    # here is the one the solver actually enforced even if the two ever diverge.
    H = sharp(N)[0]
    P = rec["p"]
    n0 = 2 ** N
    # The encoding pins n over range(n0, top) and drops any n whose q*n+r overflows
    # the window, so the last constrained n is the largest one still inside it.
    top = max(n for n in range(n0, ((1 << L) - r + q - 1) // q) if q * n + r < (1 << L)) + 1
    planted = break_point(delta, output, q, r, H, P, n0)
    n_break = break_point(delta, output, q, r, n0, P, limit)
    out = dict(N=N, q=q, r=r, L=L, H=H, P=P, n0=n0, window_top=top,
               p_from_record_matches_sharp=(P == sharp(N)[1]),
               last_fully_constrained_n=top - P - 1,
               planted_mismatch_below_n0=planted, scan_limit=limit, n_break=n_break)
    if n_break is None:
        out.update(gap=None, L_needed=None, note="no break below scan limit")
        return out
    out["break_inside_constrained_pairs"] = n_break <= top - P - 1
    out["gap"] = n_break - top
    m = q * (n_break + P) + r
    out["L_needed"] = m.bit_length()
    out["kills_at_L15"] = out["L_needed"] <= 15
    return out


def main(log, limit):
    report = []
    for line in Path(log).read_text().splitlines():
        rec = json.loads(line)
        if rec.get("sat") and rec.get("mode") == "onset":
            report.append(row(rec, limit))
            print(json.dumps(report[-1]), flush=True)
    return report


if __name__ == "__main__":
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else SCAN
    rep = main(sys.argv[1], limit)
    (HERE / "onset-witness-break.json").write_text(json.dumps(rep, indent=1) + "\n")
