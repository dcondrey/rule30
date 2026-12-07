# Excluded Eventual Periods for the Center Column of Rule 30

This is the selected follow-up to *Finite Configurations Cannot Generate a Constant
Trace in Rule 30*. It treats nonconstant eventual words; the constant-case proof is
cited rather than repeated. Problem 1 remains open.

The manuscript gives the driven-half-line exclusion criterion, four written
infinite families, certified families, and 651 distinct explicitly listed
necklaces after rotations, repetitions and overlapping lists are identified.
Among `1^a 0^b` with `1 <= a <= 8`, `1 <= b <= 20`, the retained results leave
83 cases open. A short period-two section gives the finite-prefix compatibility
lemma, the response detector, and the all-length extension and factor-counting
identities. It does not claim period-two exclusion. A400892 is cited as an OEIS
draft, not as an accepted entry.

Python 3.11 or later; the ancillary checks use only the standard library. Run
from this directory:

```sh
uv run --no-project python validate_excluded_periods.py
uv run --no-project python -m unittest test_exclusion_census.py
uv run --no-project python figures.py --check
```

The validator checks the finite capture/return lemmas, the detector, finite-prefix
compatibility through four steps, the first eight trace counts, and the residual
list. The written proofs supply the unbounded statements. These small finite
checks are not substitutes for the all-time proofs.

`exclusion-census.json` contains the exact word lists, receipt hashes and the
hashes of all 2,002 compressed traces in the completed period-13 through
period-17 receipts. The older finite lists contain 464 entries but only 461
distinct necklaces; the later receipts add 190, giving 651. The list count is
not a count of exclusions disjoint from the infinite families.

```sh
uv run --no-project python exclusion_census.py
uv run --no-project python exclusion_census.py --check-sources ../../..
```

The first command checks the bundled census. The second also reads the original
receipts and compressed traces from a complete repository checkout. These are
consistency and hash checks: neither invokes SAT nor replays RUP proofs. The
retained receipts report their completed proof replays and negative controls;
the manuscript appendix identifies the independent checkers and their paths.
No partial period-18 output is counted.

```sh
uv run --no-project python figures.py
latexmk -pdf rule30-excluded-periods.tex
```

The Lean sources, RUP traces and checker programs are referenced by repository
path in the appendix. Access to a private repository is required until those
files are published. `completion-audit.json` records this revision's checks and
the remaining limitations; no external submission is performed by these commands.
