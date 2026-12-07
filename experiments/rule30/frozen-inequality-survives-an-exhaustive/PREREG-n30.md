# Pre-registration: BWH+ at the first unexhausted length, n=30

Date: 2026-09-19. Written after the n=30 run was launched and before its log
was read. The first launch attempt errored on argument parsing and
produced no result; the run referenced here is the relaunch.

Inequality, frozen as stated in
`experiments/rule30/p1-period2-invariant/RESULTS-BINARY-WEDGE-HORIZON.md` §1:

```text
M_c(n) <= n+1   for c in {2,3}                    (BWH+)
```

Test: exhaustive enumeration of all 2^30 sources for both tails, by the
unmodified `binary_wedge_census_exhaustive.py`, `--first-n 30 --last-n 30
--chunk-exponent 18 --histogram --skip-control`. The kernel control (replay of
n=7..20 against the published table) runs in the sibling invocation that
produced `census-n7-n25.log`, from the same working tree.

Kill: `M_c(30) >= 32` for either tail. The script exits 1 in that case.

Secondary quantity, recorded not tested: the slack `max_c M_c(30) - 30`, read
against the §4a trend (slope 0.871 over 7..29). No threshold is set on it; it
does not decide anything.

A pass extends the exhaustive range to n<=30. It is not evidence for any n>30.
