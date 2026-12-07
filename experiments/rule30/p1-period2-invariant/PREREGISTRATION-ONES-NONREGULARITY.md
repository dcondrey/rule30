# Pre-registration: non-regularity of L_1(c) through the constant prefixes 1^m

Date: 2026-09-16, written before the run. Scripts and logs: `nonregularity/`.
Report: `RESULTS-ONES-NONREGULARITY.md`.

## Objects

`L_1(c) = {W in {1,2}^* : run_c(W) >= 1}` in the wide grammar
(`crosscheck/source-residuals/oracle_1m.py`: the H-forced symbol at step 0 gives cut `c`
and is admissible after `W`). `RESULTS-SOURCE-RESIDUALS.md` and
`crosscheck/source-residuals/drive_classes_1100.log`: the prefixes `1^m`, `m <= 1100`, are
pairwise Nerode-separated (horizon-`q` class counts `1, 4, 16, ..., 1024`), so any DFA for
`L_1(c)` has at least 1100 states.

## Claim to prove

`L_1(c)` is not regular, for `c = 2` and `c = 3`: for all `m < m'` there is a suffix `v`
with exactly one of `1^m v`, `1^(m') v` in `L_1(c)`.

## Method

1. Closed form of the `Endpoint` state on `1^m` (and `2^m` as a control), by the same
   route as `RESULTS-ALTERNATING-FAMILY.md` section 2: periodic pair stack and periodic
   window, proved by a finite transducer check plus induction.
2. From the closed form, an explicit separating suffix `v(m, m')`, with a proof that it
   separates, using that the anti-diagonal pass runs over the whole length `m` so the
   window position, not just its content, is observable through the seed.
3. Script: verify the closed form for `m <= 200` against `psi_kernel.Endpoint`, verify the
   separating suffix on all pairs `m < m' <= 64`, exit 0 iff both hold.

## Kill

No periodic closed form on `1^m` (transducer state does not return over a period), or a
closed form from which no explicit separating family follows for all pairs. Then the
result stands at the finite bound (1100 states) and the report says exactly what blocked
the infinite family.

## Expected outputs

A proof or the obstruction. This is a no-go theorem for finite-state certificates of the
run language and is not a step on P1.

## Cost

Minutes.
