# Scope: the zero-tail macro dual for the period-three centre word 001

Date: 2026-09-29. Target node: `period3`.

## Question

The finite carry signature (`docs/rule30/RESULTS-other/RESULTS-period3-active-core.md`
section 5) turns period-three core mortality into a partial map on
nonnegative integers, `S -> g_b(floor(S/2))`, with pins. For the centre
word `011` a macro zero-tail dual (`experiments/rule30/period3_011_zero_tail_dual.py`)
and an all-length lexicographic factor-count theorem reduce a hypothetical
immortal core to the residual language `L_P` (avoid `01`, `11`, `220`).
Nothing equivalent exists for `001` (schedule `(*,*,1)`: phases 0 and 1 free,
phase 2 pinned to parity 1).

1. Derive the `001` macro from first principles (three inverse carry
   generators, the two free parities and the pin), obtaining four branch
   blocks and four section words. Control: the same derivation must
   reproduce the `011` constants `(000,200)`, `(111,202)`.
2. Decide whether "at most one branch emits a zero base-eight digit"
   survives with two free phases.
3. Build the two-consecutive-zero-digit weighted graphs (4x4 branch pairs)
   and run the tight-edge longest-path closure, choosing length-three
   factors greedily, to obtain a lexicographic nonincrease theorem and the
   full-equality (residual) language for `001`. Compare with `L_P`.
4. Test whether every defined `001` dual successor lies immediately in the
   residual language (the `001` analogue of the `011` one-step absorption),
   and measure dual lifetimes on the residual language.

## Pre-registered outcomes

- Obstruction to (2): two branch blocks coincide, so some word emits zero on
  two branches. Certify with an explicit word; record the branching
  replacement (a zero-tail tree rather than a partial map).
- Kill for (3): no length-three factor has nonpositive all-path maximum on
  all sixteen graphs. Certify with an explicit word whose two-step
  transition raises every candidate count, and stop.
- Success for (3): an ordered factor list with an all-length nonincrease
  certificate (no positive cycles; each coordinate's maximum is at most
  zero on the preceding equality graphs) and a full-equality language given
  by explicit forbidden factors.
- Mortality is claimed only if the residual dual is proved to terminate on
  all words (e.g. empty residual domain, or a finite-state bound). A finite
  lifetime census is reported as measured, not as mortality.

## What the outcome implies

A residual-language theorem for `001` reduces TP3-001 to termination of a
dual on an explicit regular language, as TP3-011 already is; it does not
exclude the `001` necklace. Mortality on all words would exclude the `001`
period-three centre column for every finite Rule 30 row, not P1. A failure of
the lexicographic port says only that this particular factor-count ranking
does not transfer.
