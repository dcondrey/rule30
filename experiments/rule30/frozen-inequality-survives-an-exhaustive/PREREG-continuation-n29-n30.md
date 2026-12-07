# Pre-registration: the §4b converse at the n=29 -> 30, c=2 step

Date: 2026-09-19. Written before the continuation runs were launched.

Statement under test, verbatim from
`experiments/rule30/p1-period2-invariant/RESULTS-BINARY-WEDGE-HORIZON.md` §4b:

> Every step with `M(n+1,c) = M(n,c) - 2` also has `Q(n+1,c) = Q(n,c)[2:]`.

Prior record: 5 of 5 qualifying steps, `18 <= n <= 26`. The census in
`census-n29.log` and `census-n30.log` gives `M_2(29)=27`, `M_2(30)=25`, a drop
of exactly two, so this step qualifies. No other step in `25..30` does.

Test: unmodified `binary_wedge_census_exhaustive.py --continuations
--chunk-exponent 18`, one process per length (`n=29`, `n=30`). The mode sweeps
both tails; only `c=2` is the trial. Its printed `M` must equal the census
(`M_2(29)=27`, `M_2(30)=25`) or the run is void.

Kill: `Q(30,2)` is not `Q(29,2)` with its first two symbols deleted. When
either length has more than one distinct maximal `Q`, the statement is read as
"some `Q(30,2)` equals some `Q(29,2)[2:]`" and the kill is that none does.
The mode prints the words only when there are at most two distinct ones; if
more, the trial is recorded as undecided, not as passed.

A pass makes the record 6 of 6. It is not a law and does not bear on BWH+.

## Addendum, before the n=30 line was printed

`Q(29,2) = 121121121111122121212211221` (length 27, one distinct word, 4 maximisers; M matches the census).
Predicted under the statement: `Q(30,2) = 1121121111122121212211221` (length 25).
