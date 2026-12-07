# A400892: traces beside an alternating Rule 30 boundary

For the half-line evolution with prescribed boundary `x(t,0) = t mod 2`,
let `L_n` contain the words `x(0,1), x(2,1), ..., x(2n-2,1)` obtained from
arbitrary initial right-hand cells. A400892 counts these **distinct words**,
not the initial rows realizing them. Only `2n-1` initial cells are needed.

## Source and a short reproduction check

[a400892_sat.py.txt](a400892_sat.py.txt) is the portable source attachment
submitted to OEIS. It uses CaDiCaL through `python-sat`; its SAT encoding
and extension search are those of the [original generator](../p1-period2-invariant/uc/r1-hardcore/r_exact_sat.py).
The repository import used by its small-index gate was replaced by a local
implementation, and its default output path is relative.

From the repository root, run:

```sh
uv run --no-project --with python-sat python experiments/rule30/oeis-a400892/verify_submission.py
```

This copies the attachment outside the repository and runs it through
`n=13`, with an exhaustive gate through `n=7`. It compares the counts,
word sets, and minimal forbidden factors with the retained length-60 record;
checks that the original encoding and search are unchanged; and compares
the posted bit-sliced Python through `n=12`. It writes
`reviewer-verification.json` and `reviewer-check.log` here. This is a short
portability and consistency check, not a repeat of the length-60 computation.

To compute the full table from scratch using the attachment alone:

```sh
uv run --no-project --with python-sat python a400892_sat.py.txt --max-length 60 --workers 6 --out a400892_counts.json
```

Run that command in the directory containing the attachment. The full run
is substantially more expensive than the short check. The
[posted Python program](a400892_tiny.py) is an exhaustive reference for
small indices and uses exponentially growing memory.

## Retained evidence and its scope

[RESULTS.txt](RESULTS.txt) gives the definition, all-index prefix/factor
lemmas, extension identity, submultiplicativity proof, provenance, and
verification details. In particular, the extension identity holds for
**every** `n>=1`; `n<=59` was only the historical table-checking range.

The retained [length-60 record](../p1-period2-invariant/uc/r1-hardcore/r_exact_language_m60.json)
contains 103,220 realizable words and 4,189 minimal forbidden factors.
The historical checks include exhaustive C enumeration through `n=20`,
independent SAT regeneration through `n=60`, realizing-row simulation,
and forbidden-word checks using three other SAT solvers. The retained logs
are listed in RESULTS.txt. Some original stage logs were not retained;
the surviving record and later verification are distinguished there.

The lower-bound witness check uses direct Rule 30 simulation. The
upper-bound checks trust solver UNSAT answers: no independently checked
UNSAT proof objects are supplied. These finite counts do not establish
exponential growth or settle the single-seed middle-column problem.
