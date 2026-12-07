# Pre-registration: search for a violation of (C) at initial lengths 13 to 17

Written 2026-09-19, before any engine in this file's scope exists or has run.
Sibling to `RESULTS-bound-total-repeats-using-ordered-histor.md` (another
session's r<=10 census); that file is not edited.

## Why this run and not another confirmation

The node "a repeat budget at every length" is already reduced, with a recorded
proof, to the cumulative inequality

    |C_r(alpha)| * 2^D(alpha) <= 2^(2r-1)                     (C)

of `docs/rule30/RESULTS-other/RESULTS-aperiodic-mortality-audit.md` section 1:
a surviving tape has `|C_r| >= 1`, so (C) gives `D <= 2r-1`, a finite B(r).
(C) is recorded as checked or proved on three regions: every start with r<=12
(single implementation), every r with tape length <=9, every r and tape with
D<=6. The uncovered region is tape length >=10 and D>=7 at r>=13. This run
searches that region at r=13..17 exhaustively, with the aim of killing (C).
A kill redirects the node; a pass is a finite range only and moves no ladder
statement.

## Objects

Legal start: word `w_0..w_(r-1)` over {0,1,2,3}, `w_i=2a_i+b_i`, `a_0=1`;
`2^(2r-1)` starts. One update is `direct_step` of `experiments/rule30/panel/cert33.py`
(frozen oracle): it survives iff `u=v` at the end of the scan, emits scalar `v`,
and appends the symbol `2+(1-v)`. The tape of a start is its chronological list
of scalars over successful updates, `N` its length, `D` the number of equal
adjacent scalars. `C_r(alpha)` = starts whose tape has `alpha` as a prefix.

## Measured quantities

For each r: `W(r) = max over nonempty alpha of |C_r(alpha)| * 2^D(alpha)`,
and the same maximum restricted to D(alpha)>=7 and to |alpha|>=10; the slack
`s(r,k) = (2r-1) - max_{D(alpha)=k} (log2|C_r(alpha)| + k)` for every k;
`B(r)=max D`, `N_max(r)`, their maximising starts.

## Hypotheses and kill conditions

- **H_C (primary).** (C) holds for every alpha at r=13..17.
  Kill: any alpha with `|C_r(alpha)| * 2^D(alpha) > 2^(2r-1)`. Reported with
  its tape, count and an oracle replay of every ancestor if the class has at
  most 10^6 members.
- **H_sharp.** `D <= r-1` for every start at r=13..17 (catalog `e5a09dbf8873a358`).
  Kill: any start with `D >= r`.
- **H_slack (exploratory prediction, registered so it can fail).** Let
  `m(r) = min over alpha with D(alpha)>=7 of (2r-1) - log2(|C_r(alpha)| * 2^D(alpha))`,
  the bit margin of (C) on the uncovered region. Prediction: m(r) does not
  shrink as r grows. Kill: m at the largest r completed is at least 1 bit
  below m(13).

## Controls (each must pass or the run is void)

1. Oracle agreement: for every start with r<=7, per-start N and tape equal a
   replay through `panel/cert33.py` (`aperiodic_mortality_audit.oracle_step`).
2. Known plateaus: `C_3(0)=C_3(00)`, 8 ancestors;
   `C_6(101)=C_6(1011)=C_6(10111)`, 36 ancestors.
3. Recorded maxima: `W(10)=131072`, `W(11)=525312`, `W(12)=2097152`.
4. Detector fires on a known false inequality: the `3^D` normalization must
   be reported violated by `|C_14(00001111)|=196488` (`196488*3^6 > 2^27`).
   An engine that cannot see this violation cannot be trusted to see one of (C).
5. B(r) for r<=10 equals `0,0,1,1,2,3,4,3,6,7` (other session's census,
   recomputed here, not cited).

A lifetime past 63 updates aborts the run rather than truncating a tape.

## Amendment, written after r<=14 ran and before r>=15 ran

The engine (`tape_census.c`) passed all five controls through r=14 and runs
r=14 in well under a second, so the range is extended to r=15..20 with the
same hypotheses and kill conditions; H_slack compares m at the largest r
completed against m(13). Observed so far and fixed before the extension:
B(r)=7 for r=10,12,13,14, so the uncovered region D>=7 is thin at these
lengths; this is recorded now so the extension is not read as a search chosen
after seeing where D grows.
